"""
Pydantic schemas for Leave API.
These define the request/response models for the presentation layer.
"""
from datetime import date, datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field, ConfigDict, field_validator

from app.domain.value_objects import LeaveType, LeaveStatus


class LeaveBase(BaseModel):
    """Base schema for Leave."""
    start_date: date
    end_date: date
    leave_type: LeaveType
    reason: Optional[str] = Field(None, max_length=1000)
    
    @field_validator('end_date')
    @classmethod
    def validate_date_range(cls, v, info):
        """Ensure end_date is after or equal to start_date."""
        if 'start_date' in info.data and v < info.data['start_date']:
            raise ValueError('end_date must be after or equal to start_date')
        return v


class LeaveCreate(LeaveBase):
    """Schema for creating a new leave request."""
    pass


class LeaveApprove(BaseModel):
    """Schema for approving a leave."""
    pass


class LeaveReject(BaseModel):
    """Schema for rejecting a leave."""
    reason: Optional[str] = Field(None, max_length=1000)


class LeaveResponse(LeaveBase):
    """Schema for leave response."""
    model_config = ConfigDict(from_attributes=True)
    
    id: UUID
    user_id: UUID
    status: LeaveStatus
    created_at: datetime
    updated_at: datetime
    approved_by: Optional[UUID] = None
    approved_at: Optional[datetime] = None
    rejection_reason: Optional[str] = None
    
    @classmethod
    def from_entity(cls, leave):
        """Create response from domain entity."""
        return cls(
            id=leave.id,
            user_id=leave.user_id,
            start_date=leave.date_range.start_date,
            end_date=leave.date_range.end_date,
            leave_type=leave.leave_type,
            status=leave.status,
            reason=leave.reason,
            created_at=leave.created_at,
            updated_at=leave.updated_at,
            approved_by=leave.approved_by,
            approved_at=leave.approved_at,
            rejection_reason=leave.rejection_reason
        )
