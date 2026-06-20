"""
Order service – encapsulates the core inventory/order business logic.

Key responsibilities:
  1. Validate stock availability before accepting an order.
  2. Atomically deduct stock using SELECT … FOR UPDATE to prevent races.
  3. Restore stock when an order is cancelled.
  4. Calculate and persist the order total from line-item prices.
"""

from decimal import Decimal
from typing import List

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.product import Product
from app.models.order import Order
from app.models.order_item import OrderItem
from app.schemas.order import OrderItemCreate


class InsufficientStockError(Exception):
    """Raised when a product does not have enough stock for the order."""

    def __init__(self, product_name: str, available: int, requested: int):
        self.product_name = product_name
        self.available = available
        self.requested = requested
        super().__init__(
            f"Insufficient stock for '{product_name}': "
            f"available={available}, requested={requested}"
        )


def create_order(
    db: Session,
    customer_id: int,
    items: List[OrderItemCreate],
) -> Order:
    """
    Create a new order inside a single database transaction.

    Steps:
      1. Lock the required product rows (SELECT … FOR UPDATE).
      2. Verify stock >= requested quantity for every item.
      3. Deduct stock and record the unit price at time of purchase.
      4. Compute and store the order total.

    Raises:
        InsufficientStockError  – if any product lacks stock.
    """

    # --- 1. Lock & fetch all required products in one query ----------------
    product_ids = [item.product_id for item in items]
    products = (
        db.execute(
            select(Product)
            .where(Product.id.in_(product_ids))
            .with_for_update()  # row-level lock
        )
        .scalars()
        .all()
    )

    # Build a lookup dict for O(1) access
    product_map = {p.id: p for p in products}

    # --- 2. Validate stock -------------------------------------------------
    order_items: list[OrderItem] = []
    total = Decimal("0.00")

    for item in items:
        product = product_map.get(item.product_id)
        if product is None:
            raise ValueError(f"Product with id {item.product_id} not found.")

        if product.stock_quantity < item.quantity:
            raise InsufficientStockError(
                product_name=product.name,
                available=product.stock_quantity,
                requested=item.quantity,
            )

        # --- 3. Deduct stock -----------------------------------------------
        product.stock_quantity -= item.quantity

        line_total = Decimal(str(product.price)) * item.quantity
        total += line_total

        order_items.append(
            OrderItem(
                product_id=product.id,
                quantity=item.quantity,
                unit_price=float(product.price),
            )
        )

    # --- 4. Persist the order ----------------------------------------------
    order = Order(
        customer_id=customer_id,
        total_amount=float(total),
        status="Pending",
        items=order_items,
    )
    db.add(order)
    db.commit()
    db.refresh(order)
    return order


def cancel_order(db: Session, order: Order) -> Order:
    """
    Cancel an order and **restore** the stock for every line-item.

    Only orders that are NOT already cancelled can be cancelled.
    """
    if order.status == "Cancelled":
        raise ValueError(
            f"Cannot cancel an order with status '{order.status}'."
        )

    # Lock and restore stock
    for item in order.items:
        product = (
            db.execute(
                select(Product)
                .where(Product.id == item.product_id)
                .with_for_update()
            )
            .scalar_one()
        )
        product.stock_quantity += item.quantity

    order.status = "Cancelled"
    db.commit()
    db.refresh(order)
    return order


def update_order_status(db: Session, order: Order, new_status: str) -> Order:
    """
    Update order status with business-rule validation.

    • If transitioning **to** Cancelled → restore stock.
    • Other transitions simply update the status field.
    """
    valid_statuses = {"Pending", "Completed", "Cancelled"}
    if new_status not in valid_statuses:
        raise ValueError(
            f"Invalid status '{new_status}'. "
            f"Must be one of {valid_statuses}."
        )

    if new_status == "Cancelled" and order.status != "Cancelled":
        return cancel_order(db, order)

    if order.status == "Cancelled" and new_status != "Cancelled":
        raise ValueError(
            "Cannot change status of a cancelled order. "
            "Please create a new order instead."
        )

    order.status = new_status
    db.commit()
    db.refresh(order)
    return order
