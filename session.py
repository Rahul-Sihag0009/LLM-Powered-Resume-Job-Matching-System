from typing import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session

from app.utils.config import get_settings


_engine = None
_SessionLocal: sessionmaker | None = None


def get_engine():
    """Create or return a cached SQLAlchemy engine."""
    global _engine, _SessionLocal
    if _engine is None:
        settings = get_settings()
        _engine = create_engine(settings.database_url, pool_pre_ping=True)
        _SessionLocal = sessionmaker(
            autocommit=False, autoflush=False, bind=_engine, class_=Session
        )
    return _engine


def get_db() -> Generator[Session, None, None]:
    """
    FastAPI dependency that yields a database session and ensures it is closed.
    """
    if _SessionLocal is None:
        get_engine()
    assert _SessionLocal is not None  # for type checkers
    db = _SessionLocal()
    try:
        yield db
    finally:
        db.close()


