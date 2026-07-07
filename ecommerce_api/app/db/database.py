from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from contextlib import contextmanager

from app.core.config import settings

engine = create_engine(settings.DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    """FastAPI dependency - yields a DB session and always closes it."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@contextmanager
def db_transaction(db):
    """Helper context manager for explicit multi-step transactions.

    Usage:
        with db_transaction(db):
            db.add(obj1)
            db.add(obj2)
            ... more operations ...
    Commits once at the end; rolls back everything on any exception.
    """
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
