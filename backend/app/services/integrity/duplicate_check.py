import logging

import imagehash
from PIL import Image

from app.core.supabase_client import supabase
from app.services import storage

logger = logging.getLogger(__name__)

REPORTS_TABLE = "reports"

# phash is a 64-bit (8x8) hash by default, so 64 is the max possible distance.
MAX_HAMMING_DISTANCE = 64
HAMMING_DISTANCE_THRESHOLD = 5


def check(image_path: str, report: dict) -> tuple[float, bool]:
    """Perceptual-hash the report's image and compare it against every other
    report's stored phash. Flags if the closest match is within a small hamming
    distance (near-identical image, i.e. a likely duplicate submission).

    Also persists this report's own hash back to reports.phash so later reports
    can be compared against it without recomputing every image each time.
    """
    report_id = report["id"]

    local_path = storage.download_to_temp(storage.RAW_BUCKET, image_path)
    try:
        with Image.open(local_path) as img:
            current_hash = imagehash.phash(img)
    finally:
        storage.cleanup_temp_file(local_path)

    prior_rows = (
        supabase.table(REPORTS_TABLE).select("id, phash").neq("id", report_id).execute().data
        or []
    )

    best_distance: int | None = None
    for prior in prior_rows:
        prior_phash = prior.get("phash")
        if not prior_phash:
            continue
        distance = current_hash - imagehash.hex_to_hash(prior_phash)
        if best_distance is None or distance < best_distance:
            best_distance = distance

    flagged = best_distance is not None and best_distance <= HAMMING_DISTANCE_THRESHOLD
    score = round(1.0 - (best_distance / MAX_HAMMING_DISTANCE), 4) if best_distance is not None else 0.0

    supabase.table(REPORTS_TABLE).update({"phash": str(current_hash)}).eq("id", report_id).execute()

    logger.info(
        "duplicate_check(report=%s): best_distance=%s score=%.4f flagged=%s",
        report_id,
        best_distance,
        score,
        flagged,
    )
    return score, flagged
