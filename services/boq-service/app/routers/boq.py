import json
import uuid
from uuid import UUID

import httpx
from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sse_starlette.sse import EventSourceResponse

from rcpm_common.auth import CurrentUser, get_current_user
from rcpm_common.config import get_settings
from rcpm_common.database import get_db
from rcpm_common.schemas import APIResponse, PaginatedMeta

from app.models import BOQImport, BOQItem
from app.schemas import BOQImportResponse, BOQItemResponse, BOQItemUpdate, BOQStructureDetection
from app.services.minio_client import upload_boq_file
from app.tasks import process_boq_import

router = APIRouter()
ALLOWED_EXTENSIONS = {".xlsx", ".xls"}


@router.post("/{project_id}/boq/upload", response_model=APIResponse[BOQImportResponse])
async def upload_boq(
    project_id: UUID,
    file: UploadFile = File(...),
    current: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if not file.filename:
        raise HTTPException(400, "Filename required")
    ext = "." + file.filename.rsplit(".", 1)[-1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(400, "Only .xlsx and .xls files allowed")

    content = await file.read()
    if len(content) > 50 * 1024 * 1024:
        raise HTTPException(400, "File too large (max 50MB)")

    file_path = await upload_boq_file(content, file.filename)

    imp = BOQImport(
        project_id=project_id,
        file_name=file.filename,
        file_path=file_path,
        status="processing",
        imported_by=current.id,
    )
    db.add(imp)
    await db.flush()
    await db.refresh(imp)

    process_boq_import.delay(str(imp.id), file_path, str(project_id), str(current.id))

    return APIResponse(data=BOQImportResponse.model_validate(imp))


@router.get("/{project_id}/boq/import/{job_id}/status", response_model=APIResponse[BOQImportResponse])
async def import_status(
    project_id: UUID,
    job_id: UUID,
    db: AsyncSession = Depends(get_db),
    _: CurrentUser = Depends(get_current_user),
):
    result = await db.execute(
        select(BOQImport).where(BOQImport.id == job_id, BOQImport.project_id == project_id)
    )
    imp = result.scalar_one_or_none()
    if not imp:
        raise HTTPException(404, "Import job not found")
    return APIResponse(data=BOQImportResponse.model_validate(imp))


@router.get("/{project_id}/boq/items", response_model=APIResponse[list[BOQItemResponse]])
async def list_boq_items(
    project_id: UUID,
    parent_id: UUID | None = None,
    search: str | None = None,
    page: int = Query(1, ge=1),
    size: int = Query(50, ge=1, le=500),
    db: AsyncSession = Depends(get_db),
    _: CurrentUser = Depends(get_current_user),
):
    query = select(BOQItem).where(BOQItem.project_id == project_id)
    if parent_id:
        query = query.where(BOQItem.parent_id == parent_id)
    else:
        query = query.where(BOQItem.parent_id.is_(None))
    if search:
        query = query.where(BOQItem.work_item.ilike(f"%{search}%"))

    count_q = select(func.count()).select_from(query.subquery())
    total = (await db.execute(count_q)).scalar() or 0

    query = query.order_by(BOQItem.sort_order).offset((page - 1) * size).limit(size)
    result = await db.execute(query)
    items = result.scalars().all()

    return APIResponse(
        data=[BOQItemResponse.model_validate(i) for i in items],
        meta=PaginatedMeta(page=page, size=size, total=total, pages=(total + size - 1) // size).model_dump(),
    )


@router.get("/{project_id}/boq/items/stream")
async def stream_boq_items(
    project_id: UUID,
    db: AsyncSession = Depends(get_db),
    _: CurrentUser = Depends(get_current_user),
):
    """SSE stream for large BOQ datasets (virtualized table)."""

    async def event_generator():
        offset = 0
        batch_size = 100
        while True:
            result = await db.execute(
                select(BOQItem)
                .where(BOQItem.project_id == project_id)
                .order_by(BOQItem.sort_order)
                .offset(offset)
                .limit(batch_size)
            )
            items = result.scalars().all()
            if not items:
                yield {"event": "done", "data": json.dumps({"complete": True})}
                break
            for item in items:
                yield {
                    "event": "item",
                    "data": json.dumps(BOQItemResponse.model_validate(item).model_dump(mode="json")),
                }
            offset += batch_size

    return EventSourceResponse(event_generator())


@router.patch("/{project_id}/boq/items/{item_id}", response_model=APIResponse[BOQItemResponse])
async def update_boq_item(
    project_id: UUID,
    item_id: UUID,
    data: BOQItemUpdate,
    db: AsyncSession = Depends(get_db),
    _: CurrentUser = Depends(get_current_user),
):
    result = await db.execute(
        select(BOQItem).where(BOQItem.id == item_id, BOQItem.project_id == project_id)
    )
    item = result.scalar_one_or_none()
    if not item:
        raise HTTPException(404, "Item not found")

    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(item, field, value)
    await db.flush()
    return APIResponse(data=BOQItemResponse.model_validate(item))


@router.post("/{project_id}/boq/ai/detect-structure", response_model=APIResponse[BOQStructureDetection])
async def ai_detect_structure(
    project_id: UUID,
    import_id: UUID,
    db: AsyncSession = Depends(get_db),
    _: CurrentUser = Depends(get_current_user),
):
    settings = get_settings()
    async with httpx.AsyncClient() as client:
        resp = await client.post(
            f"{settings.ai_service_url}/ai/boq/detect-structure",
            json={"project_id": str(project_id), "import_id": str(import_id)},
            timeout=120.0,
        )
        if resp.status_code != 200:
            raise HTTPException(502, "AI service unavailable")
        return APIResponse(data=BOQStructureDetection(**resp.json()["data"]))
