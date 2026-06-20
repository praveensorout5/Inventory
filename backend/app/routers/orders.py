"""
Order CRUD endpoints.

Provides:
  POST   /orders        – create an order (with inventory validation)
  GET    /orders        – list all orders
  GET    /orders/{id}   – get a single order with items
  PUT    /orders/{id}   – update order status
  DELETE /orders/{id}   – delete an order
"""

from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.models.order import Order
from app.schemas.order import OrderCreate, OrderUpdateStatus, OrderResponse
from app.services.order_service import (
    create_order as svc_create_order,
    update_order_status as svc_update_status,
    InsufficientStockError,
)

router = APIRouter(prefix="/orders", tags=["Orders"])


# ---------------------------------------------------------------------------
# CREATE
# ---------------------------------------------------------------------------
@router.post("/", response_model=OrderResponse, status_code=201)
def create_order(payload: OrderCreate, db: Session = Depends(get_db)):
    """
    Create a new order.

    The service layer will:
      1. Lock product rows.
      2. Validate stock availability.
      3. Deduct inventory.
      4. Persist the order.

    Returns 400 if stock is insufficient.
    """
    try:
        order = svc_create_order(
            db=db,
            customer_id=payload.customer_id,
            items=payload.items,
        )
    except InsufficientStockError as exc:
        raise HTTPException(
            status_code=400,
            detail={
                "success": False,
                "message": "Insufficient inventory",
            },
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    return order


# ---------------------------------------------------------------------------
# READ (list)
# ---------------------------------------------------------------------------
@router.get("/", response_model=List[OrderResponse])
def list_orders(db: Session = Depends(get_db)):
    """Return all orders with their line-items, newest first."""
    return (
        db.query(Order)
        .options(joinedload(Order.items))
        .order_by(Order.order_date.desc())
        .all()
    )


# ---------------------------------------------------------------------------
# READ (single)
# ---------------------------------------------------------------------------
@router.get("/{order_id}", response_model=OrderResponse)
def get_order(order_id: int, db: Session = Depends(get_db)):
    """Retrieve a single order with its items."""
    order = (
        db.query(Order)
        .options(joinedload(Order.items))
        .filter(Order.id == order_id)
        .first()
    )
    if not order:
        raise HTTPException(status_code=404, detail="Order not found.")
    return order


# ---------------------------------------------------------------------------
# UPDATE (status only)
# ---------------------------------------------------------------------------
@router.put("/{order_id}", response_model=OrderResponse)
def update_order(
    order_id: int, payload: OrderUpdateStatus, db: Session = Depends(get_db)
):
    """Update the status of an existing order."""
    order = (
        db.query(Order)
        .options(joinedload(Order.items))
        .filter(Order.id == order_id)
        .first()
    )
    if not order:
        raise HTTPException(status_code=404, detail="Order not found.")

    try:
        order = svc_update_status(db, order, payload.status)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    return order


# ---------------------------------------------------------------------------
# DELETE
# ---------------------------------------------------------------------------
@router.delete("/{order_id}", status_code=204)
def delete_order(order_id: int, db: Session = Depends(get_db)):
    """Delete an order by ID. Items are cascade-deleted."""
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found.")
    db.delete(order)
    db.commit()
