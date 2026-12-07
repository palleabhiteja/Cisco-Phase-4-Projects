"""SQLAlchemy database configuration for NetPulse."""

from __future__ import annotations
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from typing import Generator

# Use SQLite with check_same_thread=False for FastAPI sync routes
DATABASE_URL = "sqlite:///./netpulse.db"
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


class Base(DeclarativeBase):
    """Base class for all ORM models."""
    pass


def get_session() -> Generator:
    """
    Dependency to provide a SQLAlchemy session per request.
    
    Commits on successful completion, rolls back on any exception,
    and always closes the session in finally.
    """
    session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
