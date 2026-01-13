"""
API dependencies for FastAPI dependency injection.
Provides repository and use case instances to route handlers.
"""
from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import decode_access_token
from app.infrastructure.db.session import get_db
from app.infrastructure.repositories import (
    SQLAlchemyTodoRepository,
    SQLAlchemyLeaveRepository,
    SQLAlchemyHolidayRepository,
    SQLAlchemyUserRepository
)
from app.application.use_cases.todo import (
    CreateTodoUseCase,
    UpdateTodoUseCase,
    CompleteTodoUseCase,
    DeleteTodoUseCase,
    GetUserTodosUseCase,
    GetTodosByDateRangeUseCase
)
from app.application.use_cases.leave import (
    RequestLeaveUseCase,
    ApproveLeaveUseCase,
    RejectLeaveUseCase,
    CancelLeaveUseCase,
    GetUserLeavesUseCase,
    GetLeavesByDateRangeUseCase
)
from app.application.use_cases.holiday import (
    CreateHolidayUseCase,
    UpdateHolidayUseCase,
    DeleteHolidayUseCase,
    GetHolidaysByYearUseCase,
    GetHolidaysByMonthUseCase,
    GetHolidaysByDateRangeUseCase
)
from app.application.use_cases.calendar import (
    GetMonthlyCalendarUseCase,
    GetWeeklyCalendarUseCase,
    GetDailyCalendarUseCase
)
from app.domain.entities import User
from uuid import UUID


# Security
security = HTTPBearer()


# Repository dependencies
def get_todo_repository(
    db: AsyncSession = Depends(get_db)
) -> SQLAlchemyTodoRepository:
    """Get Todo repository instance."""
    return SQLAlchemyTodoRepository(db)


def get_leave_repository(
    db: AsyncSession = Depends(get_db)
) -> SQLAlchemyLeaveRepository:
    """Get Leave repository instance."""
    return SQLAlchemyLeaveRepository(db)


def get_holiday_repository(
    db: AsyncSession = Depends(get_db)
) -> SQLAlchemyHolidayRepository:
    """Get Holiday repository instance."""
    return SQLAlchemyHolidayRepository(db)


def get_user_repository(
    db: AsyncSession = Depends(get_db)
) -> SQLAlchemyUserRepository:
    """Get User repository instance."""
    return SQLAlchemyUserRepository(db)


# Use case dependencies - Todo
def get_create_todo_use_case(
    repo: SQLAlchemyTodoRepository = Depends(get_todo_repository)
) -> CreateTodoUseCase:
    return CreateTodoUseCase(repo)


def get_update_todo_use_case(
    repo: SQLAlchemyTodoRepository = Depends(get_todo_repository)
) -> UpdateTodoUseCase:
    return UpdateTodoUseCase(repo)


def get_complete_todo_use_case(
    repo: SQLAlchemyTodoRepository = Depends(get_todo_repository)
) -> CompleteTodoUseCase:
    return CompleteTodoUseCase(repo)


def get_delete_todo_use_case(
    repo: SQLAlchemyTodoRepository = Depends(get_todo_repository)
) -> DeleteTodoUseCase:
    return DeleteTodoUseCase(repo)


def get_user_todos_use_case(
    repo: SQLAlchemyTodoRepository = Depends(get_todo_repository)
) -> GetUserTodosUseCase:
    return GetUserTodosUseCase(repo)


# Use case dependencies - Leave
def get_request_leave_use_case(
    repo: SQLAlchemyLeaveRepository = Depends(get_leave_repository)
) -> RequestLeaveUseCase:
    return RequestLeaveUseCase(repo)


def get_approve_leave_use_case(
    repo: SQLAlchemyLeaveRepository = Depends(get_leave_repository)
) -> ApproveLeaveUseCase:
    return ApproveLeaveUseCase(repo)


def get_reject_leave_use_case(
    repo: SQLAlchemyLeaveRepository = Depends(get_leave_repository)
) -> RejectLeaveUseCase:
    return RejectLeaveUseCase(repo)


def get_cancel_leave_use_case(
    repo: SQLAlchemyLeaveRepository = Depends(get_leave_repository)
) -> CancelLeaveUseCase:
    return CancelLeaveUseCase(repo)


def get_user_leaves_use_case(
    repo: SQLAlchemyLeaveRepository = Depends(get_leave_repository)
) -> GetUserLeavesUseCase:
    return GetUserLeavesUseCase(repo)


# Use case dependencies - Holiday
def get_create_holiday_use_case(
    repo: SQLAlchemyHolidayRepository = Depends(get_holiday_repository)
) -> CreateHolidayUseCase:
    return CreateHolidayUseCase(repo)


def get_update_holiday_use_case(
    repo: SQLAlchemyHolidayRepository = Depends(get_holiday_repository)
) -> UpdateHolidayUseCase:
    return UpdateHolidayUseCase(repo)


def get_delete_holiday_use_case(
    repo: SQLAlchemyHolidayRepository = Depends(get_holiday_repository)
) -> DeleteHolidayUseCase:
    return DeleteHolidayUseCase(repo)


def get_holidays_by_year_use_case(
    repo: SQLAlchemyHolidayRepository = Depends(get_holiday_repository)
) -> GetHolidaysByYearUseCase:
    return GetHolidaysByYearUseCase(repo)


def get_holidays_by_month_use_case(
    repo: SQLAlchemyHolidayRepository = Depends(get_holiday_repository)
) -> GetHolidaysByMonthUseCase:
    return GetHolidaysByMonthUseCase(repo)


# Use case dependencies - Calendar
def get_monthly_calendar_use_case(
    todo_repo: SQLAlchemyTodoRepository = Depends(get_todo_repository),
    leave_repo: SQLAlchemyLeaveRepository = Depends(get_leave_repository),
    holiday_repo: SQLAlchemyHolidayRepository = Depends(get_holiday_repository)
) -> GetMonthlyCalendarUseCase:
    return GetMonthlyCalendarUseCase(todo_repo, leave_repo, holiday_repo)


def get_weekly_calendar_use_case(
    todo_repo: SQLAlchemyTodoRepository = Depends(get_todo_repository),
    leave_repo: SQLAlchemyLeaveRepository = Depends(get_leave_repository),
    holiday_repo: SQLAlchemyHolidayRepository = Depends(get_holiday_repository)
) -> GetWeeklyCalendarUseCase:
    return GetWeeklyCalendarUseCase(todo_repo, leave_repo, holiday_repo)


def get_daily_calendar_use_case(
    todo_repo: SQLAlchemyTodoRepository = Depends(get_todo_repository),
    leave_repo: SQLAlchemyLeaveRepository = Depends(get_leave_repository),
    holiday_repo: SQLAlchemyHolidayRepository = Depends(get_holiday_repository)
) -> GetDailyCalendarUseCase:
    return GetDailyCalendarUseCase(todo_repo, leave_repo, holiday_repo)


# Authentication
async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    user_repo: SQLAlchemyUserRepository = Depends(get_user_repository)
) -> User:
    """
    Get current authenticated user from JWT token.
    
    Raises:
        HTTPException: If token is invalid or user not found
    """
    token = credentials.credentials
    payload = decode_access_token(token)
    
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    user_id: str = payload.get("sub")
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload"
        )
    
    user = await user_repo.get_by_id(UUID(user_id))
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found"
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Inactive user"
        )
    
    return user


# Type alias for current user dependency
CurrentUser = Annotated[User, Depends(get_current_user)]
