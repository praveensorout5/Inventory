"""
Seed script – populates the database with sample data for development.

Usage:
    python -m app.seed

Requires the database to be running and tables to be created.
"""

from app.database import SessionLocal, engine, Base
from app.models.product import Product
from app.models.customer import Customer
from app.models.order import Order
from app.models.order_item import OrderItem

# Ensure tables exist
Base.metadata.create_all(bind=engine)


def seed():
    """Insert sample products, customers, and one demo order."""
    db = SessionLocal()

    try:
        # --- Products ----------------------------------------------------------
        products = [
            Product(
                name="Wireless Mouse",
                sku="WM-001",
                description="Ergonomic wireless mouse with USB receiver",
                price=29.99,
                stock_quantity=150,
            ),
            Product(
                name="Mechanical Keyboard",
                sku="MK-002",
                description="RGB mechanical keyboard with Cherry MX switches",
                price=89.99,
                stock_quantity=75,
            ),
            Product(
                name="USB-C Hub",
                sku="UH-003",
                description="7-in-1 USB-C hub with HDMI and Ethernet",
                price=49.99,
                stock_quantity=200,
            ),
            Product(
                name="Monitor Stand",
                sku="MS-004",
                description="Adjustable aluminium monitor stand",
                price=39.99,
                stock_quantity=8,  # low stock!
            ),
            Product(
                name="Webcam HD",
                sku="WC-005",
                description="1080p HD webcam with built-in microphone",
                price=59.99,
                stock_quantity=5,  # low stock!
            ),
            Product(
                name="Laptop Sleeve",
                sku="LS-006",
                description="15-inch neoprene laptop sleeve",
                price=19.99,
                stock_quantity=300,
            ),
            Product(
                name="Desk Lamp",
                sku="DL-007",
                description="LED desk lamp with adjustable brightness",
                price=34.99,
                stock_quantity=3,  # low stock!
            ),
            Product(
                name="Noise Cancelling Headphones",
                sku="NC-008",
                description="Over-ear headphones with ANC",
                price=149.99,
                stock_quantity=60,
            ),
        ]

        # --- Customers ---------------------------------------------------------
        customers = [
            Customer(
                full_name="Alice Johnson",
                email="alice@example.com",
                phone_number="+1-555-0101",
                address="123 Maple Street, Springfield, IL 62704",
            ),
            Customer(
                full_name="Bob Williams",
                email="bob@example.com",
                phone_number="+1-555-0102",
                address="456 Oak Avenue, Portland, OR 97201",
            ),
            Customer(
                full_name="Carol Martinez",
                email="carol@example.com",
                phone_number="+1-555-0103",
                address="789 Pine Road, Austin, TX 78701",
            ),
            Customer(
                full_name="David Chen",
                email="david@example.com",
                phone_number="+1-555-0104",
                address="321 Elm Boulevard, Seattle, WA 98101",
            ),
        ]

        db.add_all(products)
        db.add_all(customers)
        db.commit()

        # Refresh to get IDs
        for p in products:
            db.refresh(p)
        for c in customers:
            db.refresh(c)

        # --- Sample Order (Alice buys mouse + keyboard) -------------------------
        order = Order(
            customer_id=customers[0].id,
            total_amount=float(products[0].price * 2 + products[1].price),
            status="Completed",
            items=[
                OrderItem(
                    product_id=products[0].id,
                    quantity=2,
                    unit_price=float(products[0].price),
                ),
                OrderItem(
                    product_id=products[1].id,
                    quantity=1,
                    unit_price=float(products[1].price),
                ),
            ],
        )
        # Deduct stock for the seed order
        products[0].stock_quantity -= 2
        products[1].stock_quantity -= 1

        db.add(order)
        db.commit()

        print("✅  Seed data inserted successfully!")
        print(f"   {len(products)} products")
        print(f"   {len(customers)} customers")
        print("   1 sample order")

    finally:
        db.close()


if __name__ == "__main__":
    seed()
