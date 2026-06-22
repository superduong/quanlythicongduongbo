"""BOQ import worker logic."""

import uuid
from datetime import datetime, timezone

from sqlalchemy import select, update

from rcpm_common.database import get_session_factory
from rcpm_common.events import DomainEvent, EventType, publish_event

from app.models import BOQImport, BOQItem
from app.services.excel_parser import build_tree_hierarchy, parse_excel_boq
from app.services.minio_client import get_minio_client


async def run_import(import_id: str, file_path: str, project_id: str, user_id: str) -> None:
    factory = get_session_factory()
    async with factory() as db:
        imp = await db.get(BOQImport, uuid.UUID(import_id))
        if not imp:
            return

        try:
            bucket, object_key = file_path.split("/", 1)
            client = get_minio_client()
            response = client.get_object(bucket, object_key)
            content = response.read()
            response.close()

            column_map = None
            header_row, data_start_row = 1, 2
            if imp.ai_structure:
                column_map = imp.ai_structure.get("columns")
                header_row = imp.ai_structure.get("header_row", 1)
                data_start_row = imp.ai_structure.get("data_start_row", 2)

            rows = parse_excel_boq(content, column_map, header_row, data_start_row)
            tree = build_tree_hierarchy(rows)

            id_map: dict[int, uuid.UUID] = {}
            sort_order = 0

            for parsed, parent_ref in tree:
                item_id = uuid.uuid4()
                id_map[parsed.row_index] = item_id

                parent_id = None
                if parent_ref:
                    parent_id = parent_ref

                item = BOQItem(
                    id=item_id,
                    project_id=uuid.UUID(project_id),
                    import_id=imp.id,
                    parent_id=parent_id,
                    level=parsed.level,
                    sort_order=sort_order,
                    item_code=parsed.item_code,
                    category=parsed.category,
                    work_item=parsed.work_item,
                    unit=parsed.unit,
                    quantity=parsed.quantity,
                    unit_price=parsed.unit_price,
                    total_amount=parsed.total_amount,
                    norm_code=parsed.norm_code,
                    cell_style=parsed.cell_style,
                    row_metadata=parsed.row_metadata,
                    is_group=parsed.is_group,
                )
                db.add(item)
                sort_order += 1

            imp.status = "completed"
            imp.total_items = len(rows)
            imp.completed_at = datetime.now(timezone.utc)
            await db.commit()

        except Exception as e:
            await db.execute(
                update(BOQImport)
                .where(BOQImport.id == imp.id)
                .values(status="failed", error_message=str(e))
            )
            await db.commit()
            raise
