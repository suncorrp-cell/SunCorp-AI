"""
SQLAlchemy declarative base for all ORM models.

Import models here when tables are added in later phases so Alembic
can discover metadata via Base.metadata.
"""

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """Shared metadata registry for SunCorp AI ORM models."""

    pass
