"""
Leave Use Cases (Application Services).
Orchestrates leave management business logic.
"""
from datetime import date
from typing import List, Optional
from uuid import UUID

from app.domain.entities import Leave
from app.domain.repositories import LeaveRepository
from app.domain.value_objects import DateRange, LeaveType, LeaveStatus
from app.domain.services import LeaveValidationService
from app.domain.exceptions import (
    EntityNotFoundError,
    UnauthorizedOperationError,
    InvalidOperationError
)


class RequestLeaveUseCase:
    """Use case for requesting a new leave."""
    
    def __init__(self, leave_repository: LeaveRepository):
        self.leave_repository = leave_repository
        self.validation_service = LeaveValidationService()
    
    async def execute(
        self,
        user_id: UUID,
        start_date: date,
        end_date: date,
        leave_type: LeaveType,
        reason: Optional[str] = None
    ) -> Leave:
        """Request a new leave."""
        # Create date range
        date_range = DateRange(start_date=start_date, end_date=end_date)
        
        # Check for overlapping leaves
        existing_leaves = await self.leave_repository.find_overlapping_leaves(
            user_id=user_id,
            start_date=start_date,
            end_date=end_date
        )
        
        # Validate no overlaps
        self.validation_service.validate_no_overlapping_leaves(
            date_range,
            existing_leaves
        )
        
        # Create leave entity
        leave = Leave(
            user_id=user_id,
            date_range=date_range,
            leave_type=leave_type,
            reason=reason
        )
        
        return await self.leave_repository.save(leave)


class ApproveLeaveUseCase:
    """Use case for approving a leave request."""
    
    def __init__(self, leave_repository: LeaveRepository):
        self.leave_repository = leave_repository
    
    async def execute(
        self,
        leave_id: UUID,
        approver_id: UUID,
        is_admin: bool
    ) -> Leave:
        """Approve a leave request."""
        if not is_admin:
            raise UnauthorizedOperationError("Only admins can approve leaves")
        
        leave = await self.leave_repository.get_by_id(leave_id)
        
        if not leave:
            raise EntityNotFoundError(f"Leave with ID {leave_id} not found")
        
        leave.approve(approver_id)
        
        return await self.leave_repository.save(leave)


class RejectLeaveUseCase:
    """Use case for rejecting a leave request."""
    
    def __init__(self, leave_repository: LeaveRepository):
        self.leave_repository = leave_repository
    
    async def execute(
        self,
        leave_id: UUID,
        approver_id: UUID,
        is_admin: bool,
        reason: Optional[str] = None
    ) -> Leave:
        """Reject a leave request."""
        if not is_admin:
            raise UnauthorizedOperationError("Only admins can reject leaves")
        
        leave = await self.leave_repository.get_by_id(leave_id)
        
        if not leave:
            raise EntityNotFoundError(f"Leave with ID {leave_id} not found")
        
        leave.reject(approver_id, reason)
        
        return await self.leave_repository.save(leave)


class CancelLeaveUseCase:
    """Use case for cancelling a leave request."""
    
    def __init__(self, leave_repository: LeaveRepository):
        self.leave_repository = leave_repository
    
    async def execute(self, leave_id: UUID, user_id: UUID) -> Leave:
        """Cancel a leave request."""
        leave = await self.leave_repository.get_by_id(leave_id)
        
        if not leave:
            raise EntityNotFoundError(f"Leave with ID {leave_id} not found")
        
        leave.cancel(user_id)
        
        return await self.leave_repository.save(leave)


class GetUserLeavesUseCase:
    """Use case for retrieving leaves for a user."""
    
    def __init__(self, leave_repository: LeaveRepository):
        self.leave_repository = leave_repository
    
    async def execute(
        self,
        user_id: UUID,
        status: Optional[LeaveStatus] = None
    ) -> List[Leave]:
        """Get all leaves for a user, optionally filtered by status."""
        return await self.leave_repository.find_by_user_id(user_id, status)


class GetLeavesByDateRangeUseCase:
    """Use case for retrieving leaves within a date range."""
    
    def __init__(self, leave_repository: LeaveRepository):
        self.leave_repository = leave_repository
    
    async def execute(
        self,
        user_id: UUID,
        start_date: date,
        end_date: date
    ) -> List[Leave]:
        """Get leaves within a date range for a user."""
        return await self.leave_repository.find_by_date_range(
            user_id,
            start_date,
            end_date
        )
