"""
Order & OrderItem models.

An Order belongs to a Customer and contains one or more OrderItems.
Each OrderItem references a Product and records the quantity / unit price
at the time of purchase.

Order statuses: Pending → Confirmed → Delivered  (or Cancelled at any point).
"""

from datetime import datetime, timezone

from sqlalchemy import (
    Column,
    Integer,
    String,
    Numeric,
    DateTime,
    ForeignKey,
    CheckConstraint,
)
from sqlalchemy.orm import relationship

from app.database import Base


class Order(Base):
    __tablename__ = "orders"

    __table_args__ = (
        CheckConstraint(
            "status IN ('Pending', 'Completed', 'Cancelled')",
            name="ck_order_status_valid"
        ),
    )

    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(
        Integer,
        ForeignKey("customers.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    order_date = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
    )
    total_amount = Column(Numeric(10, 2), default=0.00)
    status = Column(String(20), default="Pending", nullable=False)

    # Relationships
    customer = relationship("Customer", back_populates="orders")
    items = relationship(
        "OrderItem",
        back_populates="order",
        cascade="all, delete-orphan",
    )

    def __repr__(self) -> str:
        return f"<Order id={self.id} status={self.status!r}>"
