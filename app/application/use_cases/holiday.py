"""
Holiday Use Cases (Application Services).
Orchestrates holiday management business logic.
"""
from datetime import date
from typing import List, Optional
from uuid import UUID

from app.domain.entities import Holiday
from app.domain.repositories import HolidayRepository
from app.domain.exceptions import EntityNotFoundError, UnauthorizedOperationError


class CreateHolidayUseCase:
    """Use case for creating a new holiday."""
    
    def __init__(self, holiday_repository: HolidayRepository):
        self.holiday_repository = holiday_repository
    
    async def execute(
        self,
        name: str,
        holiday_date: date,
        created_by: UUID,
        is_admin: bool,
        description: Optional[str] = None,
        is_recurring: bool = False
    ) -> Holiday:
        """Create a new holiday."""
        if not is_admin:
            raise UnauthorizedOperationError("Only admins can create holidays")
        
        holiday = Holiday(
            name=name,
            holiday_date=holiday_date,
            description=description,
            is_recurring=is_recurring,
            created_by=created_by
        )
        
        return await self.holiday_repository.save(holiday)


class UpdateHolidayUseCase:
    """Use case for updating a holiday."""
    
    def __init__(self, holiday_repository: HolidayRepository):
        self.holiday_repository = holiday_repository
    
    async def execute(
        self,
        holiday_id: UUID,
        is_admin: bool,
        name: Optional[str] = None,
        holiday_date: Optional[date] = None,
        description: Optional[str] = None,
        is_recurring: Optional[bool] = None
    ) -> Holiday:
        """Update an existing holiday."""
        if not is_admin:
            raise UnauthorizedOperationError("Only admins can update holidays")
        
        holiday = await self.holiday_repository.get_by_id(holiday_id)
        
        if not holiday:
            raise EntityNotFoundError(f"Holiday with ID {holiday_id} not found")
        
        holiday.update_details(
            name=name,
            holiday_date=holiday_date,
            description=description,
            is_recurring=is_recurring
        )
        
        return await self.holiday_repository.save(holiday)


class DeleteHolidayUseCase:
    """Use case for deleting a holiday."""
    
    def __init__(self, holiday_repository: HolidayRepository):
        self.holiday_repository = holiday_repository
    
    async def execute(self, holiday_id: UUID, is_admin: bool) -> bool:
        """Delete a holiday."""
        if not is_admin:
            raise UnauthorizedOperationError("Only admins can delete holidays")
        
        holiday = await self.holiday_repository.get_by_id(holiday_id)
        
        if not holiday:
            raise EntityNotFoundError(f"Holiday with ID {holiday_id} not found")
        
        return await self.holiday_repository.delete(holiday_id)


class GetHolidaysByYearUseCase:
    """Use case for retrieving holidays for a specific year."""
    
    def __init__(self, holiday_repository: HolidayRepository):
        self.holiday_repository = holiday_repository
    
    async def execute(self, year: int) -> List[Holiday]:
        """Get all holidays for a specific year."""
        return await self.holiday_repository.find_by_year(year)


class GetHolidaysByMonthUseCase:
    """Use case for retrieving holidays for a specific month."""
    
    def __init__(self, holiday_repository: HolidayRepository):
        self.holiday_repository = holiday_repository
    
    async def execute(self, year: int, month: int) -> List[Holiday]:
        """Get all holidays for a specific month."""
        return await self.holiday_repository.find_by_month(year, month)


class GetHolidaysByDateRangeUseCase:
    """Use case for retrieving holidays within a date range."""
    
    def __init__(self, holiday_repository: HolidayRepository):
        self.holiday_repository = holiday_repository
    
    async def execute(self, start_date: date, end_date: date) -> List[Holiday]:
        """Get holidays within a date range."""
        return await self.holiday_repository.find_by_date_range(start_date, end_date)
