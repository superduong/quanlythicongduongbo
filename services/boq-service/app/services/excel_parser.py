"""Excel BOQ parser preserving merge cells, colors, and hierarchy."""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation
from io import BytesIO
from typing import Any

from openpyxl import load_workbook
from openpyxl.cell.cell import Cell
from openpyxl.styles import Color
from openpyxl.utils import get_column_letter


@dataclass
class ParsedBOQRow:
    row_index: int
    sheet_name: str
    level: int = 0
    item_code: str | None = None
    category: str | None = None
    work_item: str = ""
    unit: str | None = None
    quantity: Decimal | None = None
    unit_price: Decimal | None = None
    total_amount: Decimal | None = None
    norm_code: str | None = None
    is_group: bool = False
    cell_style: dict[str, Any] = field(default_factory=dict)
    row_metadata: dict[str, Any] = field(default_factory=dict)


# Default column mapping (overridden by AI detection)
DEFAULT_COLUMN_MAP = {
    "A": "item_code",
    "B": "category",
    "C": "work_item",
    "D": "unit",
    "E": "quantity",
    "F": "unit_price",
    "G": "total_amount",
    "H": "norm_code",
}


def _color_to_hex(color: Color | None) -> str | None:
    if color and color.rgb and isinstance(color.rgb, str):
        rgb = color.rgb
        return f"#{rgb[2:]}" if len(rgb) == 8 else f"#{rgb}"
    return None


def _extract_cell_style(cell: Cell, merged_ranges: set[str]) -> dict[str, Any]:
    style: dict[str, Any] = {}
    if cell.font and cell.font.bold:
        style["font_bold"] = True
    if cell.fill and cell.fill.fgColor:
        style["bg_color"] = _color_to_hex(cell.fill.fgColor)
    coord = cell.coordinate
    for merge_range in merged_ranges:
        if coord in merge_range or _cell_in_range(coord, merge_range):
            style["merge_range"] = merge_range
            break
    if cell.alignment and cell.alignment.indent:
        style["indent"] = cell.alignment.indent
    return style


def _cell_in_range(coord: str, merge_range: str) -> bool:
    try:
        from openpyxl.utils import range_boundaries

        min_col, min_row, max_col, max_row = range_boundaries(merge_range)
        from openpyxl.utils import column_index_from_string

        col = column_index_from_string("".join(c for c in coord if c.isalpha()))
        row = int("".join(c for c in coord if c.isdigit()))
        return min_row <= row <= max_row and min_col <= col <= max_col
    except Exception:
        return False


def _to_decimal(value: Any) -> Decimal | None:
    if value is None:
        return None
    try:
        if isinstance(value, (int, float)):
            return Decimal(str(value))
        cleaned = str(value).replace(",", "").strip()
        if not cleaned:
            return None
        return Decimal(cleaned)
    except (InvalidOperation, ValueError):
        return None


def _detect_level(cell_style: dict, work_item: str) -> int:
    indent = cell_style.get("indent", 0)
    if indent:
        return indent
    if cell_style.get("font_bold"):
        return 0
    leading_spaces = len(work_item) - len(work_item.lstrip())
    return min(leading_spaces // 2, 5)


def parse_excel_boq(
    file_content: bytes,
    column_map: dict[str, str] | None = None,
    header_row: int = 1,
    data_start_row: int = 2,
) -> list[ParsedBOQRow]:
    """Parse multi-sheet Excel BOQ file into structured rows."""
    column_map = column_map or DEFAULT_COLUMN_MAP
    wb = load_workbook(BytesIO(file_content), data_only=True, read_only=False)
    all_rows: list[ParsedBOQRow] = []

    for sheet_name in wb.sheetnames:
        ws = wb[sheet_name]
        merged_ranges = {str(m) for m in ws.merged_cells.ranges}

        for row_idx, row in enumerate(ws.iter_rows(min_row=data_start_row), start=data_start_row):
            row_data: dict[str, Any] = {}
            styles: list[dict] = []

            for cell in row:
                col_letter = get_column_letter(cell.column)
                field_name = column_map.get(col_letter)
                if field_name:
                    row_data[field_name] = cell.value
                    styles.append(_extract_cell_style(cell, merged_ranges))

            work_item = str(row_data.get("work_item") or "").strip()
            if not work_item:
                continue

            combined_style = {}
            for s in styles:
                combined_style.update(s)

            is_group = combined_style.get("font_bold", False) and not row_data.get("quantity")
            level = _detect_level(combined_style, work_item)

            all_rows.append(
                ParsedBOQRow(
                    row_index=row_idx,
                    sheet_name=sheet_name,
                    level=level,
                    item_code=str(row_data.get("item_code") or "") or None,
                    category=str(row_data.get("category") or "") or None,
                    work_item=work_item,
                    unit=str(row_data.get("unit") or "") or None,
                    quantity=_to_decimal(row_data.get("quantity")),
                    unit_price=_to_decimal(row_data.get("unit_price")),
                    total_amount=_to_decimal(row_data.get("total_amount")),
                    norm_code=str(row_data.get("norm_code") or "") or None,
                    is_group=is_group,
                    cell_style=combined_style,
                    row_metadata={"sheet": sheet_name, "row": row_idx},
                )
            )

    wb.close()
    return all_rows


def build_tree_hierarchy(rows: list[ParsedBOQRow]) -> list[tuple[ParsedBOQRow, uuid.UUID | None]]:
    """Convert flat rows with levels into parent-child tree."""
    result: list[tuple[ParsedBOQRow, uuid.UUID | None]] = []
    stack: list[tuple[int, uuid.UUID]] = []

    for row in rows:
        item_id = uuid.uuid4()
        parent_id: uuid.UUID | None = None

        while stack and stack[-1][0] >= row.level:
            stack.pop()

        if stack:
            parent_id = stack[-1][1]

        result.append((row, parent_id))
        if row.is_group or row.level < 5:
            stack.append((row.level, item_id))

    return result
