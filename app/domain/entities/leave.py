"""
Leave Entity - Aggregate Root
Represents a leave request in the domain model.
"""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional
from uuid import UUID, uuid4

from app.domain.value_objects import DateRange, LeaveType, LeaveStatus
from app.domain.exceptions import InvalidStatusTransitionError, InvalidOperationError


@dataclass
class Leave:
    """
    Leave Entity (Aggregate Root).
    
    Represents a leave request with approval workflow.
    """
    user_id: UUID
    date_range: DateRange
    leave_type: LeaveType
    id: UUID = field(default_factory=uuid4)
    reason: Optional[str] = None
    status: LeaveStatus = LeaveStatus.PENDING
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
    approved_by: Optional[UUID] = None
    approved_at: Optional[datetime] = None
    rejection_reason: Optional[str] = None
    
    def __post_init__(self):
        """Validate the leave after initialization."""
        if not self.date_range:
            raise ValueError("Leave must have a date range")
    
    def approve(self, approver_id: UUID) -> None:
        """
        Approve the leave request.
        Business rule: Only pending leaves can be approved.
        """
        if self.status != LeaveStatus.PENDING:
            raise InvalidStatusTransitionError(
                f"Cannot approve leave with status: {self.status}"
            )
        
        self.status = LeaveStatus.APPROVED
        self.approved_by = approver_id
        self.approved_at = datetime.utcnow()
        self.updated_at = datetime.utcnow()
        self.rejection_reason = None  # Clear any previous rejection reason
    
    def reject(self, approver_id: UUID, reason: Optional[str] = None) -> None:
        """
        Reject the leave request.
        Business rule: Only pending leaves can be rejected.
        """
        if self.status != LeaveStatus.PENDING:
            raise InvalidStatusTransitionError(
                f"Cannot reject leave with status: {self.status}"
            )
        
        self.status = LeaveStatus.REJECTED
        self.approved_by = approver_id
        self.rejection_reason = reason
        self.updated_at = datetime.utcnow()
    
    def cancel(self, canceller_id: UUID) -> None:
        """
        Cancel the leave request.
        Business rule: User can cancel their own pending or approved leaves.
        """
        if self.status == LeaveStatus.CANCELLED:
            raise InvalidStatusTransitionError("Leave is already cancelled")
        
        if self.status == LeaveStatus.REJECTED:
            raise InvalidStatusTransitionError("Cannot cancel a rejected leave")
        
        # Only the owner can cancel their leave
        if canceller_id != self.user_id:
            raise InvalidOperationError("Only the leave owner can cancel their leave")
        
        self.status = LeaveStatus.CANCELLED
        self.updated_at = datetime.utcnow()
    
    def overlaps_with(self, other: "Leave") -> bool:
        """
        Check if this leave overlaps with another leave.
        Only consider non-cancelled and non-rejected leaves.
        """
        if other.status in (LeaveStatus.CANCELLED, LeaveStatus.REJECTED):
            return False
        
        if self.status in (LeaveStatus.CANCELLED, LeaveStatus.REJECTED):
            return False
        
        return self.date_range.overlaps_with(other.date_range)
    
    def belongs_to_user(self, user_id: UUID) -> bool:
        """Check if this leave belongs to the specified user."""
        return self.user_id == user_id
    
    def duration_days(self) -> int:
        """Get the duration of the leave in days."""
        return self.date_range.duration_days()
