import json
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import StreamingResponse
from langchain_core.messages import HumanMessage
from openai import OpenAI
from sse_starlette.sse import EventSourceResponse

from rcpm_common.auth import CurrentUser, get_current_user
from rcpm_common.config import get_settings
from rcpm_common.schemas import APIResponse

from app.agents.graph import run_assistant
from app.agents.tools import detect_delay_risk, sql_query_inventory, sql_query_progress
from app.schemas import (
    BOQDetectRequest,
    BOQStructureDetection,
    ChartSpecResponse,
    ChatRequest,
    ChatResponse,
    WorklogGenerateRequest,
    WorklogGenerateResponse,
)
from app.services.analytics_client import resolve_chart
from app.services.chart_intent import should_generate_chart
from app.services.llm import get_llm

router = APIRouter()


@router.post("/chat", response_model=APIResponse[ChatResponse])
async def chat(
    request: Request,
    data: ChatRequest,
    _: CurrentUser = Depends(get_current_user),
):
    project_id = str(data.project_id) if data.project_id else ""
    chart_data = None
    token = request.headers.get("Authorization", "").replace("Bearer ", "")

    # Phase 1 BI: semantic layer → chart in chat
    if should_generate_chart(data.message) and token:
        chart_data = await resolve_chart(data.message, project_id or None, token)
        if chart_data:
            insight = chart_data.get("insight") or ""
            title = chart_data.get("title", "Báo cáo BI")
            message = (
                f"## {title}\n\n"
                f"{insight}\n\n"
                f"_Biểu đồ được tạo từ Semantic Layer · metric: `{chart_data.get('metric_id')}`_"
            )
            return APIResponse(
                data=ChatResponse(
                    session_id=data.session_id or uuid4(),
                    message=message,
                    agent_used="bi-analytics",
                    chart=ChartSpecResponse(**chart_data),
                )
            )

    context_parts = []
    if project_id:
        progress = sql_query_progress.invoke({"project_id": project_id})
        inventory = sql_query_inventory.invoke({"project_id": project_id})
        context_parts.append(f"Tiến độ: {json.dumps(progress, ensure_ascii=False)}")
        context_parts.append(f"Vật tư: {json.dumps(inventory, ensure_ascii=False)}")

    try:
        result = await run_assistant(project_id, data.message, "\n".join(context_parts))
    except Exception as e:
        raise HTTPException(
            status_code=503,
            detail=f"AI service error: {str(e)[:200]}",
        ) from e

    return APIResponse(
        data=ChatResponse(
            session_id=data.session_id or uuid4(),
            message=result["answer"],
            agent_used=result.get("agent_used"),
        )
    )


@router.post("/chat/stream")
async def chat_stream(data: ChatRequest, _: CurrentUser = Depends(get_current_user)):
    async def generate():
        result = await run_assistant(
            str(data.project_id) if data.project_id else "",
            data.message,
        )
        for word in result["answer"].split():
            yield {"event": "token", "data": json.dumps({"token": word + " "})}
        yield {"event": "done", "data": json.dumps({"agent": result.get("agent_used")})}

    return EventSourceResponse(generate())


@router.post("/boq/detect-structure", response_model=APIResponse[BOQStructureDetection])
async def detect_boq_structure(data: BOQDetectRequest):
    """AI auto-detect BOQ Excel column structure."""
    llm = get_llm()
    prompt = """Phân tích cấu trúc file BOQ Excel và trả về JSON:
    {"columns": {"A": "item_code", "B": "category", ...}, "header_row": 1, "data_start_row": 2, "hierarchy_column": "B", "confidence": 0.9}
    Mapping fields: item_code, category, work_item, unit, quantity, unit_price, total_amount, norm_code"""

    response = llm.invoke([HumanMessage(content=prompt)])
    try:
        import re
        match = re.search(r"\{.*\}", response.content, re.DOTALL)
        parsed = json.loads(match.group()) if match else {}
    except Exception:
        parsed = {
            "columns": {"A": "item_code", "B": "category", "C": "work_item", "D": "unit", "E": "quantity", "F": "unit_price", "G": "total_amount", "H": "norm_code"},
            "header_row": 1,
            "data_start_row": 2,
            "confidence": 0.7,
        }

    return APIResponse(data=BOQStructureDetection(**parsed))


@router.post("/worklog/generate", response_model=APIResponse[WorklogGenerateResponse])
async def generate_worklog(data: WorklogGenerateRequest):
    """AI generate construction journal from images and notes."""
    llm = get_llm()
    prompt = f"""Viết nhật ký thi công đường bộ chuyên nghiệp bằng tiếng Việt.
    Ghi chú công trường: {data.notes or 'Không có'}
    Số ảnh đính kèm: {len(data.image_urls)}
    Format: Thời tiết, công việc thực hiện, khối lượng, nhân lực thiết bị, ghi chú."""

    response = llm.invoke([HumanMessage(content=prompt)])
    risks = detect_delay_risk.invoke({"project_id": data.project_id})

    return APIResponse(
        data=WorklogGenerateResponse(
            content=response.content,
            delay_warnings=[r.get("item", "") for r in risks.get("risks", [])],
        )
    )


@router.post("/inventory/forecast")
async def forecast_inventory(project_id: UUID, days: int = 7, _: CurrentUser = Depends(get_current_user)):
    result = sql_query_inventory.invoke({"project_id": str(project_id), "days": days})
    return APIResponse(data=result)
