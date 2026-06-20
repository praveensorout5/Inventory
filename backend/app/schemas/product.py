"""
Pydantic schemas for Product endpoints.

Validation rules:
  • price must be >= 0
  • stock_quantity must be >= 0
  • sku is required and cannot be blank
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field, ConfigDict


# ---------------------------------------------------------------------------
# Request schemas
# ---------------------------------------------------------------------------

class ProductCreate(BaseModel):
    """Schema used when creating a new product."""

    name: str = Field(..., min_length=1, max_length=255, examples=["Wireless Mouse"])
    sku: str = Field(..., min_length=1, max_length=100, examples=["WM-001"])
    description: Optional[str] = Field(None, examples=["Ergonomic wireless mouse"])
    price: float = Field(..., gt=0, examples=[29.99])
    stock_quantity: int = Field(..., ge=0, examples=[100])


class ProductUpdate(BaseModel):
    """Schema used when updating an existing product (all fields optional)."""

    name: Optional[str] = Field(None, min_length=1, max_length=255)
    sku: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = None
    price: Optional[float] = Field(None, gt=0)
    stock_quantity: Optional[int] = Field(None, ge=0)


# ---------------------------------------------------------------------------
# Response schemas
# ---------------------------------------------------------------------------

class ProductResponse(BaseModel):
    """Schema returned to the client after reads/writes."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    sku: str
    description: Optional[str] = None
    price: float
    stock_quantity: int
    created_at: datetime
    updated_at: datetime
