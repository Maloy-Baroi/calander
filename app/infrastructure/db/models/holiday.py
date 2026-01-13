"""
Holiday database model (SQLAlchemy ORM).
This is the infrastructure layer's representation of a Holiday.
"""
from datetime import datetime
from typing import Optional

from sqlalchemy import String, Text, Date, Boolean, DateTime
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.db.base import Base, UUIDMixin


class HolidayModel(Base, UUIDMixin):
    """SQLAlchemy model for Holiday entity."""
    
    __tablename__ = "holidays"
    
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    holiday_date: Mapped[datetime] = mapped_column(Date, nullable=False, index=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    is_recurring: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        nullable=False
    )
    created_by: Mapped[Optional[str]] = mapped_column(
        PG_UUID(as_uuid=False),
        nullable=True
    )
    
    def __repr__(self) -> str:
        return f"<HolidayModel(id={self.id}, name={self.name}, date={self.holiday_date})>"
