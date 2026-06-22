from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from rcpm_common.auth import CurrentUser, UserRole, require_roles
from rcpm_common.database import get_db
from rcpm_common.schemas import APIResponse

from app.models import User
from app.schemas import UserResponse

router = APIRouter()


@router.get("", response_model=APIResponse[list[UserResponse]])
async def list_users(
    _: CurrentUser = Depends(require_roles(UserRole.ADMIN)),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(User).where(User.is_active == True).limit(100))
    users = result.scalars().all()
    return APIResponse(data=[UserResponse.model_validate(u) for u in users])
