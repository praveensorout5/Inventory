"""
Pydantic schemas for Customer endpoints.

Validation rules:
  • email must be a valid email format (uses pydantic EmailStr)
  • full_name is required and cannot be blank
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field, EmailStr, ConfigDict


# ---------------------------------------------------------------------------
# Request schemas
# ---------------------------------------------------------------------------

class CustomerCreate(BaseModel):
    """Schema used when creating a new customer."""

    full_name: str = Field(
        ..., min_length=1, max_length=255, examples=["John Doe"]
    )
    email: EmailStr = Field(..., examples=["john@example.com"])
    phone_number: Optional[str] = Field(None, max_length=50, examples=["+1-555-0100"])
    address: Optional[str] = Field(None, examples=["123 Main St, NY 10001"])


class CustomerUpdate(BaseModel):
    """Schema used when updating an existing customer (all fields optional)."""

    full_name: Optional[str] = Field(None, min_length=1, max_length=255)
    email: Optional[EmailStr] = None
    phone_number: Optional[str] = Field(None, max_length=50)
    address: Optional[str] = None


# ---------------------------------------------------------------------------
# Response schemas
# ---------------------------------------------------------------------------

class CustomerResponse(BaseModel):
    """Schema returned to the client after reads/writes."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    full_name: str
    email: str
    phone_number: Optional[str] = None
    address: Optional[str] = None
    created_at: datetime
