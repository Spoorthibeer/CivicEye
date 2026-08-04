from typing import Any

from pydantic import BaseModel, Field


class ReportWebhookPayload(BaseModel):
    """Shape of the payload Supabase Database Webhooks send on table events."""

    model_config = {"populate_by_name": True}

    type: str
    table: str
    record: dict[str, Any]
    old_record: dict[str, Any] | None = None
    schema_name: str | None = Field(default=None, alias="schema")
