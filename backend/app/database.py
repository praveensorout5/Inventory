"""
Database engine, session factory, and declarative Base.

All SQLAlchemy models inherit from `Base`.
Routes obtain a database session via the `get_db` dependency.
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

from app.config import settings

# ---------------------------------------------------------------------------
# Engine – connects to the PostgreSQL instance specified in DATABASE_URL
# ---------------------------------------------------------------------------
engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,  # verify connections are alive before handing them out
    echo=settings.DEBUG,  # log generated SQL when DEBUG=True
)

# ---------------------------------------------------------------------------
# Session factory – each request gets its own session via get_db()
# ---------------------------------------------------------------------------
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# ---------------------------------------------------------------------------
# Declarative base – all models inherit from this
# ---------------------------------------------------------------------------
Base = declarative_base()


def get_db():
    """FastAPI dependency that yields a DB session and ensures it is closed."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
