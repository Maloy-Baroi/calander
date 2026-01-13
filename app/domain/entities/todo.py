"""
Todo Entity - Aggregate Root
Represents a task/todo item in the domain model.
"""
from dataclasses import dataclass, field
from datetime import date, datetime
from typing import Optional
from uuid import UUID, uuid4

from app.domain.value_objects import Priority, TodoStatus
from app.domain.exceptions import InvalidStatusTransitionError


@dataclass
class Todo:
    """
    Todo Entity (Aggregate Root).
    
    A todo represents a task that needs to be completed.
    It has identity (id) and lifecycle state (status).
    """
    title: str
    user_id: UUID
    id: UUID = field(default_factory=uuid4)
    description: Optional[str] = None
    due_date: Optional[date] = None
    priority: Priority = Priority.MEDIUM
    status: TodoStatus = TodoStatus.PENDING
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
    completed_at: Optional[datetime] = None
    
    def __post_init__(self):
        """Validate the todo after initialization."""
        if not self.title or not self.title.strip():
            raise ValueError("Todo title cannot be empty")
        
        if self.due_date and self.due_date < date.today():
            # Allow past due dates (for existing todos), but validate in use cases
            pass
    
    def complete(self) -> None:
        """
        Mark the todo as completed.
        Business rule: Can only complete pending or in-progress todos.
        """
        if self.status in (TodoStatus.COMPLETED, TodoStatus.CANCELLED):
            raise InvalidStatusTransitionError(
                f"Cannot complete todo with status: {self.status}"
            )
        
        self.status = TodoStatus.COMPLETED
        self.completed_at = datetime.utcnow()
        self.updated_at = datetime.utcnow()
    
    def cancel(self) -> None:
        """
        Cancel the todo.
        Business rule: Cannot cancel already completed todos.
        """
        if self.status == TodoStatus.COMPLETED:
            raise InvalidStatusTransitionError(
                "Cannot cancel a completed todo"
            )
        
        self.status = TodoStatus.CANCELLED
        self.updated_at = datetime.utcnow()
    
    def start_progress(self) -> None:
        """Move todo to in-progress status."""
        if self.status != TodoStatus.PENDING:
            raise InvalidStatusTransitionError(
                f"Cannot start progress from status: {self.status}"
            )
        
        self.status = TodoStatus.IN_PROGRESS
        self.updated_at = datetime.utcnow()
    
    def update_details(
        self,
        title: Optional[str] = None,
        description: Optional[str] = None,
        due_date: Optional[date] = None,
        priority: Optional[Priority] = None
    ) -> None:
        """Update todo details while maintaining business rules."""
        if title is not None:
            if not title.strip():
                raise ValueError("Todo title cannot be empty")
            self.title = title
        
        if description is not None:
            self.description = description
        
        if due_date is not None:
            self.due_date = due_date
        
        if priority is not None:
            self.priority = priority
        
        self.updated_at = datetime.utcnow()
    
    def is_overdue(self) -> bool:
        """Check if the todo is overdue."""
        if not self.due_date or self.status in (TodoStatus.COMPLETED, TodoStatus.CANCELLED):
            return False
        return self.due_date < date.today()
    
    def belongs_to_user(self, user_id: UUID) -> bool:
        """Check if this todo belongs to the specified user."""
        return self.user_id == user_id
