"""
Sample tests for domain entities.
Demonstrates testing pure business logic without framework dependencies.
"""
import pytest
from datetime import date, datetime, timedelta
from uuid import uuid4

from app.domain.entities import Todo, Leave, Holiday
from app.domain.value_objects import Priority, TodoStatus, LeaveType, DateRange
from app.domain.exceptions import (
    InvalidStatusTransitionError,
    InvalidDateRangeError,
    InvalidOperationError
)


class TestTodoEntity:
    """Test Todo entity business logic."""
    
    def test_create_todo_with_valid_data(self):
        """Should create a todo with valid data."""
        user_id = uuid4()
        todo = Todo(
            title="Test Task",
            description="Test Description",
            due_date=date.today() + timedelta(days=7),
            priority=Priority.HIGH,
            user_id=user_id
        )
        
        assert todo.title == "Test Task"
        assert todo.status == TodoStatus.PENDING
        assert todo.priority == Priority.HIGH
        assert todo.user_id == user_id
    
    def test_create_todo_with_empty_title_raises_error(self):
        """Should raise error for empty title."""
        with pytest.raises(ValueError, match="Todo title cannot be empty"):
            Todo(title="", user_id=uuid4())
    
    def test_complete_todo_changes_status(self):
        """Should mark todo as completed."""
        todo = Todo(title="Test", user_id=uuid4())
        todo.complete()
        
        assert todo.status == TodoStatus.COMPLETED
        assert todo.completed_at is not None
    
    def test_cannot_complete_already_completed_todo(self):
        """Should not allow completing a completed todo."""
        todo = Todo(title="Test", user_id=uuid4())
        todo.complete()
        
        with pytest.raises(InvalidStatusTransitionError):
            todo.complete()
    
    def test_cannot_complete_cancelled_todo(self):
        """Should not allow completing a cancelled todo."""
        todo = Todo(title="Test", user_id=uuid4())
        todo.cancel()
        
        with pytest.raises(InvalidStatusTransitionError):
            todo.complete()
    
    def test_update_details_changes_attributes(self):
        """Should update todo attributes."""
        todo = Todo(title="Original", user_id=uuid4())
        
        todo.update_details(
            title="Updated",
            description="New description",
            priority=Priority.URGENT
        )
        
        assert todo.title == "Updated"
        assert todo.description == "New description"
        assert todo.priority == Priority.URGENT
    
    def test_is_overdue_returns_true_for_past_due_date(self):
        """Should detect overdue todos."""
        todo = Todo(
            title="Test",
            due_date=date.today() - timedelta(days=1),
            user_id=uuid4()
        )
        
        assert todo.is_overdue() is True
    
    def test_is_overdue_returns_false_for_completed_todo(self):
        """Completed todos are never overdue."""
        todo = Todo(
            title="Test",
            due_date=date.today() - timedelta(days=1),
            user_id=uuid4()
        )
        todo.complete()
        
        assert todo.is_overdue() is False


class TestLeaveEntity:
    """Test Leave entity business logic."""
    
    def test_create_leave_with_valid_data(self):
        """Should create a leave with valid date range."""
        user_id = uuid4()
        date_range = DateRange(
            start_date=date(2024, 12, 20),
            end_date=date(2024, 12, 24)
        )
        
        leave = Leave(
            user_id=user_id,
            date_range=date_range,
            leave_type=LeaveType.ANNUAL,
            reason="Holiday vacation"
        )
        
        assert leave.user_id == user_id
        assert leave.leave_type == LeaveType.ANNUAL
        assert leave.status.value == "pending"
    
    def test_approve_leave_changes_status(self):
        """Should approve pending leave."""
        leave = Leave(
            user_id=uuid4(),
            date_range=DateRange(date(2024, 12, 20), date(2024, 12, 24)),
            leave_type=LeaveType.CASUAL
        )
        
        approver_id = uuid4()
        leave.approve(approver_id)
        
        assert leave.status.value == "approved"
        assert leave.approved_by == approver_id
        assert leave.approved_at is not None
    
    def test_cannot_approve_already_approved_leave(self):
        """Should not allow approving an approved leave."""
        leave = Leave(
            user_id=uuid4(),
            date_range=DateRange(date(2024, 12, 20), date(2024, 12, 24)),
            leave_type=LeaveType.CASUAL
        )
        
        leave.approve(uuid4())
        
        with pytest.raises(InvalidStatusTransitionError):
            leave.approve(uuid4())
    
    def test_reject_leave_with_reason(self):
        """Should reject leave with reason."""
        leave = Leave(
            user_id=uuid4(),
            date_range=DateRange(date(2024, 12, 20), date(2024, 12, 24)),
            leave_type=LeaveType.CASUAL
        )
        
        leave.reject(uuid4(), "Insufficient leave balance")
        
        assert leave.status.value == "rejected"
        assert leave.rejection_reason == "Insufficient leave balance"
    
    def test_user_can_cancel_own_leave(self):
        """Should allow user to cancel their own leave."""
        user_id = uuid4()
        leave = Leave(
            user_id=user_id,
            date_range=DateRange(date(2024, 12, 20), date(2024, 12, 24)),
            leave_type=LeaveType.CASUAL
        )
        
        leave.cancel(user_id)
        
        assert leave.status.value == "cancelled"
    
    def test_cannot_cancel_other_users_leave(self):
        """Should not allow cancelling another user's leave."""
        user_id = uuid4()
        other_user_id = uuid4()
        
        leave = Leave(
            user_id=user_id,
            date_range=DateRange(date(2024, 12, 20), date(2024, 12, 24)),
            leave_type=LeaveType.CASUAL
        )
        
        with pytest.raises(InvalidOperationError):
            leave.cancel(other_user_id)
    
    def test_duration_days_calculation(self):
        """Should calculate leave duration correctly."""
        leave = Leave(
            user_id=uuid4(),
            date_range=DateRange(date(2024, 12, 20), date(2024, 12, 24)),
            leave_type=LeaveType.CASUAL
        )
        
        assert leave.duration_days() == 5  # 5 days inclusive


class TestDateRangeValueObject:
    """Test DateRange value object."""
    
    def test_create_valid_date_range(self):
        """Should create valid date range."""
        date_range = DateRange(
            start_date=date(2024, 12, 1),
            end_date=date(2024, 12, 31)
        )
        
        assert date_range.start_date == date(2024, 12, 1)
        assert date_range.end_date == date(2024, 12, 31)
    
    def test_invalid_date_range_raises_error(self):
        """Should raise error when end_date is before start_date."""
        with pytest.raises(InvalidDateRangeError):
            DateRange(
                start_date=date(2024, 12, 31),
                end_date=date(2024, 12, 1)
            )
    
    def test_overlaps_with_detects_overlap(self):
        """Should detect overlapping date ranges."""
        range1 = DateRange(date(2024, 12, 1), date(2024, 12, 10))
        range2 = DateRange(date(2024, 12, 5), date(2024, 12, 15))
        
        assert range1.overlaps_with(range2) is True
        assert range2.overlaps_with(range1) is True
    
    def test_overlaps_with_detects_no_overlap(self):
        """Should detect non-overlapping date ranges."""
        range1 = DateRange(date(2024, 12, 1), date(2024, 12, 10))
        range2 = DateRange(date(2024, 12, 15), date(2024, 12, 20))
        
        assert range1.overlaps_with(range2) is False
        assert range2.overlaps_with(range1) is False
    
    def test_contains_date(self):
        """Should check if date falls within range."""
        date_range = DateRange(date(2024, 12, 1), date(2024, 12, 31))
        
        assert date_range.contains_date(date(2024, 12, 15)) is True
        assert date_range.contains_date(date(2024, 11, 30)) is False
        assert date_range.contains_date(date(2025, 1, 1)) is False


class TestHolidayEntity:
    """Test Holiday entity."""
    
    def test_create_holiday(self):
        """Should create holiday with valid data."""
        holiday = Holiday(
            name="New Year",
            holiday_date=date(2025, 1, 1),
            description="New Year Day",
            is_recurring=True
        )
        
        assert holiday.name == "New Year"
        assert holiday.holiday_date == date(2025, 1, 1)
        assert holiday.is_recurring is True
    
    def test_is_in_year(self):
        """Should check if holiday is in specific year."""
        holiday = Holiday(
            name="Christmas",
            holiday_date=date(2024, 12, 25)
        )
        
        assert holiday.is_in_year(2024) is True
        assert holiday.is_in_year(2025) is False
    
    def test_is_in_month(self):
        """Should check if holiday is in specific month."""
        holiday = Holiday(
            name="Christmas",
            holiday_date=date(2024, 12, 25)
        )
        
        assert holiday.is_in_month(2024, 12) is True
        assert holiday.is_in_month(2024, 11) is False


# Run tests with: pytest tests/test_domain_entities.py -v
