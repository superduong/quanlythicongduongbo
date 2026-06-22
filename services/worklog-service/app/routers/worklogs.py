from datetime import date
from uuid import UUID

import httpx
from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from rcpm_common.auth import CurrentUser, get_current_user
from rcpm_common.config import get_settings
from rcpm_common.database import get_db
from rcpm_common.schemas import APIResponse

from app.models import WorkLog, WorkLogImage, WorkProgress
from app.schemas import AIGenerateRequest, ProgressUpdate, WorkLogCreate, WorkLogResponse
from app.services.image_processor import compress_image

router = APIRouter()


@router.post("/{project_id}/worklogs", response_model=APIResponse[WorkLogResponse])
async def create_worklog(
    project_id: UUID,
    data: WorkLogCreate,
    current: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    log = WorkLog(
        project_id=project_id,
        log_date=data.log_date,
        title=data.title,
        content=data.content,
        weather=data.weather,
        temperature=data.temperature,
        gps_lat=data.gps_lat,
        gps_lng=data.gps_lng,
        gps_address=data.gps_address,
        created_by=current.id,
    )
    db.add(log)
    await db.flush()
    await db.refresh(log)
    return APIResponse(data=WorkLogResponse.model_validate(log))


@router.get("/{project_id}/worklogs", response_model=APIResponse[list[WorkLogResponse]])
async def list_worklogs(
    project_id: UUID,
    from_date: date | None = Query(None),
    to_date: date | None = Query(None),
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    _: CurrentUser = Depends(get_current_user),
):
    query = select(WorkLog).where(WorkLog.project_id == project_id)
    if from_date:
        query = query.where(WorkLog.log_date >= from_date)
    if to_date:
        query = query.where(WorkLog.log_date <= to_date)
    query = query.order_by(WorkLog.log_date.desc()).offset((page - 1) * size).limit(size)
    result = await db.execute(query)
    logs = result.scalars().all()
    return APIResponse(data=[WorkLogResponse.model_validate(l) for l in logs])


@router.post("/{project_id}/worklogs/{log_id}/progress")
async def update_progress(
    project_id: UUID,
    log_id: UUID,
    data: ProgressUpdate,
    log_date: date,
    db: AsyncSession = Depends(get_db),
    _: CurrentUser = Depends(get_current_user),
):
    progress = WorkProgress(
        work_log_id=log_id,
        log_date=log_date,
        boq_item_id=data.boq_item_id,
        progress_pct=data.progress_pct,
        quantity_done=data.quantity_done,
        notes=data.notes,
    )
    db.add(progress)
    await db.flush()
    return APIResponse(data={"id": str(progress.id), "progress_pct": float(data.progress_pct)})


@router.post("/{project_id}/worklogs/{log_id}/images")
async def upload_images(
    project_id: UUID,
    log_id: UUID,
    log_date: date,
    files: list[UploadFile] = File(...),
    db: AsyncSession = Depends(get_db),
    _: CurrentUser = Depends(get_current_user),
):
    uploaded = []
    for f in files:
        content = await f.read()
        if len(content) > 10 * 1024 * 1024:
            raise HTTPException(400, f"File {f.filename} too large")
        full, thumb = compress_image(content)
        # In production: upload to MinIO
        img = WorkLogImage(
            work_log_id=log_id,
            log_date=log_date,
            file_path=f"worklog-images/{log_id}/{f.filename}",
            thumbnail_path=f"worklog-images/{log_id}/thumb_{f.filename}",
            file_size=len(full),
        )
        db.add(img)
        uploaded.append(str(img.id))
    await db.flush()
    return APIResponse(data={"uploaded": uploaded})


@router.post("/{project_id}/worklogs/ai/generate")
async def ai_generate_journal(
    project_id: UUID,
    data: AIGenerateRequest,
    _: CurrentUser = Depends(get_current_user),
):
    settings = get_settings()
    async with httpx.AsyncClient() as client:
        resp = await client.post(
            "http://ai-service:8005/ai/worklog/generate",
            json={
                "project_id": str(project_id),
                "work_log_id": str(data.work_log_id),
                "image_urls": data.image_urls,
                "notes": data.notes,
            },
            timeout=180.0,
        )
        if resp.status_code != 200:
            raise HTTPException(502, "AI generation failed")
        return APIResponse(data=resp.json().get("data"))
