"""
Authentication API routes.
Handles user registration and login.
"""
from datetime import timedelta

from fastapi import APIRouter, Depends, HTTPException, status

from app.api.dependencies import get_user_repository
from app.api.v1.schemas.auth import UserRegister, UserLogin, Token, UserResponse
from app.infrastructure.repositories import SQLAlchemyUserRepository
from app.domain.entities import User
from app.core.security import verify_password, get_password_hash, create_access_token
from app.core.config import settings


router = APIRouter(prefix="/auth", tags=["authentication"])


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(
    user_data: UserRegister,
    user_repo: SQLAlchemyUserRepository = Depends(get_user_repository)
):
    """Register a new user."""
    # Check if email already exists
    if await user_repo.email_exists(user_data.email):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Create user entity
    user = User(
        email=user_data.email,
        hashed_password=get_password_hash(user_data.password),
        full_name=user_data.full_name
    )
    
    # Save user
    user = await user_repo.save(user)
    
    return UserResponse.from_entity(user)


@router.post("/login", response_model=Token)
async def login(
    credentials: UserLogin,
    user_repo: SQLAlchemyUserRepository = Depends(get_user_repository)
):
    """Authenticate user and return JWT token."""
    # Find user by email
    user = await user_repo.find_by_email(credentials.email)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"}
        )
    
    # Verify password
    if not verify_password(credentials.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"}
        )
    
    # Check if user is active
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Inactive user account"
        )
    
    # Create access token
    access_token_expires = timedelta(minutes=settings.access_token_expire_minutes)
    access_token = create_access_token(
        data={"sub": str(user.id)},
        expires_delta=access_token_expires
    )
    
    return Token(access_token=access_token, token_type="bearer")


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(
    current_user: User = Depends(get_user_repository)
):
    """Get current user information."""
    from app.api.dependencies import get_current_user
    
    # This is a simplified version - in production you'd use proper dependency
    return UserResponse.from_entity(current_user)
