"""
Leave database model (SQLAlchemy ORM).
This is the infrastructure layer's representation of a Leave.
"""
from datetime import datetime
from typing import Optional

from sqlalchemy import String, Text, Date, DateTime, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.db.base import Base, TimestampMixin, UUIDMixin
from app.domain.value_objects import LeaveType, LeaveStatus


class LeaveModel(Base, UUIDMixin, TimestampMixin):
    """SQLAlchemy model for Leave entity."""
    
    __tablename__ = "leaves"
    
    # Date range
    start_date: Mapped[datetime] = mapped_column(Date, nullable=False, index=True)
    end_date: Mapped[datetime] = mapped_column(Date, nullable=False, index=True)
    
    leave_type: Mapped[str] = mapped_column(
        SQLEnum(LeaveType, native_enum=False, length=20),
        nullable=False
    )
    status: Mapped[str] = mapped_column(
        SQLEnum(LeaveStatus, native_enum=False, length=20),
        default=LeaveStatus.PENDING,
        nullable=False
    )
    reason: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    rejection_reason: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    # Foreign keys
    user_id: Mapped[str] = mapped_column(
        PG_UUID(as_uuid=False),
        nullable=False,
        index=True
    )
    approved_by: Mapped[Optional[str]] = mapped_column(
        PG_UUID(as_uuid=False),
        nullable=True
    )
    approved_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    
    def __repr__(self) -> str:
        return (
            f"<LeaveModel(id={self.id}, user_id={self.user_id}, "
            f"dates={self.start_date} to {self.end_date}, status={self.status})>"
        )
