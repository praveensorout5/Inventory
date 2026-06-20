"""
Backend tests for the Inventory & Order Management API.

Uses an in-memory SQLite database so that no PostgreSQL instance is needed
to run the test suite.

Run with:
    pytest backend/app/tests/ -v
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app

# ---------------------------------------------------------------------------
# In-memory SQLite for isolated, fast tests
# ---------------------------------------------------------------------------
SQLALCHEMY_TEST_URL = "sqlite://"

engine = create_engine(
    SQLALCHEMY_TEST_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


@pytest.fixture(autouse=True)
def setup_database():
    """Create tables before each test and drop them after."""
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


# ===========================================================================
# Product Tests
# ===========================================================================

class TestProducts:
    """Tests for /api/products endpoints."""

    def _create_product(self, **overrides):
        data = {
            "name": "Test Product",
            "sku": "TP-001",
            "description": "A test product",
            "price": 19.99,
            "stock_quantity": 50,
        }
        data.update(overrides)
        return client.post("/api/products/", json=data)

    def test_create_product(self):
        resp = self._create_product()
        assert resp.status_code == 201
        body = resp.json()
        assert body["name"] == "Test Product"
        assert body["sku"] == "TP-001"

    def test_create_product_duplicate_sku(self):
        self._create_product()
        resp = self._create_product()
        assert resp.status_code == 400
        assert "already exists" in resp.json()["detail"]

    def test_create_product_negative_price(self):
        resp = self._create_product(price=-5)
        assert resp.status_code == 422  # Pydantic validation

    def test_create_product_zero_price(self):
        resp = self._create_product(price=0)
        assert resp.status_code == 422  # Pydantic validation (gt=0)

    def test_create_product_negative_stock(self):
        resp = self._create_product(stock_quantity=-1)
        assert resp.status_code == 422

    def test_list_products(self):
        self._create_product(sku="A-001")
        self._create_product(sku="A-002", name="Another")
        resp = client.get("/api/products/")
        assert resp.status_code == 200
        assert len(resp.json()) == 2

    def test_search_products(self):
        self._create_product(sku="MOUSE-01", name="Wireless Mouse")
        self._create_product(sku="KEY-01", name="Keyboard")
        resp = client.get("/api/products/?search=mouse")
        assert resp.status_code == 200
        assert len(resp.json()) == 1

    def test_get_product(self):
        create_resp = self._create_product()
        pid = create_resp.json()["id"]
        resp = client.get(f"/api/products/{pid}")
        assert resp.status_code == 200
        assert resp.json()["id"] == pid

    def test_get_product_not_found(self):
        resp = client.get("/api/products/9999")
        assert resp.status_code == 404

    def test_update_product(self):
        create_resp = self._create_product()
        pid = create_resp.json()["id"]
        resp = client.put(f"/api/products/{pid}", json={"price": 24.99})
        assert resp.status_code == 200
        assert resp.json()["price"] == 24.99

    def test_delete_product(self):
        create_resp = self._create_product()
        pid = create_resp.json()["id"]
        resp = client.delete(f"/api/products/{pid}")
        assert resp.status_code == 204
        assert client.get(f"/api/products/{pid}").status_code == 404


# ===========================================================================
# Customer Tests
# ===========================================================================

class TestCustomers:
    """Tests for /api/customers endpoints."""

    def _create_customer(self, **overrides):
        data = {
            "full_name": "Jane Doe",
            "email": "jane@example.com",
            "phone_number": "+1-555-0199",
            "address": "100 Test Lane",
        }
        data.update(overrides)
        return client.post("/api/customers/", json=data)

    def test_create_customer(self):
        resp = self._create_customer()
        assert resp.status_code == 201
        assert resp.json()["email"] == "jane@example.com"
        assert resp.json()["phone_number"] == "+1-555-0199"

    def test_create_customer_duplicate_email(self):
        self._create_customer()
        resp = self._create_customer()
        assert resp.status_code == 400

    def test_create_customer_invalid_email(self):
        resp = self._create_customer(email="not-an-email")
        assert resp.status_code == 422

    def test_list_customers(self):
        self._create_customer(email="a@a.com")
        self._create_customer(email="b@b.com", full_name="Bob")
        resp = client.get("/api/customers/")
        assert resp.status_code == 200
        assert len(resp.json()) == 2

    def test_delete_customer(self):
        create_resp = self._create_customer()
        cid = create_resp.json()["id"]
        resp = client.delete(f"/api/customers/{cid}")
        assert resp.status_code == 204


# ===========================================================================
# Order & Inventory Tests
# ===========================================================================

class TestOrders:
    """Tests for /api/orders endpoints and inventory logic."""

    def _seed_product_and_customer(self):
        """Helper – create a product and customer, return their IDs."""
        p = client.post("/api/products/", json={
            "name": "Widget",
            "sku": "WG-001",
            "price": 10.00,
            "stock_quantity": 20,
        })
        c = client.post("/api/customers/", json={
            "full_name": "Test Buyer",
            "email": "buyer@test.com",
        })
        return p.json()["id"], c.json()["id"]

    def test_create_order_success(self):
        pid, cid = self._seed_product_and_customer()
        resp = client.post("/api/orders/", json={
            "customer_id": cid,
            "items": [{"product_id": pid, "quantity": 5}],
        })
        assert resp.status_code == 201
        body = resp.json()
        assert body["status"] == "Pending"
        assert body["total_amount"] == 50.0

        # Stock should be reduced from 20 to 15
        product = client.get(f"/api/products/{pid}").json()
        assert product["stock_quantity"] == 15

    def test_create_order_insufficient_stock(self):
        pid, cid = self._seed_product_and_customer()
        resp = client.post("/api/orders/", json={
            "customer_id": cid,
            "items": [{"product_id": pid, "quantity": 999}],
        })
        assert resp.status_code == 400
        detail = resp.json()["detail"]
        assert detail["success"] is False
        assert "Insufficient inventory" in detail["message"]

    def test_create_order_zero_quantity(self):
        pid, cid = self._seed_product_and_customer()
        resp = client.post("/api/orders/", json={
            "customer_id": cid,
            "items": [{"product_id": pid, "quantity": 0}],
        })
        assert resp.status_code == 422  # Pydantic: quantity must be > 0

    def test_update_order_status(self):
        pid, cid = self._seed_product_and_customer()
        order = client.post("/api/orders/", json={
            "customer_id": cid,
            "items": [{"product_id": pid, "quantity": 2}],
        }).json()

        resp = client.put(
            f"/api/orders/{order['id']}", json={"status": "Completed"}
        )
        assert resp.status_code == 200
        assert resp.json()["status"] == "Completed"

    def test_cancel_order_restores_stock(self):
        pid, cid = self._seed_product_and_customer()
        order = client.post("/api/orders/", json={
            "customer_id": cid,
            "items": [{"product_id": pid, "quantity": 5}],
        }).json()

        # Stock is now 15
        assert client.get(f"/api/products/{pid}").json()["stock_quantity"] == 15

        # Cancel should restore stock to 20
        client.put(f"/api/orders/{order['id']}", json={"status": "Cancelled"})
        assert client.get(f"/api/products/{pid}").json()["stock_quantity"] == 20

    def test_list_orders(self):
        pid, cid = self._seed_product_and_customer()
        client.post("/api/orders/", json={
            "customer_id": cid,
            "items": [{"product_id": pid, "quantity": 1}],
        })
        resp = client.get("/api/orders/")
        assert resp.status_code == 200
        assert len(resp.json()) >= 1

    def test_delete_order(self):
        pid, cid = self._seed_product_and_customer()
        order = client.post("/api/orders/", json={
            "customer_id": cid,
            "items": [{"product_id": pid, "quantity": 1}],
        }).json()
        resp = client.delete(f"/api/orders/{order['id']}")
        assert resp.status_code == 204


# ===========================================================================
# Dashboard Tests
# ===========================================================================

class TestDashboard:
    """Tests for /api/dashboard/stats."""

    def test_empty_stats(self):
        resp = client.get("/api/dashboard/stats")
        assert resp.status_code == 200
        body = resp.json()
        assert body["total_products"] == 0
        assert body["total_customers"] == 0
        assert body["total_orders"] == 0
        assert body["low_stock_products"] == 0

    def test_stats_with_data(self):
        # Create a low-stock product
        client.post("/api/products/", json={
            "name": "Low Stock Item",
            "sku": "LS-001",
            "price": 5.0,
            "stock_quantity": 3,
        })
        client.post("/api/customers/", json={
            "full_name": "Stats User",
            "email": "stats@test.com",
        })

        resp = client.get("/api/dashboard/stats")
        body = resp.json()
        assert body["total_products"] == 1
        assert body["total_customers"] == 1
        assert body["low_stock_products"] == 1
        assert len(body["low_stock_items"]) == 1
