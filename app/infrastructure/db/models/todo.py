"""
Todo database model (SQLAlchemy ORM).
This is the infrastructure layer's representation of a Todo.
"""
from datetime import datetime
from typing import Optional

from sqlalchemy import String, Text, Date, DateTime, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.db.base import Base, TimestampMixin, UUIDMixin
from app.domain.value_objects import Priority, TodoStatus


class TodoModel(Base, UUIDMixin, TimestampMixin):
    """SQLAlchemy model for Todo entity."""
    
    __tablename__ = "todos"
    
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    due_date: Mapped[Optional[datetime]] = mapped_column(Date, nullable=True)
    priority: Mapped[str] = mapped_column(
        SQLEnum(Priority, native_enum=False, length=20),
        default=Priority.MEDIUM,
        nullable=False
    )
    status: Mapped[str] = mapped_column(
        SQLEnum(TodoStatus, native_enum=False, length=20),
        default=TodoStatus.PENDING,
        nullable=False
    )
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    
    # Foreign key to user
    user_id: Mapped[str] = mapped_column(
        PG_UUID(as_uuid=False),
        nullable=False,
        index=True
    )
    
    def __repr__(self) -> str:
        return f"<TodoModel(id={self.id}, title={self.title}, status={self.status})>"
