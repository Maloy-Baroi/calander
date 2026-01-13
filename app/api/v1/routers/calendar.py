"""
Calendar API routes.
Handles HTTP requests for calendar aggregation views.
"""
from datetime import date

from fastapi import APIRouter, Depends, HTTPException, status, Query

from app.api.dependencies import (
    CurrentUser,
    get_monthly_calendar_use_case,
    get_weekly_calendar_use_case,
    get_daily_calendar_use_case
)
from app.api.v1.schemas.todo import TodoResponse
from app.api.v1.schemas.leave import LeaveResponse
from app.api.v1.schemas.holiday import HolidayResponse
from app.application.use_cases.calendar import (
    GetMonthlyCalendarUseCase,
    GetWeeklyCalendarUseCase,
    GetDailyCalendarUseCase
)
from app.domain.exceptions import DomainException


router = APIRouter(prefix="/calendar", tags=["calendar"])


@router.get("/monthly")
async def get_monthly_calendar(
    year: int = Query(..., ge=2000, le=2100),
    month: int = Query(..., ge=1, le=12),
    current_user: CurrentUser = None,
    use_case: GetMonthlyCalendarUseCase = Depends(get_monthly_calendar_use_case)
):
    """
    Get monthly calendar view with all todos, leaves, and holidays.
    
    Returns a calendar structure with data for each day of the month.
    """
    try:
        calendar_data = await use_case.execute(
            user_id=current_user.id,
            year=year,
            month=month
        )
        
        # Transform entities to response schemas
        for day in calendar_data["days"]:
            day["todos"] = [TodoResponse.from_entity(t) for t in day["todos"]]
            day["leaves"] = [LeaveResponse.from_entity(l) for l in day["leaves"]]
            day["holidays"] = [HolidayResponse.from_entity(h) for h in day["holidays"]]
        
        return calendar_data
    except DomainException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get("/weekly")
async def get_weekly_calendar(
    start_date: date = Query(..., description="Start date of the week (YYYY-MM-DD)"),
    current_user: CurrentUser = None,
    use_case: GetWeeklyCalendarUseCase = Depends(get_weekly_calendar_use_case)
):
    """
    Get weekly calendar view starting from the specified date.
    
    Returns a calendar structure with data for 7 days.
    """
    try:
        calendar_data = await use_case.execute(
            user_id=current_user.id,
            start_date=start_date
        )
        
        # Transform entities to response schemas
        for day in calendar_data["days"]:
            day["todos"] = [TodoResponse.from_entity(t) for t in day["todos"]]
            day["leaves"] = [LeaveResponse.from_entity(l) for l in day["leaves"]]
            day["holidays"] = [HolidayResponse.from_entity(h) for h in day["holidays"]]
        
        return calendar_data
    except DomainException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get("/daily")
async def get_daily_calendar(
    target_date: date = Query(..., description="Target date (YYYY-MM-DD)"),
    current_user: CurrentUser = None,
    use_case: GetDailyCalendarUseCase = Depends(get_daily_calendar_use_case)
):
    """
    Get daily calendar view for a specific date.
    
    Returns all todos, leaves, and holidays for that day.
    """
    try:
        day_data = await use_case.execute(
            user_id=current_user.id,
            target_date=target_date
        )
        
        # Transform entities to response schemas
        day_data["todos"] = [TodoResponse.from_entity(t) for t in day_data["todos"]]
        day_data["leaves"] = [LeaveResponse.from_entity(l) for l in day_data["leaves"]]
        day_data["holidays"] = [HolidayResponse.from_entity(h) for h in day_data["holidays"]]
        
        return day_data
    except DomainException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
