from typing import Any, Literal
from uuid import UUID

from pydantic import BaseModel, Field


class MetricInfo(BaseModel):
    id: str
    label: str
    description: str
    dimensions: list[str]
    measures: list[str]
    default_chart: str


class QueryRequest(BaseModel):
    metric: str
    project_id: UUID | None = None
    filters: dict[str, Any] = Field(default_factory=dict)
    chart_type: Literal["bar", "line", "pie", "auto"] = "auto"
    limit: int = Field(20, ge=1, le=100)


class ChartSpec(BaseModel):
    chart_type: str
    title: str
    metric_id: str
    echarts_option: dict[str, Any]
    rows: list[dict[str, Any]]
    insight: str | None = None


class ChartRequest(BaseModel):
    metric: str
    project_id: UUID | None = None
    question: str | None = None
    chart_type: Literal["bar", "line", "pie", "auto"] = "auto"


class ResolveChartRequest(BaseModel):
    """AI resolves natural language → metric + chart."""
    question: str
    project_id: UUID | None = None
