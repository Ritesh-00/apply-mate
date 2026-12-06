from src.core.exceptions import AuthenticationError, NotFoundError
from src.core.logging import get_logger
from src.core.security import create_access_token, hash_password, verify_password
from src.db.repositories.user_repo import UserRepository
from src.schemas.auth import (
    TokenResponse,
    UserLoginRequest,
    UserPublicResponse,
    UserRegisterRequest,
)

logger = get_logger(__name__)


def register_user(
    payload: UserRegisterRequest,
    user_repo: UserRepository | None = None,
) -> UserPublicResponse:
    """Hash password and persist a new user account."""
    repo = user_repo or UserRepository()
    password_hash = hash_password(payload.password)
    user_doc = repo.create_user(
        email=str(payload.email),
        password_hash=password_hash,
        full_name=payload.full_name,
    )
    logger.info("Registered new user id=%s", user_doc["id"])
    return UserPublicResponse(
        id=user_doc["id"],
        email=user_doc["email"],
        full_name=user_doc["full_name"],
    )


def authenticate_user(
    payload: UserLoginRequest,
    user_repo: UserRepository | None = None,
) -> TokenResponse:
    """Verify credentials and issue a signed JWT access token."""
    repo = user_repo or UserRepository()
    user_doc = repo.get_by_email(str(payload.email))
    if not user_doc or not verify_password(payload.password, user_doc["password_hash"]):
        raise AuthenticationError("Invalid email or password.")

    token = create_access_token(subject=user_doc["id"])
    logger.info("Authenticated user id=%s", user_doc["id"])
    return TokenResponse(
        access_token=token,
        user=UserPublicResponse(
            id=user_doc["id"],
            email=user_doc["email"],
            full_name=user_doc["full_name"],
        ),
    )


def get_user_profile(
    user_id: str,
    user_repo: UserRepository | None = None,
) -> UserPublicResponse:
    """Fetch public user profile for an authenticated user ID."""
    repo = user_repo or UserRepository()
    user_doc = repo.get_by_id(user_id)
    if not user_doc:
        raise NotFoundError("User not found.")
    return UserPublicResponse(
        id=user_doc["id"],
        email=user_doc["email"],
        full_name=user_doc["full_name"],
    )
