"""
User Repository Implementation.
Implements the UserRepository interface defined in the domain layer.
"""
from typing import List, Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.entities import User
from app.domain.repositories import UserRepository
from app.infrastructure.db.models import UserModel


class SQLAlchemyUserRepository(UserRepository):
    """SQLAlchemy implementation of UserRepository."""
    
    def __init__(self, session: AsyncSession):
        self.session = session
    
    def _to_entity(self, model: UserModel) -> User:
        """Convert database model to domain entity."""
        return User(
            id=UUID(model.id),
            email=model.email,
            hashed_password=model.hashed_password,
            full_name=model.full_name,
            is_active=model.is_active,
            is_admin=model.is_admin,
            created_at=model.created_at,
            updated_at=model.updated_at
        )
    
    def _to_model(self, entity: User) -> UserModel:
        """Convert domain entity to database model."""
        return UserModel(
            id=str(entity.id),
            email=entity.email,
            hashed_password=entity.hashed_password,
            full_name=entity.full_name,
            is_active=entity.is_active,
            is_admin=entity.is_admin,
            created_at=entity.created_at,
            updated_at=entity.updated_at
        )
    
    async def save(self, entity: User) -> User:
        """Save a user entity."""
        existing = await self.session.get(UserModel, str(entity.id))
        
        if existing:
            # Update existing
            existing.email = entity.email
            existing.hashed_password = entity.hashed_password
            existing.full_name = entity.full_name
            existing.is_active = entity.is_active
            existing.is_admin = entity.is_admin
            existing.updated_at = entity.updated_at
            model = existing
        else:
            # Create new
            model = self._to_model(entity)
            self.session.add(model)
        
        await self.session.commit()
        await self.session.refresh(model)
        
        return self._to_entity(model)
    
    async def get_by_id(self, entity_id: UUID) -> Optional[User]:
        """Get a user by ID."""
        model = await self.session.get(UserModel, str(entity_id))
        return self._to_entity(model) if model else None
    
    async def delete(self, entity_id: UUID) -> bool:
        """Delete a user by ID."""
        model = await self.session.get(UserModel, str(entity_id))
        if model:
            await self.session.delete(model)
            await self.session.commit()
            return True
        return False
    
    async def list_all(self) -> List[User]:
        """List all users."""
        result = await self.session.execute(select(UserModel))
        models = result.scalars().all()
        return [self._to_entity(model) for model in models]
    
    async def find_by_email(self, email: str) -> Optional[User]:
        """Find a user by their email address."""
        query = select(UserModel).where(UserModel.email == email)
        result = await self.session.execute(query)
        model = result.scalar_one_or_none()
        return self._to_entity(model) if model else None
    
    async def email_exists(self, email: str) -> bool:
        """Check if an email is already registered."""
        user = await self.find_by_email(email)
        return user is not None
