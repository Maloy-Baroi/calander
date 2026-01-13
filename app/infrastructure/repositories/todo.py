"""
Todo Repository Implementation.
Implements the TodoRepository interface defined in the domain layer.
"""
from datetime import date
from typing import List, Optional
from uuid import UUID

from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.entities import Todo
from app.domain.repositories import TodoRepository
from app.domain.value_objects import Priority, TodoStatus
from app.infrastructure.db.models import TodoModel


class SQLAlchemyTodoRepository(TodoRepository):
    """SQLAlchemy implementation of TodoRepository."""
    
    def __init__(self, session: AsyncSession):
        self.session = session
    
    def _to_entity(self, model: TodoModel) -> Todo:
        """Convert database model to domain entity."""
        return Todo(
            id=UUID(model.id),
            title=model.title,
            description=model.description,
            due_date=model.due_date,
            priority=Priority(model.priority),
            status=TodoStatus(model.status),
            user_id=UUID(model.user_id),
            created_at=model.created_at,
            updated_at=model.updated_at,
            completed_at=model.completed_at
        )
    
    def _to_model(self, entity: Todo) -> TodoModel:
        """Convert domain entity to database model."""
        return TodoModel(
            id=str(entity.id),
            title=entity.title,
            description=entity.description,
            due_date=entity.due_date,
            priority=entity.priority.value,
            status=entity.status.value,
            user_id=str(entity.user_id),
            created_at=entity.created_at,
            updated_at=entity.updated_at,
            completed_at=entity.completed_at
        )
    
    async def save(self, entity: Todo) -> Todo:
        """Save a todo entity."""
        # Check if entity exists
        existing = await self.session.get(TodoModel, str(entity.id))
        
        if existing:
            # Update existing
            existing.title = entity.title
            existing.description = entity.description
            existing.due_date = entity.due_date
            existing.priority = entity.priority.value
            existing.status = entity.status.value
            existing.updated_at = entity.updated_at
            existing.completed_at = entity.completed_at
            model = existing
        else:
            # Create new
            model = self._to_model(entity)
            self.session.add(model)
        
        await self.session.commit()
        await self.session.refresh(model)
        
        return self._to_entity(model)
    
    async def get_by_id(self, entity_id: UUID) -> Optional[Todo]:
        """Get a todo by ID."""
        model = await self.session.get(TodoModel, str(entity_id))
        return self._to_entity(model) if model else None
    
    async def delete(self, entity_id: UUID) -> bool:
        """Delete a todo by ID."""
        model = await self.session.get(TodoModel, str(entity_id))
        if model:
            await self.session.delete(model)
            await self.session.commit()
            return True
        return False
    
    async def list_all(self) -> List[Todo]:
        """List all todos."""
        result = await self.session.execute(select(TodoModel))
        models = result.scalars().all()
        return [self._to_entity(model) for model in models]
    
    async def find_by_user_id(
        self,
        user_id: UUID,
        status: Optional[TodoStatus] = None
    ) -> List[Todo]:
        """Find todos for a user, optionally filtered by status."""
        query = select(TodoModel).where(TodoModel.user_id == str(user_id))
        
        if status:
            query = query.where(TodoModel.status == status.value)
        
        result = await self.session.execute(query)
        models = result.scalars().all()
        return [self._to_entity(model) for model in models]
    
    async def find_by_due_date_range(
        self,
        user_id: UUID,
        start_date: date,
        end_date: date
    ) -> List[Todo]:
        """Find todos due within a date range."""
        query = select(TodoModel).where(
            and_(
                TodoModel.user_id == str(user_id),
                TodoModel.due_date >= start_date,
                TodoModel.due_date <= end_date
            )
        )
        
        result = await self.session.execute(query)
        models = result.scalars().all()
        return [self._to_entity(model) for model in models]
