from datetime import date
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, Field


class WorkLogCreate(BaseModel):
    log_date: date
    title: str | None = None
    content: str | None = None
    weather: str | None = None
    temperature: float | None = None
    gps_lat: float | None = None
    gps_lng: float | None = None
    gps_address: str | None = None


class WorkLogResponse(BaseModel):
    id: UUID
    project_id: UUID
    log_date: date
    title: str | None
    content: str | None
    weather: str | None
    temperature: Decimal | None
    gps_lat: Decimal | None
    gps_lng: Decimal | None
    ai_generated: bool
    status: str

    model_config = {"from_attributes": True}


class ProgressUpdate(BaseModel):
    boq_item_id: UUID
    progress_pct: Decimal = Field(ge=0, le=100)
    quantity_done: Decimal | None = None
    notes: str | None = None


class AIGenerateRequest(BaseModel):
    work_log_id: UUID
    image_urls: list[str] = []
    notes: str | None = None
