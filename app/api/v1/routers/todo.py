"""
Todo API routes.
Handles HTTP requests for todo management.
"""
from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status, Query

from app.api.dependencies import (
    CurrentUser,
    get_create_todo_use_case,
    get_update_todo_use_case,
    get_complete_todo_use_case,
    get_delete_todo_use_case,
    get_user_todos_use_case
)
from app.api.v1.schemas.todo import TodoCreate, TodoUpdate, TodoResponse
from app.application.use_cases.todo import (
    CreateTodoUseCase,
    UpdateTodoUseCase,
    CompleteTodoUseCase,
    DeleteTodoUseCase,
    GetUserTodosUseCase
)
from app.domain.value_objects import TodoStatus
from app.domain.exceptions import DomainException


router = APIRouter(prefix="/todos", tags=["todos"])


@router.post("/", response_model=TodoResponse, status_code=status.HTTP_201_CREATED)
async def create_todo(
    todo_data: TodoCreate,
    current_user: CurrentUser,
    use_case: CreateTodoUseCase = Depends(get_create_todo_use_case)
):
    """Create a new todo."""
    try:
        todo = await use_case.execute(
            user_id=current_user.id,
            title=todo_data.title,
            description=todo_data.description,
            due_date=todo_data.due_date,
            priority=todo_data.priority
        )
        return TodoResponse.from_entity(todo)
    except DomainException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get("/", response_model=List[TodoResponse])
async def get_todos(
    current_user: CurrentUser,
    status_filter: Optional[TodoStatus] = Query(None, alias="status"),
    use_case: GetUserTodosUseCase = Depends(get_user_todos_use_case)
):
    """Get all todos for the current user."""
    try:
        todos = await use_case.execute(
            user_id=current_user.id,
            status=status_filter
        )
        return [TodoResponse.from_entity(todo) for todo in todos]
    except DomainException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.put("/{todo_id}", response_model=TodoResponse)
async def update_todo(
    todo_id: UUID,
    todo_data: TodoUpdate,
    current_user: CurrentUser,
    use_case: UpdateTodoUseCase = Depends(get_update_todo_use_case)
):
    """Update a todo."""
    try:
        todo = await use_case.execute(
            todo_id=todo_id,
            user_id=current_user.id,
            title=todo_data.title,
            description=todo_data.description,
            due_date=todo_data.due_date,
            priority=todo_data.priority
        )
        return TodoResponse.from_entity(todo)
    except DomainException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.post("/{todo_id}/complete", response_model=TodoResponse)
async def complete_todo(
    todo_id: UUID,
    current_user: CurrentUser,
    use_case: CompleteTodoUseCase = Depends(get_complete_todo_use_case)
):
    """Mark a todo as completed."""
    try:
        todo = await use_case.execute(todo_id=todo_id, user_id=current_user.id)
        return TodoResponse.from_entity(todo)
    except DomainException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.delete("/{todo_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_todo(
    todo_id: UUID,
    current_user: CurrentUser,
    use_case: DeleteTodoUseCase = Depends(get_delete_todo_use_case)
):
    """Delete a todo."""
    try:
        await use_case.execute(todo_id=todo_id, user_id=current_user.id)
    except DomainException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
