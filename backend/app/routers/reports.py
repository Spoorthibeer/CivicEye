import logging

from fastapi import APIRouter, HTTPException

from app.schemas.report import ReportWebhookPayload
from app.services import report_service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/reports", tags=["reports"])


@router.post("/webhook")
def reports_webhook(payload: ReportWebhookPayload):
    record = payload.record
    report_id = record.get("id")
    status = record.get("status")
    logger.info(
        "Webhook received: type=%s table=%s report_id=%s status=%s",
        payload.type,
        payload.table,
        report_id,
        status,
    )

    if not report_id or not status:
        raise HTTPException(status_code=400, detail="Webhook record missing 'id' or 'status'")

    updated = report_service.advance_to_analyzing(report_id, status)
    return {"received": True, "updated": updated is not None, "report": updated}


@router.post("/analyze/{report_id}")
def analyze_report(report_id: str):
    updated = report_service.analyze_report(report_id)
    if updated is None:
        raise HTTPException(status_code=404, detail="Report not found")

    return updated
