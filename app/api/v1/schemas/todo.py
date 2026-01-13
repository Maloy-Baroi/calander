"""
Pydantic schemas for Todo API.
These define the request/response models for the presentation layer.
"""
from datetime import date, datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field, ConfigDict

from app.domain.value_objects import Priority, TodoStatus


class TodoBase(BaseModel):
    """Base schema for Todo."""
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=2000)
    due_date: Optional[date] = None
    priority: Priority = Priority.MEDIUM


class TodoCreate(TodoBase):
    """Schema for creating a new todo."""
    pass


class TodoUpdate(BaseModel):
    """Schema for updating a todo."""
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=2000)
    due_date: Optional[date] = None
    priority: Optional[Priority] = None


class TodoResponse(TodoBase):
    """Schema for todo response."""
    model_config = ConfigDict(from_attributes=True)
    
    id: UUID
    status: TodoStatus
    user_id: UUID
    created_at: datetime
    updated_at: datetime
    completed_at: Optional[datetime] = None
    
    @classmethod
    def from_entity(cls, todo):
        """Create response from domain entity."""
        return cls(
            id=todo.id,
            title=todo.title,
            description=todo.description,
            due_date=todo.due_date,
            priority=todo.priority,
            status=todo.status,
            user_id=todo.user_id,
            created_at=todo.created_at,
            updated_at=todo.updated_at,
            completed_at=todo.completed_at
        )
