"""
FastAPI application entry point.

Registers:
  • CORS middleware (allows the React frontend to call the API)
  • All route modules (products, customers, orders, dashboard)
  • Auto-creates database tables on startup (for development convenience)
  • Swagger / OpenAPI docs available at /docs
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import engine, Base
from app.config import settings

# Import all models so Base.metadata knows about every table
import app.models  # noqa: F401

from app.routers import products, customers, orders
from app.routers.dashboard import router as dashboard_router


# ---------------------------------------------------------------------------
# Lifespan – create tables on startup (dev convenience; use Alembic in prod)
# ---------------------------------------------------------------------------
@asynccontextmanager
async def lifespan(application: FastAPI):
    """Create all tables when the app starts."""
    Base.metadata.create_all(bind=engine)
    yield


# ---------------------------------------------------------------------------
# App instance
# ---------------------------------------------------------------------------
app = FastAPI(
    title="Inventory & Order Management System",
    description=(
        "A production-ready API for managing products, customers, "
        "orders, and inventory tracking."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

# ---------------------------------------------------------------------------
# CORS – allow the Vite dev server and common deploy origins
# ---------------------------------------------------------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------------------------------------
# Register routers
# ---------------------------------------------------------------------------
app.include_router(products.router, prefix="/api")
app.include_router(customers.router, prefix="/api")
app.include_router(orders.router, prefix="/api")
app.include_router(dashboard_router, prefix="/api")


# ---------------------------------------------------------------------------
# Health check
# ---------------------------------------------------------------------------
@app.get("/", tags=["Health"])
def health_check():
    """Simple health-check endpoint."""
    return {"status": "ok", "message": "Inventory Management API is running."}
