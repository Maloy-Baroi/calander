"""
Holiday Repository Implementation.
Implements the HolidayRepository interface defined in the domain layer.
"""
from datetime import date
from typing import List, Optional
from uuid import UUID

from sqlalchemy import select, and_, extract
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.entities import Holiday
from app.domain.repositories import HolidayRepository
from app.infrastructure.db.models import HolidayModel


class SQLAlchemyHolidayRepository(HolidayRepository):
    """SQLAlchemy implementation of HolidayRepository."""
    
    def __init__(self, session: AsyncSession):
        self.session = session
    
    def _to_entity(self, model: HolidayModel) -> Holiday:
        """Convert database model to domain entity."""
        return Holiday(
            id=UUID(model.id),
            name=model.name,
            holiday_date=model.holiday_date,
            description=model.description,
            is_recurring=model.is_recurring,
            created_at=model.created_at,
            created_by=UUID(model.created_by) if model.created_by else None
        )
    
    def _to_model(self, entity: Holiday) -> HolidayModel:
        """Convert domain entity to database model."""
        return HolidayModel(
            id=str(entity.id),
            name=entity.name,
            holiday_date=entity.holiday_date,
            description=entity.description,
            is_recurring=entity.is_recurring,
            created_at=entity.created_at,
            created_by=str(entity.created_by) if entity.created_by else None
        )
    
    async def save(self, entity: Holiday) -> Holiday:
        """Save a holiday entity."""
        existing = await self.session.get(HolidayModel, str(entity.id))
        
        if existing:
            # Update existing
            existing.name = entity.name
            existing.holiday_date = entity.holiday_date
            existing.description = entity.description
            existing.is_recurring = entity.is_recurring
            model = existing
        else:
            # Create new
            model = self._to_model(entity)
            self.session.add(model)
        
        await self.session.commit()
        await self.session.refresh(model)
        
        return self._to_entity(model)
    
    async def get_by_id(self, entity_id: UUID) -> Optional[Holiday]:
        """Get a holiday by ID."""
        model = await self.session.get(HolidayModel, str(entity_id))
        return self._to_entity(model) if model else None
    
    async def delete(self, entity_id: UUID) -> bool:
        """Delete a holiday by ID."""
        model = await self.session.get(HolidayModel, str(entity_id))
        if model:
            await self.session.delete(model)
            await self.session.commit()
            return True
        return False
    
    async def list_all(self) -> List[Holiday]:
        """List all holidays."""
        result = await self.session.execute(select(HolidayModel))
        models = result.scalars().all()
        return [self._to_entity(model) for model in models]
    
    async def find_by_year(self, year: int) -> List[Holiday]:
        """Find all holidays in a specific year."""
        query = select(HolidayModel).where(
            extract('year', HolidayModel.holiday_date) == year
        )
        
        result = await self.session.execute(query)
        models = result.scalars().all()
        return [self._to_entity(model) for model in models]
    
    async def find_by_month(self, year: int, month: int) -> List[Holiday]:
        """Find all holidays in a specific month."""
        query = select(HolidayModel).where(
            and_(
                extract('year', HolidayModel.holiday_date) == year,
                extract('month', HolidayModel.holiday_date) == month
            )
        )
        
        result = await self.session.execute(query)
        models = result.scalars().all()
        return [self._to_entity(model) for model in models]
    
    async def find_by_date_range(
        self,
        start_date: date,
        end_date: date
    ) -> List[Holiday]:
        """Find holidays within a date range."""
        query = select(HolidayModel).where(
            and_(
                HolidayModel.holiday_date >= start_date,
                HolidayModel.holiday_date <= end_date
            )
        )
        
        result = await self.session.execute(query)
        models = result.scalars().all()
        return [self._to_entity(model) for model in models]
