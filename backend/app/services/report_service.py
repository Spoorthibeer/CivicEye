import logging

from app.core.supabase_client import supabase
from app.services.ai_engine import ai_engine
from app.services.integrity import duplicate_check, face_blur, spoof_check, time_gps_check

logger = logging.getLogger(__name__)

REPORTS_TABLE = "reports"
VIOLATIONS_CATALOG_TABLE = "violations_catalog"
INTEGRITY_CHECKS_TABLE = "integrity_checks"

CONFIDENCE_THRESHOLD = 0.6

# (check_type stored in integrity_checks, check function) — each check function
# takes (image_path, report) and returns (score, flagged).
INTEGRITY_CHECKS = [
    ("duplicate", duplicate_check.check),
    ("time_gps", time_gps_check.check),
    ("spoof", spoof_check.check),
]

# Maps YOLOv8 class names to violations_catalog.violation_type. motorcycle,
# number_plate and with_helmet aren't violations, so they have no mapping.
# signal_jump has no model class at all — stays rule-based/unimplemented for now
# (see build order in backend/CLAUDE.md).
DETECTED_CLASS_TO_VIOLATION_TYPE = {
    "without_helmet": "no_helmet",
    "Triple_riding": "triple_riding",
}


def get_report(report_id: str) -> dict | None:
    result = supabase.table(REPORTS_TABLE).select("*").eq("id", report_id).execute()
    return result.data[0] if result.data else None


def _get_violation_catalog_entry(violation_type: str) -> dict | None:
    result = (
        supabase.table(VIOLATIONS_CATALOG_TABLE)
        .select("*")
        .eq("violation_type", violation_type)
        .execute()
    )
    return result.data[0] if result.data else None


def advance_to_analyzing(report_id: str, status: str) -> dict | None:
    """Transition a report from 'pending' to 'analyzing'; no-op otherwise.

    This just flips the status so the webhook -> analysis handoff is provable;
    analyze_report() below does the actual AI work.
    """
    if status != "pending":
        logger.info("Report %s has status '%s', not 'pending' — no action taken", report_id, status)
        return None

    result = (
        supabase.table(REPORTS_TABLE)
        .update({"status": "analyzing"})
        .eq("id", report_id)
        .execute()
    )
    updated = result.data[0] if result.data else None
    logger.info("Report %s status updated: pending -> analyzing", report_id)
    return updated


def _run_integrity_checks(image_path: str, report: dict) -> list[dict]:
    """Run the duplicate/time-gps/spoof checks and return the integrity_checks
    rows to insert (not yet inserted).
    """
    rows = []
    for check_type, check_fn in INTEGRITY_CHECKS:
        score, flagged = check_fn(image_path, report)
        rows.append(
            {
                "report_id": report["id"],
                "check_type": check_type,
                "score": score,
                "flagged": flagged,
            }
        )
    return rows


def analyze_report(report_id: str) -> dict | None:
    """Run the AI + integrity pipeline against a report's raw image and store
    the results: detected violation confidence, OCR'd plate text, (if the
    detected class maps to a catalog entry) violation_type_id/fine_amount, one
    integrity_checks row per check, and the face-blurred image path. Sets
    status to 'flagged' if any integrity check flagged the report, otherwise
    'verified' above the confidence threshold or 'flagged' below it — a
    failed/low-confidence read is never silently auto-rejected.
    """
    report = get_report(report_id)
    if report is None:
        return None

    image_path = report["raw_image_path"]
    detected_class, confidence = ai_engine.detect_violation(image_path)
    plate_bbox = ai_engine.detect_plate_bbox(image_path)
    plate_text = ai_engine.read_plate(image_path, plate_bbox)

    integrity_rows = _run_integrity_checks(image_path, report)
    if integrity_rows:
        supabase.table(INTEGRITY_CHECKS_TABLE).insert(integrity_rows).execute()
    any_flagged = any(row["flagged"] for row in integrity_rows)

    blurred_image_path = face_blur.blur_faces(image_path)

    update: dict = {
        "ai_confidence": confidence,
        "vehicle_number_raw": plate_text,
        "blurred_image_path": blurred_image_path,
        "status": "flagged" if any_flagged else ("verified" if confidence > CONFIDENCE_THRESHOLD else "flagged"),
    }

    violation_type = DETECTED_CLASS_TO_VIOLATION_TYPE.get(detected_class)
    if violation_type is not None:
        catalog_entry = _get_violation_catalog_entry(violation_type)
        if catalog_entry is not None:
            update["violation_type_id"] = catalog_entry["id"]
            update["fine_amount"] = catalog_entry["fine_amount"]
        else:
            logger.warning("No violations_catalog entry found for '%s'", violation_type)
    else:
        logger.info(
            "Detected class '%s' has no violation mapping; leaving violation_type_id/fine_amount unchanged",
            detected_class,
        )

    result = supabase.table(REPORTS_TABLE).update(update).eq("id", report_id).execute()
    updated = result.data[0] if result.data else None

    logger.info(
        "Report %s analyzed: class=%s confidence=%.4f plate=%r integrity_flagged=%s status=%s",
        report_id,
        detected_class,
        confidence,
        plate_text,
        any_flagged,
        update["status"],
    )
    return updated
