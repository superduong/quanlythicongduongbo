from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, Field


class CellStyle(BaseModel):
    bg_color: str | None = None
    font_bold: bool = False
    merge_range: str | None = None
    indent: int = 0


class BOQItemCreate(BaseModel):
    parent_id: UUID | None = None
    level: int = 0
    sort_order: int = 0
    item_code: str | None = None
    category: str | None = None
    work_item: str
    unit: str | None = None
    quantity: Decimal | None = None
    unit_price: Decimal | None = None
    total_amount: Decimal | None = None
    norm_code: str | None = None
    cell_style: CellStyle | None = None
    row_metadata: dict | None = None
    is_group: bool = False


class BOQItemResponse(BaseModel):
    id: UUID
    project_id: UUID
    parent_id: UUID | None
    level: int
    sort_order: int
    item_code: str | None
    category: str | None
    work_item: str
    unit: str | None
    quantity: Decimal | None
    unit_price: Decimal | None
    total_amount: Decimal | None
    norm_code: str | None
    progress_pct: Decimal
    completed_qty: Decimal
    cell_style: dict | None
    is_group: bool
    children: list["BOQItemResponse"] = []

    model_config = {"from_attributes": True}


class BOQImportResponse(BaseModel):
    id: UUID
    project_id: UUID
    file_name: str
    status: str
    total_items: int
    error_message: str | None
    ai_structure: dict | None

    model_config = {"from_attributes": True}


class BOQStructureDetection(BaseModel):
    columns: dict[str, str]
    header_row: int
    data_start_row: int
    hierarchy_column: str | None = None
    confidence: float = Field(ge=0, le=1)


class BOQItemUpdate(BaseModel):
    work_item: str | None = None
    quantity: Decimal | None = None
    unit_price: Decimal | None = None
    norm_code: str | None = None
    progress_pct: Decimal | None = None
