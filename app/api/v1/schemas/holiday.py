"""
Pydantic schemas for Holiday API.
These define the request/response models for the presentation layer.
"""
from datetime import date, datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field, ConfigDict


class HolidayBase(BaseModel):
    """Base schema for Holiday."""
    name: str = Field(..., min_length=1, max_length=200)
    holiday_date: date
    description: Optional[str] = Field(None, max_length=1000)
    is_recurring: bool = False


class HolidayCreate(HolidayBase):
    """Schema for creating a new holiday."""
    pass


class HolidayUpdate(BaseModel):
    """Schema for updating a holiday."""
    name: Optional[str] = Field(None, min_length=1, max_length=200)
    holiday_date: Optional[date] = None
    description: Optional[str] = Field(None, max_length=1000)
    is_recurring: Optional[bool] = None


class HolidayResponse(HolidayBase):
    """Schema for holiday response."""
    model_config = ConfigDict(from_attributes=True)
    
    id: UUID
    created_at: datetime
    created_by: Optional[UUID] = None
    
    @classmethod
    def from_entity(cls, holiday):
        """Create response from domain entity."""
        return cls(
            id=holiday.id,
            name=holiday.name,
            holiday_date=holiday.holiday_date,
            description=holiday.description,
            is_recurring=holiday.is_recurring,
            created_at=holiday.created_at,
            created_by=holiday.created_by
        )
