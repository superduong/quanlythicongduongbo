from typing import Any
from uuid import UUID

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.registry import MetricDefinition


async def execute_metric(
    db: AsyncSession,
    metric: MetricDefinition,
    project_id: UUID | None = None,
    limit: int = 20,
) -> list[dict[str, Any]]:
    params: dict[str, Any] = {"project_id": str(project_id) if project_id else None}
    sql = metric.sql
    if "LIMIT" not in sql.upper():
        sql = f"{sql}\nLIMIT :limit"
        params["limit"] = limit

    result = await db.execute(text(sql), params)
    rows = result.mappings().all()
    return [dict(r) for r in rows]
