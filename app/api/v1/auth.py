from datetime import UTC, datetime

from fastapi import APIRouter, Depends

from app.core.security import verify_api_key
from app.services.auth import UserCreate, UserResponse, generate_api_key

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserResponse)
async def register_user(
    user: UserCreate,
    _: str = Depends(verify_api_key),
):
    """Phase 4: user registration stub — returns generated API key."""
    _, prefix = generate_api_key()
    return UserResponse(
        id="user-stub-id",
        email=user.email,
        api_key_prefix=prefix,
        created_at=datetime.now(UTC),
    )
