"""
Dashboard stats endpoint.

Provides aggregate counts consumed by the frontend Dashboard page:
  • total_products
  • total_customers
  • total_orders
  • low_stock_products  (stock_quantity < 10)
  • low_stock_items     (list of products with low stock)
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database import get_db
from app.models.product import Product
from app.models.customer import Customer
from app.models.order import Order

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])

LOW_STOCK_THRESHOLD = 10


@router.get("/stats")
def get_dashboard_stats(db: Session = Depends(get_db)):
    """Return aggregate counts for the dashboard cards."""
    total_products = db.query(func.count(Product.id)).scalar() or 0
    total_customers = db.query(func.count(Customer.id)).scalar() or 0
    total_orders = db.query(func.count(Order.id)).scalar() or 0

    low_stock_query = db.query(Product).filter(
        Product.stock_quantity < LOW_STOCK_THRESHOLD
    )
    low_stock_count = low_stock_query.count()
    low_stock_items = [
        {
            "id": p.id,
            "name": p.name,
            "sku": p.sku,
            "stock_quantity": p.stock_quantity,
        }
        for p in low_stock_query.all()
    ]

    return {
        "total_products": total_products,
        "total_customers": total_customers,
        "total_orders": total_orders,
        "low_stock_products": low_stock_count,
        "low_stock_items": low_stock_items,
    }
