from fastapi import APIRouter, Depends, status

from src.api.dependencies import get_current_user_id
from src.schemas.auth import (
    TokenResponse,
    UserLoginRequest,
    UserPublicResponse,
    UserRegisterRequest,
)
from src.services.auth_service import authenticate_user, get_user_profile, register_user

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserPublicResponse, status_code=status.HTTP_201_CREATED)
def register(payload: UserRegisterRequest) -> UserPublicResponse:
    """Create a new user account."""
    return register_user(payload)


@router.post("/login", response_model=TokenResponse)
def login(payload: UserLoginRequest) -> TokenResponse:
    """Authenticate with email/password and receive a Bearer JWT token."""
    return authenticate_user(payload)


@router.get("/me", response_model=UserPublicResponse)
def get_me(user_id: str = Depends(get_current_user_id)) -> UserPublicResponse:
    """Return the currently authenticated user's public profile."""
    return get_user_profile(user_id)
