"""
Holiday API routes.
Handles HTTP requests for holiday management.
"""
from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status, Query

from app.api.dependencies import (
    CurrentUser,
    get_create_holiday_use_case,
    get_update_holiday_use_case,
    get_delete_holiday_use_case,
    get_holidays_by_year_use_case,
    get_holidays_by_month_use_case
)
from app.api.v1.schemas.holiday import (
    HolidayCreate,
    HolidayUpdate,
    HolidayResponse
)
from app.application.use_cases.holiday import (
    CreateHolidayUseCase,
    UpdateHolidayUseCase,
    DeleteHolidayUseCase,
    GetHolidaysByYearUseCase,
    GetHolidaysByMonthUseCase
)
from app.domain.exceptions import DomainException


router = APIRouter(prefix="/holidays", tags=["holidays"])


@router.post("/", response_model=HolidayResponse, status_code=status.HTTP_201_CREATED)
async def create_holiday(
    holiday_data: HolidayCreate,
    current_user: CurrentUser,
    use_case: CreateHolidayUseCase = Depends(get_create_holiday_use_case)
):
    """Create a new holiday (admin only)."""
    try:
        holiday = await use_case.execute(
            name=holiday_data.name,
            holiday_date=holiday_data.holiday_date,
            description=holiday_data.description,
            is_recurring=holiday_data.is_recurring,
            created_by=current_user.id,
            is_admin=current_user.is_admin
        )
        return HolidayResponse.from_entity(holiday)
    except DomainException as e:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(e))


@router.get("/", response_model=List[HolidayResponse])
async def get_holidays(
    year: int = Query(..., ge=2000, le=2100),
    month: int = Query(None, ge=1, le=12),
    use_case_year: GetHolidaysByYearUseCase = Depends(get_holidays_by_year_use_case),
    use_case_month: GetHolidaysByMonthUseCase = Depends(get_holidays_by_month_use_case)
):
    """Get holidays by year or month."""
    try:
        if month:
            holidays = await use_case_month.execute(year=year, month=month)
        else:
            holidays = await use_case_year.execute(year=year)
        
        return [HolidayResponse.from_entity(holiday) for holiday in holidays]
    except DomainException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.put("/{holiday_id}", response_model=HolidayResponse)
async def update_holiday(
    holiday_id: UUID,
    holiday_data: HolidayUpdate,
    current_user: CurrentUser,
    use_case: UpdateHolidayUseCase = Depends(get_update_holiday_use_case)
):
    """Update a holiday (admin only)."""
    try:
        holiday = await use_case.execute(
            holiday_id=holiday_id,
            is_admin=current_user.is_admin,
            name=holiday_data.name,
            holiday_date=holiday_data.holiday_date,
            description=holiday_data.description,
            is_recurring=holiday_data.is_recurring
        )
        return HolidayResponse.from_entity(holiday)
    except DomainException as e:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(e))


@router.delete("/{holiday_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_holiday(
    holiday_id: UUID,
    current_user: CurrentUser,
    use_case: DeleteHolidayUseCase = Depends(get_delete_holiday_use_case)
):
    """Delete a holiday (admin only)."""
    try:
        await use_case.execute(holiday_id=holiday_id, is_admin=current_user.is_admin)
    except DomainException as e:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(e))
