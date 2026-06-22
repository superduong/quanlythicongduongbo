from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException

from rcpm_common.auth import CurrentUser, get_current_user
from rcpm_common.database import get_db
from rcpm_common.schemas import APIResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas import ChartRequest, ChartSpec, MetricInfo, QueryRequest, ResolveChartRequest
from app.services.chart_builder import build_chart, build_insight
from app.services.intent_resolver import is_chart_request, resolve_metric
from app.services.query_engine import execute_metric
from app.services.registry import get_metric, list_metrics

router = APIRouter()


@router.get("/metrics", response_model=APIResponse[list[MetricInfo]])
async def get_metrics(_: CurrentUser = Depends(get_current_user)):
    items = [
        MetricInfo(
            id=m.id,
            label=m.label,
            description=m.description,
            dimensions=m.dimensions,
            measures=m.measures,
            default_chart=m.default_chart,
        )
        for m in list_metrics()
    ]
    return APIResponse(data=items)


@router.post("/query", response_model=APIResponse[dict])
async def query_metric(
    data: QueryRequest,
    db: AsyncSession = Depends(get_db),
    _: CurrentUser = Depends(get_current_user),
):
    try:
        metric = get_metric(data.metric)
    except KeyError as e:
        raise HTTPException(404, str(e)) from e

    rows = await execute_metric(db, metric, data.project_id, data.limit)
    return APIResponse(data={"metric": data.metric, "rows": rows, "count": len(rows)})


@router.post("/chart", response_model=APIResponse[ChartSpec])
async def generate_chart(
    data: ChartRequest,
    db: AsyncSession = Depends(get_db),
    _: CurrentUser = Depends(get_current_user),
):
    try:
        metric = get_metric(data.metric)
    except KeyError as e:
        raise HTTPException(404, str(e)) from e

    rows = await execute_metric(db, metric, data.project_id)
    chart_type = data.chart_type if data.chart_type != "auto" else metric.default_chart
    option = build_chart(metric, rows, chart_type)
    insight = build_insight(metric.id, rows)

    return APIResponse(
        data=ChartSpec(
            chart_type=chart_type,
            title=metric.label,
            metric_id=metric.id,
            echarts_option=option,
            rows=rows,
            insight=insight,
        )
    )


@router.post("/resolve-chart", response_model=APIResponse[ChartSpec])
async def resolve_and_chart(
    data: ResolveChartRequest,
    db: AsyncSession = Depends(get_db),
    _: CurrentUser = Depends(get_current_user),
):
    """NL question → pick metric → return chart spec (semantic layer entry point for AI)."""
    metric_id, chart_type = resolve_metric(data.question)
    return await generate_chart(
        ChartRequest(metric=metric_id, project_id=data.project_id, chart_type=chart_type, question=data.question),
        db,
        _,
    )
