"""
Calendar Use Cases (Application Services).
Orchestrates calendar aggregation logic across multiple domains.
"""
from datetime import date, timedelta
from typing import Dict, List
from uuid import UUID
from calendar import monthrange

from app.domain.repositories import TodoRepository, LeaveRepository, HolidayRepository
from app.domain.services import CalendarAggregationService


class GetMonthlyCalendarUseCase:
    """Use case for retrieving a monthly calendar view."""
    
    def __init__(
        self,
        todo_repository: TodoRepository,
        leave_repository: LeaveRepository,
        holiday_repository: HolidayRepository
    ):
        self.todo_repository = todo_repository
        self.leave_repository = leave_repository
        self.holiday_repository = holiday_repository
        self.aggregation_service = CalendarAggregationService()
    
    async def execute(self, user_id: UUID, year: int, month: int) -> Dict:
        """
        Get calendar view for a specific month.
        
        Returns a dictionary with todos, leaves, and holidays organized by date.
        """
        # Calculate date range for the month
        _, last_day = monthrange(year, month)
        start_date = date(year, month, 1)
        end_date = date(year, month, last_day)
        
        # Fetch all items for the month
        todos = await self.todo_repository.find_by_due_date_range(
            user_id,
            start_date,
            end_date
        )
        leaves = await self.leave_repository.find_by_date_range(
            user_id,
            start_date,
            end_date
        )
        holidays = await self.holiday_repository.find_by_date_range(
            start_date,
            end_date
        )
        
        # Build calendar view
        calendar_data = {
            "year": year,
            "month": month,
            "days": []
        }
        
        current_date = start_date
        while current_date <= end_date:
            day_data = self.aggregation_service.get_items_for_date(
                current_date,
                todos,
                leaves,
                holidays
            )
            calendar_data["days"].append(day_data)
            current_date += timedelta(days=1)
        
        return calendar_data


class GetWeeklyCalendarUseCase:
    """Use case for retrieving a weekly calendar view."""
    
    def __init__(
        self,
        todo_repository: TodoRepository,
        leave_repository: LeaveRepository,
        holiday_repository: HolidayRepository
    ):
        self.todo_repository = todo_repository
        self.leave_repository = leave_repository
        self.holiday_repository = holiday_repository
        self.aggregation_service = CalendarAggregationService()
    
    async def execute(
        self,
        user_id: UUID,
        start_date: date
    ) -> Dict:
        """
        Get calendar view for a week starting from the given date.
        
        Returns a dictionary with todos, leaves, and holidays for 7 days.
        """
        end_date = start_date + timedelta(days=6)
        
        # Fetch all items for the week
        todos = await self.todo_repository.find_by_due_date_range(
            user_id,
            start_date,
            end_date
        )
        leaves = await self.leave_repository.find_by_date_range(
            user_id,
            start_date,
            end_date
        )
        holidays = await self.holiday_repository.find_by_date_range(
            start_date,
            end_date
        )
        
        # Build weekly view
        calendar_data = {
            "start_date": start_date,
            "end_date": end_date,
            "days": []
        }
        
        current_date = start_date
        while current_date <= end_date:
            day_data = self.aggregation_service.get_items_for_date(
                current_date,
                todos,
                leaves,
                holidays
            )
            calendar_data["days"].append(day_data)
            current_date += timedelta(days=1)
        
        return calendar_data


class GetDailyCalendarUseCase:
    """Use case for retrieving a daily calendar view."""
    
    def __init__(
        self,
        todo_repository: TodoRepository,
        leave_repository: LeaveRepository,
        holiday_repository: HolidayRepository
    ):
        self.todo_repository = todo_repository
        self.leave_repository = leave_repository
        self.holiday_repository = holiday_repository
        self.aggregation_service = CalendarAggregationService()
    
    async def execute(self, user_id: UUID, target_date: date) -> Dict:
        """
        Get calendar view for a specific day.
        
        Returns todos, leaves, and holidays for that day.
        """
        # Fetch all items for the day
        todos = await self.todo_repository.find_by_due_date_range(
            user_id,
            target_date,
            target_date
        )
        leaves = await self.leave_repository.find_by_date_range(
            user_id,
            target_date,
            target_date
        )
        holidays = await self.holiday_repository.find_by_date_range(
            target_date,
            target_date
        )
        
        return self.aggregation_service.get_items_for_date(
            target_date,
            todos,
            leaves,
            holidays
        )
