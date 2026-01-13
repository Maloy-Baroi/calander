"""
Leave API routes.
Handles HTTP requests for leave management.
"""
from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status, Query

from app.api.dependencies import (
    CurrentUser,
    get_request_leave_use_case,
    get_approve_leave_use_case,
    get_reject_leave_use_case,
    get_cancel_leave_use_case,
    get_user_leaves_use_case
)
from app.api.v1.schemas.leave import (
    LeaveCreate,
    LeaveResponse,
    LeaveApprove,
    LeaveReject
)
from app.application.use_cases.leave import (
    RequestLeaveUseCase,
    ApproveLeaveUseCase,
    RejectLeaveUseCase,
    CancelLeaveUseCase,
    GetUserLeavesUseCase
)
from app.domain.value_objects import LeaveStatus
from app.domain.exceptions import DomainException


router = APIRouter(prefix="/leaves", tags=["leaves"])


@router.post("/", response_model=LeaveResponse, status_code=status.HTTP_201_CREATED)
async def request_leave(
    leave_data: LeaveCreate,
    current_user: CurrentUser,
    use_case: RequestLeaveUseCase = Depends(get_request_leave_use_case)
):
    """Request a new leave."""
    try:
        leave = await use_case.execute(
            user_id=current_user.id,
            start_date=leave_data.start_date,
            end_date=leave_data.end_date,
            leave_type=leave_data.leave_type,
            reason=leave_data.reason
        )
        return LeaveResponse.from_entity(leave)
    except DomainException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get("/", response_model=List[LeaveResponse])
async def get_leaves(
    current_user: CurrentUser,
    status_filter: Optional[LeaveStatus] = Query(None, alias="status"),
    use_case: GetUserLeavesUseCase = Depends(get_user_leaves_use_case)
):
    """Get all leaves for the current user."""
    try:
        leaves = await use_case.execute(
            user_id=current_user.id,
            status=status_filter
        )
        return [LeaveResponse.from_entity(leave) for leave in leaves]
    except DomainException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.post("/{leave_id}/approve", response_model=LeaveResponse)
async def approve_leave(
    leave_id: UUID,
    current_user: CurrentUser,
    use_case: ApproveLeaveUseCase = Depends(get_approve_leave_use_case)
):
    """Approve a leave request (admin only)."""
    try:
        leave = await use_case.execute(
            leave_id=leave_id,
            approver_id=current_user.id,
            is_admin=current_user.is_admin
        )
        return LeaveResponse.from_entity(leave)
    except DomainException as e:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(e))


@router.post("/{leave_id}/reject", response_model=LeaveResponse)
async def reject_leave(
    leave_id: UUID,
    reject_data: LeaveReject,
    current_user: CurrentUser,
    use_case: RejectLeaveUseCase = Depends(get_reject_leave_use_case)
):
    """Reject a leave request (admin only)."""
    try:
        leave = await use_case.execute(
            leave_id=leave_id,
            approver_id=current_user.id,
            is_admin=current_user.is_admin,
            reason=reject_data.reason
        )
        return LeaveResponse.from_entity(leave)
    except DomainException as e:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(e))


@router.post("/{leave_id}/cancel", response_model=LeaveResponse)
async def cancel_leave(
    leave_id: UUID,
    current_user: CurrentUser,
    use_case: CancelLeaveUseCase = Depends(get_cancel_leave_use_case)
):
    """Cancel a leave request."""
    try:
        leave = await use_case.execute(leave_id=leave_id, user_id=current_user.id)
        return LeaveResponse.from_entity(leave)
    except DomainException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
