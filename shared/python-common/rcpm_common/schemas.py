from typing import Generic, TypeVar
from uuid import UUID

from pydantic import BaseModel, Field

T = TypeVar("T")


class APIResponse(BaseModel, Generic[T]):
    success: bool = True
    data: T | None = None
    meta: dict | None = None
    errors: list[str] | None = None


class PaginationParams(BaseModel):
    page: int = Field(1, ge=1)
    size: int = Field(50, ge=1, le=500)


class PaginatedMeta(BaseModel):
    page: int
    size: int
    total: int
    pages: int


class ProjectBase(BaseModel):
    code: str
    name: str
    description: str | None = None
    location: str | None = None


class ProjectCreate(ProjectBase):
    start_date: str | None = None
    end_date: str | None = None
    budget: float | None = None


class ProjectResponse(ProjectBase):
    id: UUID
    status: str
    progress_pct: float = 0

    model_config = {"from_attributes": True}
