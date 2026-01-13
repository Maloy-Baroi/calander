"""
Todo Use Cases (Application Services).
Orchestrates business logic by coordinating entities, repositories, and domain services.
"""
from datetime import date
from typing import List, Optional
from uuid import UUID

from app.domain.entities import Todo
from app.domain.repositories import TodoRepository
from app.domain.value_objects import Priority, TodoStatus
from app.domain.exceptions import EntityNotFoundError, UnauthorizedOperationError


class CreateTodoUseCase:
    """Use case for creating a new todo."""
    
    def __init__(self, todo_repository: TodoRepository):
        self.todo_repository = todo_repository
    
    async def execute(
        self,
        user_id: UUID,
        title: str,
        description: Optional[str] = None,
        due_date: Optional[date] = None,
        priority: Priority = Priority.MEDIUM
    ) -> Todo:
        """Create a new todo for a user."""
        todo = Todo(
            title=title,
            description=description,
            due_date=due_date,
            priority=priority,
            user_id=user_id
        )
        
        return await self.todo_repository.save(todo)


class UpdateTodoUseCase:
    """Use case for updating a todo."""
    
    def __init__(self, todo_repository: TodoRepository):
        self.todo_repository = todo_repository
    
    async def execute(
        self,
        todo_id: UUID,
        user_id: UUID,
        title: Optional[str] = None,
        description: Optional[str] = None,
        due_date: Optional[date] = None,
        priority: Optional[Priority] = None
    ) -> Todo:
        """Update an existing todo."""
        todo = await self.todo_repository.get_by_id(todo_id)
        
        if not todo:
            raise EntityNotFoundError(f"Todo with ID {todo_id} not found")
        
        if not todo.belongs_to_user(user_id):
            raise UnauthorizedOperationError("User does not own this todo")
        
        todo.update_details(
            title=title,
            description=description,
            due_date=due_date,
            priority=priority
        )
        
        return await self.todo_repository.save(todo)


class CompleteTodoUseCase:
    """Use case for completing a todo."""
    
    def __init__(self, todo_repository: TodoRepository):
        self.todo_repository = todo_repository
    
    async def execute(self, todo_id: UUID, user_id: UUID) -> Todo:
        """Mark a todo as completed."""
        todo = await self.todo_repository.get_by_id(todo_id)
        
        if not todo:
            raise EntityNotFoundError(f"Todo with ID {todo_id} not found")
        
        if not todo.belongs_to_user(user_id):
            raise UnauthorizedOperationError("User does not own this todo")
        
        todo.complete()
        
        return await self.todo_repository.save(todo)


class DeleteTodoUseCase:
    """Use case for deleting a todo."""
    
    def __init__(self, todo_repository: TodoRepository):
        self.todo_repository = todo_repository
    
    async def execute(self, todo_id: UUID, user_id: UUID) -> bool:
        """Delete a todo."""
        todo = await self.todo_repository.get_by_id(todo_id)
        
        if not todo:
            raise EntityNotFoundError(f"Todo with ID {todo_id} not found")
        
        if not todo.belongs_to_user(user_id):
            raise UnauthorizedOperationError("User does not own this todo")
        
        return await self.todo_repository.delete(todo_id)


class GetUserTodosUseCase:
    """Use case for retrieving todos for a user."""
    
    def __init__(self, todo_repository: TodoRepository):
        self.todo_repository = todo_repository
    
    async def execute(
        self,
        user_id: UUID,
        status: Optional[TodoStatus] = None
    ) -> List[Todo]:
        """Get all todos for a user, optionally filtered by status."""
        return await self.todo_repository.find_by_user_id(user_id, status)


class GetTodosByDateRangeUseCase:
    """Use case for retrieving todos within a date range."""
    
    def __init__(self, todo_repository: TodoRepository):
        self.todo_repository = todo_repository
    
    async def execute(
        self,
        user_id: UUID,
        start_date: date,
        end_date: date
    ) -> List[Todo]:
        """Get todos due within a date range for a user."""
        return await self.todo_repository.find_by_due_date_range(
            user_id,
            start_date,
            end_date
        )
