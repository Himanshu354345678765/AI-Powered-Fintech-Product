"""Authentication business logic."""

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.config import get_settings
from app.models.schemas import UserLogin, UserRegister, UserResponse
from app.repositories.base_repository import UserRepository
from app.utils.security import create_access_token, hash_password, verify_password

settings = get_settings()


class AuthService:
    """Handles user registration, login, and token issuance."""

    def __init__(self, db: Session):
        self.repo = UserRepository(db)

    def register(self, data: UserRegister) -> UserResponse:
        """Register a new user account."""
        if self.repo.get_by_email(data.email):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered",
            )
        user = self.repo.create(
            email=data.email,
            full_name=data.full_name,
            hashed_password=hash_password(data.password),
        )
        return UserResponse.model_validate(user)

    def login(self, data: UserLogin) -> dict:
        """Authenticate user and return JWT token."""
        user = self.repo.get_by_email(data.email)
        if not user or not verify_password(data.password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password",
            )
        token = create_access_token({"sub": str(user.id)})
        return {
            "access_token": token,
            "token_type": "bearer",
            "user": UserResponse.model_validate(user),
        }

    def get_profile(self, user_id: int) -> UserResponse:
        """Return user profile by ID."""
        user = self.repo.get_by_id(user_id)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        return UserResponse.model_validate(user)
