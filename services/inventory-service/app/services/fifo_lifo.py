"""FIFO/LIFO inventory valuation engine."""

from decimal import Decimal
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import InventoryBatch, InventoryTransaction


async def process_outbound_fifo(
    db: AsyncSession,
    material_id: UUID,
    warehouse_id: UUID,
    quantity: Decimal,
) -> list[tuple[UUID, Decimal, Decimal | None]]:
    """Deduct stock using FIFO. Returns list of (batch_id, qty_deducted, unit_cost)."""
    result = await db.execute(
        select(InventoryBatch)
        .where(
            InventoryBatch.material_id == material_id,
            InventoryBatch.warehouse_id == warehouse_id,
            InventoryBatch.remaining_qty > 0,
        )
        .order_by(InventoryBatch.received_at.asc())
    )
    batches = result.scalars().all()
    remaining = quantity
    deductions: list[tuple[UUID, Decimal, Decimal | None]] = []

    for batch in batches:
        if remaining <= 0:
            break
        deduct = min(remaining, batch.remaining_qty)
        batch.remaining_qty -= deduct
        deductions.append((batch.id, deduct, batch.unit_cost))
        remaining -= deduct

    if remaining > 0:
        raise ValueError(f"Insufficient stock: short by {remaining}")

    return deductions


async def process_outbound_lifo(
    db: AsyncSession,
    material_id: UUID,
    warehouse_id: UUID,
    quantity: Decimal,
) -> list[tuple[UUID, Decimal, Decimal | None]]:
    result = await db.execute(
        select(InventoryBatch)
        .where(
            InventoryBatch.material_id == material_id,
            InventoryBatch.warehouse_id == warehouse_id,
            InventoryBatch.remaining_qty > 0,
        )
        .order_by(InventoryBatch.received_at.desc())
    )
    batches = result.scalars().all()
    remaining = quantity
    deductions: list[tuple[UUID, Decimal, Decimal | None]] = []

    for batch in batches:
        if remaining <= 0:
            break
        deduct = min(remaining, batch.remaining_qty)
        batch.remaining_qty -= deduct
        deductions.append((batch.id, deduct, batch.unit_cost))
        remaining -= deduct

    if remaining > 0:
        raise ValueError(f"Insufficient stock: short by {remaining}")

    return deductions
