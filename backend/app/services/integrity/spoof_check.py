import logging

import cv2
import numpy as np

from app.services import storage

logger = logging.getLogger(__name__)

FFT_WEIGHT = 0.5
BEZEL_WEIGHT = 0.5
SUSPICION_THRESHOLD = 0.6


def check(image_path: str, report: dict) -> tuple[float, bool]:
    """Combine a moire-pattern indicator (FFT) and a screen-bezel indicator
    (edge/contour detection) into a single anti-spoof suspicion score, for
    catching photos-of-a-screen used to fake a violation.
    """
    local_path = storage.download_to_temp(storage.RAW_BUCKET, image_path)
    try:
        image = cv2.imread(local_path)
        if image is None:
            logger.warning("spoof_check: could not read image %s", image_path)
            return 0.0, False

        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    finally:
        storage.cleanup_temp_file(local_path)

    moire_score = _moire_score(gray)
    bezel_score = _bezel_score(gray)
    score = round(FFT_WEIGHT * moire_score + BEZEL_WEIGHT * bezel_score, 4)
    flagged = score >= SUSPICION_THRESHOLD

    logger.info(
        "spoof_check(%s): moire=%.4f bezel=%.4f score=%.4f flagged=%s",
        image_path,
        moire_score,
        bezel_score,
        score,
        flagged,
    )
    return score, flagged


def _moire_score(gray: np.ndarray) -> float:
    """Photos of screens/printouts tend to show unusually strong, spatially
    concentrated high-frequency peaks (moire) versus the smoothly decaying
    frequency spectrum of a natural-scene photo.
    """
    fshift = np.fft.fftshift(np.fft.fft2(gray))
    magnitude = np.abs(fshift)

    h, w = magnitude.shape
    cy, cx = h // 2, w // 2

    # Exclude the low-frequency core (overall brightness/gradients) and look at
    # the surrounding mid/high-frequency band for sharp peaks.
    radius = max(min(h, w) // 8, 1)
    mask = np.ones_like(magnitude, dtype=bool)
    mask[max(cy - radius, 0) : cy + radius, max(cx - radius, 0) : cx + radius] = False

    band = magnitude[mask]
    if band.size == 0:
        return 0.0

    mean = float(np.mean(band))
    if mean == 0:
        return 0.0

    peak_to_mean = float(np.max(band)) / mean
    # ratio ~5 (flat spectrum) -> 0.0, ratio ~50+ (sharp periodic peak) -> 1.0
    return float(np.clip((peak_to_mean - 5) / 45, 0.0, 1.0))


def _bezel_score(gray: np.ndarray) -> float:
    """Look for a large, roughly rectangular contour with strong straight edges
    — consistent with photographing a phone/monitor screen rather than the
    scene directly.
    """
    edges = cv2.Canny(gray, 50, 150)
    contours, _ = cv2.findContours(edges, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)

    image_area = gray.shape[0] * gray.shape[1]
    if image_area == 0:
        return 0.0

    best_score = 0.0
    for contour in contours:
        area = cv2.contourArea(contour)
        if area < image_area * 0.25:
            continue

        perimeter = cv2.arcLength(contour, True)
        approx = cv2.approxPolyDP(contour, 0.02 * perimeter, True)
        if len(approx) != 4 or not cv2.isContourConvex(approx):
            continue

        best_score = max(best_score, min(area / image_area, 1.0))

    return best_score
