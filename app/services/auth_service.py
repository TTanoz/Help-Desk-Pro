from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.security import hash_pw, verify_pw, create_token
from app.core.config import get_settings
from app.repositories.user_repo import UserRepository
from app.models.enums import Roles


class AuthService:
    @staticmethod
    def register(db: Session, *, username: str, password: str, role: Roles = Roles.customer):
        forced_role = Roles.customer

        if UserRepository.get_by_username(db, username):
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Username already taken")

        user = UserRepository.create(
            db,
            username=username,
            password_hash=hash_pw(password),
            role=forced_role,
        )
        db.commit(); db.refresh(user)
        return user

    @staticmethod
    def login(db: Session, *, username: str, password: str) -> dict:
        user = UserRepository.get_by_username(db, username)
        if not user or not verify_pw(password, user.password_hash):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid username or password",
            )

        if user.must_change_password:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Password change required before first login",
            )

        settings = get_settings()
        access_token = create_token(user.id)
        return {
            "access_token": access_token,
            "token_type": "bearer",
            "expires_in": int(settings.ACCESS_TOKEN_EXPIRE_MINUTES) * 60,
        }

    @staticmethod
    def me(db: Session, *, user_id: int):
        user = UserRepository.get(db, user_id)
        if not user:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
        return user
