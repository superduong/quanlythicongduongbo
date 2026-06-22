"""Domain event definitions for event-driven architecture."""

from enum import Enum
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field
from datetime import datetime, timezone


class EventType(str, Enum):
    BOQ_IMPORTED = "boq.imported"
    BOQ_ITEM_UPDATED = "boq.item.updated"
    WORKLOG_CREATED = "worklog.created"
    WORKLOG_PROGRESS = "worklog.progress"
    INVENTORY_TRANSACTION = "inventory.transaction"
    INVENTORY_LOW_STOCK = "inventory.low_stock"
    AI_REPORT_GENERATED = "ai.report.generated"


class DomainEvent(BaseModel):
    event_type: EventType
    project_id: UUID | None = None
    payload: dict[str, Any] = Field(default_factory=dict)
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    correlation_id: str | None = None


async def publish_event(redis_client, event: DomainEvent, stream: str = "domain_events") -> str:
    """Publish event to Redis stream."""
    data = event.model_dump(mode="json")
    message_id = await redis_client.xadd(stream, {"data": str(data)})
    return message_id
