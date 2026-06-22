from decimal import Decimal
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, Header, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from rcpm_common.auth import CurrentUser, get_current_user
from rcpm_common.database import get_db
from rcpm_common.schemas import APIResponse

from app.models import InventoryBatch, InventoryTransaction, Material, Warehouse
from app.services.fifo_lifo import process_outbound_fifo, process_outbound_lifo

router = APIRouter()


class TransactionCreate(BaseModel):
    type: str = Field(..., pattern="^(inbound|outbound|transfer|adjustment)$")
    material_id: UUID
    warehouse_id: UUID
    to_warehouse_id: UUID | None = None
    quantity: Decimal = Field(gt=0)
    unit_cost: Decimal | None = None
    batch_no: str | None = None
    boq_item_id: UUID | None = None
    project_id: UUID | None = None
    notes: str | None = None
    valuation_method: str = "fifo"


@router.get("/warehouses", response_model=APIResponse[list])
async def list_warehouses(db: AsyncSession = Depends(get_db), _: CurrentUser = Depends(get_current_user)):
    result = await db.execute(select(Warehouse).where(Warehouse.is_active == True))
    whs = result.scalars().all()
    return APIResponse(data=[{"id": str(w.id), "code": w.code, "name": w.name} for w in whs])


@router.get("/materials", response_model=APIResponse[list])
async def list_materials(
    category: str | None = None,
    db: AsyncSession = Depends(get_db),
    _: CurrentUser = Depends(get_current_user),
):
    query = select(Material)
    if category:
        query = query.where(Material.category == category)
    result = await db.execute(query)
    mats = result.scalars().all()
    return APIResponse(data=[{"id": str(m.id), "code": m.code, "name": m.name, "category": m.category, "unit": m.unit} for m in mats])


@router.post("/inventory/transactions", response_model=APIResponse[dict])
async def create_transaction(
    data: TransactionCreate,
    db: AsyncSession = Depends(get_db),
    current: CurrentUser = Depends(get_current_user),
    idempotency_key: str | None = Header(None, alias="X-Idempotency-Key"),
):
    if idempotency_key:
        existing = await db.execute(
            select(InventoryTransaction).where(InventoryTransaction.idempotency_key == idempotency_key)
        )
        if tx := existing.scalar_one_or_none():
            return APIResponse(data={"id": str(tx.id), "transaction_no": tx.transaction_no, "duplicate": True})

    tx_no = f"TXN-{uuid4().hex[:8].upper()}"

    if data.type == "inbound":
        batch = InventoryBatch(
            material_id=data.material_id,
            warehouse_id=data.warehouse_id,
            batch_no=data.batch_no or f"B-{uuid4().hex[:6]}",
            quantity=data.quantity,
            remaining_qty=data.quantity,
            unit_cost=data.unit_cost,
        )
        db.add(batch)
        await db.flush()
        batch_id = batch.id
    elif data.type == "outbound":
        deduct_fn = process_outbound_lifo if data.valuation_method == "lifo" else process_outbound_fifo
        try:
            deductions = await deduct_fn(db, data.material_id, data.warehouse_id, data.quantity)
        except ValueError as e:
            raise HTTPException(400, str(e))
        batch_id = deductions[0][0] if deductions else None
    else:
        batch_id = None

    tx = InventoryTransaction(
        transaction_no=tx_no,
        type=data.type,
        material_id=data.material_id,
        warehouse_id=data.warehouse_id,
        to_warehouse_id=data.to_warehouse_id,
        batch_id=batch_id,
        quantity=data.quantity,
        unit_cost=data.unit_cost,
        boq_item_id=data.boq_item_id,
        project_id=data.project_id,
        notes=data.notes,
        idempotency_key=idempotency_key,
        created_by=current.id,
    )
    db.add(tx)
    await db.flush()
    return APIResponse(data={"id": str(tx.id), "transaction_no": tx_no})


@router.get("/inventory/stock/{warehouse_id}", response_model=APIResponse[list])
async def get_stock(warehouse_id: UUID, db: AsyncSession = Depends(get_db), _: CurrentUser = Depends(get_current_user)):
    result = await db.execute(
        select(
            InventoryBatch.material_id,
            func.sum(InventoryBatch.remaining_qty).label("total_qty"),
        )
        .where(InventoryBatch.warehouse_id == warehouse_id, InventoryBatch.remaining_qty > 0)
        .group_by(InventoryBatch.material_id)
    )
    rows = result.all()
    return APIResponse(data=[{"material_id": str(r[0]), "quantity": float(r[1])} for r in rows])
