"""
Pydantic schemas for Order & OrderItem endpoints.

Validation rules:
  • Each OrderItem must have quantity > 0
  • customer_id is required
  • At least one item is required when creating an order
"""

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field, ConfigDict


# ---------------------------------------------------------------------------
# OrderItem schemas
# ---------------------------------------------------------------------------

class OrderItemCreate(BaseModel):
    """Single line-item inside a new order."""

    product_id: int = Field(..., examples=[1])
    quantity: int = Field(..., gt=0, examples=[5])


class OrderItemResponse(BaseModel):
    """Representation of an order item in API responses."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    order_id: int
    product_id: int
    quantity: int
    unit_price: float


# ---------------------------------------------------------------------------
# Order schemas
# ---------------------------------------------------------------------------

class OrderCreate(BaseModel):
    """Schema used when creating a new order."""

    customer_id: int = Field(..., examples=[1])
    items: List[OrderItemCreate] = Field(
        ..., min_length=1, description="At least one item is required."
    )


class OrderUpdateStatus(BaseModel):
    """Schema used when updating order status."""

    status: str = Field(
        ...,
        examples=["Completed"],
        description="One of: Pending, Completed, Cancelled",
    )


class OrderResponse(BaseModel):
    """Full order representation returned to the client."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    customer_id: int
    order_date: datetime
    total_amount: float
    status: str
    items: List[OrderItemResponse] = []
