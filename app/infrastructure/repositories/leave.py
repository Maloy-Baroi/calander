"""
Leave Repository Implementation.
Implements the LeaveRepository interface defined in the domain layer.
"""
from datetime import date
from typing import List, Optional
from uuid import UUID

from sqlalchemy import select, and_, or_
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.entities import Leave
from app.domain.repositories import LeaveRepository
from app.domain.value_objects import DateRange, LeaveType, LeaveStatus
from app.infrastructure.db.models import LeaveModel


class SQLAlchemyLeaveRepository(LeaveRepository):
    """SQLAlchemy implementation of LeaveRepository."""
    
    def __init__(self, session: AsyncSession):
        self.session = session
    
    def _to_entity(self, model: LeaveModel) -> Leave:
        """Convert database model to domain entity."""
        return Leave(
            id=UUID(model.id),
            user_id=UUID(model.user_id),
            date_range=DateRange(
                start_date=model.start_date,
                end_date=model.end_date
            ),
            leave_type=LeaveType(model.leave_type),
            status=LeaveStatus(model.status),
            reason=model.reason,
            created_at=model.created_at,
            updated_at=model.updated_at,
            approved_by=UUID(model.approved_by) if model.approved_by else None,
            approved_at=model.approved_at,
            rejection_reason=model.rejection_reason
        )
    
    def _to_model(self, entity: Leave) -> LeaveModel:
        """Convert domain entity to database model."""
        return LeaveModel(
            id=str(entity.id),
            user_id=str(entity.user_id),
            start_date=entity.date_range.start_date,
            end_date=entity.date_range.end_date,
            leave_type=entity.leave_type.value,
            status=entity.status.value,
            reason=entity.reason,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
            approved_by=str(entity.approved_by) if entity.approved_by else None,
            approved_at=entity.approved_at,
            rejection_reason=entity.rejection_reason
        )
    
    async def save(self, entity: Leave) -> Leave:
        """Save a leave entity."""
        existing = await self.session.get(LeaveModel, str(entity.id))
        
        if existing:
            # Update existing
            existing.start_date = entity.date_range.start_date
            existing.end_date = entity.date_range.end_date
            existing.leave_type = entity.leave_type.value
            existing.status = entity.status.value
            existing.reason = entity.reason
            existing.updated_at = entity.updated_at
            existing.approved_by = str(entity.approved_by) if entity.approved_by else None
            existing.approved_at = entity.approved_at
            existing.rejection_reason = entity.rejection_reason
            model = existing
        else:
            # Create new
            model = self._to_model(entity)
            self.session.add(model)
        
        await self.session.commit()
        await self.session.refresh(model)
        
        return self._to_entity(model)
    
    async def get_by_id(self, entity_id: UUID) -> Optional[Leave]:
        """Get a leave by ID."""
        model = await self.session.get(LeaveModel, str(entity_id))
        return self._to_entity(model) if model else None
    
    async def delete(self, entity_id: UUID) -> bool:
        """Delete a leave by ID."""
        model = await self.session.get(LeaveModel, str(entity_id))
        if model:
            await self.session.delete(model)
            await self.session.commit()
            return True
        return False
    
    async def list_all(self) -> List[Leave]:
        """List all leaves."""
        result = await self.session.execute(select(LeaveModel))
        models = result.scalars().all()
        return [self._to_entity(model) for model in models]
    
    async def find_by_user_id(
        self,
        user_id: UUID,
        status: Optional[LeaveStatus] = None
    ) -> List[Leave]:
        """Find leaves for a user, optionally filtered by status."""
        query = select(LeaveModel).where(LeaveModel.user_id == str(user_id))
        
        if status:
            query = query.where(LeaveModel.status == status.value)
        
        result = await self.session.execute(query)
        models = result.scalars().all()
        return [self._to_entity(model) for model in models]
    
    async def find_overlapping_leaves(
        self,
        user_id: UUID,
        start_date: date,
        end_date: date,
        exclude_id: Optional[UUID] = None
    ) -> List[Leave]:
        """Find leaves that overlap with the given date range."""
        # Overlap condition: NOT (end_date < start OR start_date > end)
        # Which is: end_date >= start AND start_date <= end
        query = select(LeaveModel).where(
            and_(
                LeaveModel.user_id == str(user_id),
                LeaveModel.end_date >= start_date,
                LeaveModel.start_date <= end_date,
                # Exclude cancelled and rejected leaves from overlap check
                LeaveModel.status.in_([
                    LeaveStatus.PENDING.value,
                    LeaveStatus.APPROVED.value
                ])
            )
        )
        
        if exclude_id:
            query = query.where(LeaveModel.id != str(exclude_id))
        
        result = await self.session.execute(query)
        models = result.scalars().all()
        return [self._to_entity(model) for model in models]
    
    async def find_by_date_range(
        self,
        user_id: UUID,
        start_date: date,
        end_date: date
    ) -> List[Leave]:
        """Find leaves within a date range."""
        query = select(LeaveModel).where(
            and_(
                LeaveModel.user_id == str(user_id),
                LeaveModel.start_date <= end_date,
                LeaveModel.end_date >= start_date
            )
        )
        
        result = await self.session.execute(query)
        models = result.scalars().all()
        return [self._to_entity(model) for model in models]
