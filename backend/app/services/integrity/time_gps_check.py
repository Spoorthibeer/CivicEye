import logging
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

DEFAULT_MAX_GAP = timedelta(minutes=5)


def _parse_ts(value) -> datetime:
    if isinstance(value, datetime):
        return value
    return datetime.fromisoformat(str(value).replace("Z", "+00:00"))


def check(image_path: str, report: dict, max_gap: timedelta = DEFAULT_MAX_GAP) -> tuple[float, bool]:
    """Flag if the gap between capture_ts and upload_ts exceeds max_gap (photo
    taken well before/after upload, suggesting a re-upload of an old photo), or
    if the client flagged the location as mocked. image_path is unused but kept
    so every integrity check module shares the same (image_path, report) signature.
    """
    capture_ts = _parse_ts(report["capture_ts"])
    upload_ts = _parse_ts(report["upload_ts"])
    gap_seconds = abs((upload_ts - capture_ts).total_seconds())

    mock_location = bool(report.get("is_mock_location"))
    gap_exceeded = gap_seconds > max_gap.total_seconds()
    flagged = gap_exceeded or mock_location

    max_gap_seconds = max_gap.total_seconds()
    gap_score = min(gap_seconds / max_gap_seconds, 1.0) if max_gap_seconds else 0.0
    score = 1.0 if mock_location else round(gap_score, 4)

    logger.info(
        "time_gps_check(report=%s): gap_seconds=%.1f mock_location=%s score=%.4f flagged=%s",
        report.get("id"),
        gap_seconds,
        mock_location,
        score,
        flagged,
    )
    return score, flagged
