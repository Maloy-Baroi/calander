"""
Domain Services.
These contain domain logic that doesn't naturally fit within a single entity.
"""
from datetime import date
from typing import List
from uuid import UUID

from app.domain.entities import Leave
from app.domain.value_objects import DateRange
from app.domain.exceptions import OverlappingLeaveError


class LeaveValidationService:
    """
    Domain service for leave validation logic.
    
    This service encapsulates business rules that involve multiple entities
    or complex validation logic.
    """
    
    @staticmethod
    def validate_no_overlapping_leaves(
        new_leave_range: DateRange,
        existing_leaves: List[Leave]
    ) -> None:
        """
        Validate that a new leave request doesn't overlap with existing leaves.
        
        Business Rule: A user cannot have overlapping leave periods.
        Only considers approved or pending leaves (not rejected/cancelled).
        
        Args:
            new_leave_range: The date range of the new leave request
            existing_leaves: List of existing leaves for the user
            
        Raises:
            OverlappingLeaveError: If there's an overlap
        """
        for existing_leave in existing_leaves:
            # Skip cancelled and rejected leaves
            if existing_leave.status.value in ("cancelled", "rejected"):
                continue
            
            if new_leave_range.overlaps_with(existing_leave.date_range):
                raise OverlappingLeaveError(
                    f"Leave request overlaps with existing leave from "
                    f"{existing_leave.date_range.start_date} to "
                    f"{existing_leave.date_range.end_date}"
                )
    
    @staticmethod
    def calculate_total_leave_days(leaves: List[Leave]) -> int:
        """
        Calculate total number of leave days from a list of leaves.
        Only counts approved leaves.
        """
        return sum(
            leave.duration_days()
            for leave in leaves
            if leave.status.value == "approved"
        )


class CalendarAggregationService:
    """
    Domain service for aggregating calendar items.
    
    This service combines todos, leaves, and holidays into a unified view.
    """
    
    @staticmethod
    def get_items_for_date(
        target_date: date,
        todos: List,
        leaves: List,
        holidays: List
    ) -> dict:
        """
        Aggregate all calendar items for a specific date.
        
        Returns:
            Dictionary with categorized items for the date
        """
        result = {
            "date": target_date,
            "todos": [],
            "leaves": [],
            "holidays": []
        }
        
        # Filter todos due on this date
        for todo in todos:
            if todo.due_date == target_date:
                result["todos"].append(todo)
        
        # Filter leaves that include this date
        for leave in leaves:
            if leave.date_range.contains_date(target_date):
                result["leaves"].append(leave)
        
        # Filter holidays on this date
        for holiday in holidays:
            if holiday.holiday_date == target_date:
                result["holidays"].append(holiday)
        
        return result
