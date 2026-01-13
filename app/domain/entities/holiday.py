"""
Holiday Entity
Represents a public holiday in the domain model.
"""
from dataclasses import dataclass, field
from datetime import date, datetime
from typing import Optional
from uuid import UUID, uuid4


@dataclass
class Holiday:
    """
    Holiday Entity.
    
    Represents a public holiday that affects the entire organization.
    Unlike Leave, holidays are system-wide and don't require approval.
    """
    name: str
    holiday_date: date
    id: UUID = field(default_factory=uuid4)
    description: Optional[str] = None
    is_recurring: bool = False  # If true, holiday occurs annually
    created_at: datetime = field(default_factory=datetime.utcnow)
    created_by: Optional[UUID] = None
    
    def __post_init__(self):
        """Validate the holiday after initialization."""
        if not self.name or not self.name.strip():
            raise ValueError("Holiday name cannot be empty")
        
        if not self.holiday_date:
            raise ValueError("Holiday must have a date")
    
    def update_details(
        self,
        name: Optional[str] = None,
        holiday_date: Optional[date] = None,
        description: Optional[str] = None,
        is_recurring: Optional[bool] = None
    ) -> None:
        """Update holiday details."""
        if name is not None:
            if not name.strip():
                raise ValueError("Holiday name cannot be empty")
            self.name = name
        
        if holiday_date is not None:
            self.holiday_date = holiday_date
        
        if description is not None:
            self.description = description
        
        if is_recurring is not None:
            self.is_recurring = is_recurring
    
    def is_in_year(self, year: int) -> bool:
        """Check if this holiday falls in the specified year."""
        return self.holiday_date.year == year
    
    def is_in_month(self, year: int, month: int) -> bool:
        """Check if this holiday falls in the specified month."""
        return self.holiday_date.year == year and self.holiday_date.month == month
    
    def is_upcoming(self) -> bool:
        """Check if this holiday is in the future."""
        return self.holiday_date >= date.today()
