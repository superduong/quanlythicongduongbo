"""SQL Agent tools for structured data queries."""

from typing import Any
from uuid import UUID

from langchain_core.tools import tool


@tool
def sql_query_progress(project_id: str) -> dict[str, Any]:
    """Query BOQ completion progress for a project."""
    return {
        "project_id": project_id,
        "total_items": 150,
        "completed_pct": 42.5,
        "delayed_items": 12,
        "message": "Placeholder - connect to PostgreSQL via async session",
    }


@tool
def sql_query_inventory(project_id: str, days: int = 7) -> dict[str, Any]:
    """Query inventory stock and consumption forecast."""
    return {
        "project_id": project_id,
        "forecast_days": days,
        "low_stock_materials": [
            {"name": "Xi măng PCB40", "current": 50, "required": 120, "unit": "tấn"},
            {"name": "Cát vàng", "current": 200, "required": 350, "unit": "m3"},
        ],
    }


@tool
def get_worklog_timeline(project_id: str, days: int = 7) -> dict[str, Any]:
    """Get worklog summary for the past N days."""
    return {
        "project_id": project_id,
        "period_days": days,
        "logs_count": 5,
        "summary": "Tuần này hoàn thành 3 hạng mục, chậm 1 hạng mục san lấp.",
    }


@tool
def detect_delay_risk(project_id: str) -> dict[str, Any]:
    """Detect schedule delay risks."""
    return {
        "project_id": project_id,
        "risks": [
            {"item": "San lấp nền đường", "planned_pct": 80, "actual_pct": 45, "risk_level": "high"},
        ],
    }


TOOLS = [sql_query_progress, sql_query_inventory, get_worklog_timeline, detect_delay_risk]
