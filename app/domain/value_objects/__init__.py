"""
Value Objects for the domain model.
Value objects are immutable and defined by their attributes, not identity.
"""
from dataclasses import dataclass
from datetime import date
from enum import Enum
from typing import Optional


class Priority(str, Enum):
    """Priority levels for todos."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"


class TodoStatus(str, Enum):
    """Status values for todos."""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class LeaveType(str, Enum):
    """Types of leave."""
    CASUAL = "casual"
    SICK = "sick"
    UNPAID = "unpaid"
    ANNUAL = "annual"


class LeaveStatus(str, Enum):
    """Status values for leave requests."""
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    CANCELLED = "cancelled"


@dataclass(frozen=True)
class DateRange:
    """
    Value object representing a date range.
    Ensures start_date is before or equal to end_date.
    """
    start_date: date
    end_date: date
    
    def __post_init__(self):
        if self.start_date > self.end_date:
            from app.domain.exceptions import InvalidDateRangeError
            raise InvalidDateRangeError(
                f"Start date {self.start_date} cannot be after end date {self.end_date}"
            )
    
    def overlaps_with(self, other: "DateRange") -> bool:
        """Check if this date range overlaps with another."""
        return not (self.end_date < other.start_date or self.start_date > other.end_date)
    
    def contains_date(self, check_date: date) -> bool:
        """Check if a specific date falls within this range."""
        return self.start_date <= check_date <= self.end_date
    
    def duration_days(self) -> int:
        """Calculate the duration in days."""
        return (self.end_date - self.start_date).days + 1


@dataclass(frozen=True)
class EmailAddress:
    """Value object for email addresses with validation."""
    value: str
    
    def __post_init__(self):
        if not self._is_valid_email(self.value):
            raise ValueError(f"Invalid email address: {self.value}")
    
    @staticmethod
    def _is_valid_email(email: str) -> bool:
        """Basic email validation."""
        return "@" in email and "." in email.split("@")[1]
    
    def __str__(self) -> str:
        return self.value
