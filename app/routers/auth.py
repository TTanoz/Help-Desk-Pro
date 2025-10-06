from typing import Annotated
from fastapi import APIRouter, Depends, status, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.deps import get_current_user
from app.services.auth_service import AuthService
from app.schemas.auth import LoginRequest, TokenResponse, Me, RegisterRequest
from app.schemas.user import UserRead
from app.repositories.user_repo import UserRepository
from app.models.enums import Roles
from app.core.security import verify_pw, hash_pw

router = APIRouter(prefix="/auth", tags=["Auth"])

@router.post("/register", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def register(user_in: RegisterRequest, db: Annotated[Session, Depends(get_db)]):
    return AuthService.register(
        db,
        username=user_in.username,
        password=user_in.password,
    )

@router.post("/login", response_model=TokenResponse)
def login(body: LoginRequest, db: Annotated[Session, Depends(get_db)]):
    return AuthService.login(db, username=body.username, password=body.password)


@router.get("/me", response_model=Me)
def me(
    current_user: Annotated[UserRead, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
):
    return AuthService.me(db, user_id=current_user.id)


class InitialChangePasswordRequest(BaseModel):
    username: str = Field(min_length=3, max_length=20, pattern=r"^[A-Za-z0-9_]+$")
    old_password: str = Field(min_length=8, max_length=64)
    new_password: str = Field(min_length=8, max_length=64)

@router.post("/change-password-initial", status_code=status.HTTP_200_OK)
def change_password_initial(
    body: InitialChangePasswordRequest,
    db: Annotated[Session, Depends(get_db)],
):
    user = UserRepository.get_by_username(db, body.username)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    if user.role != Roles.admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admin can use this endpoint",
        )
    if not verify_pw(body.old_password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid current password")

    user.password_hash = hash_pw(body.new_password)
    if hasattr(user, "must_change_password"):
        user.must_change_password = False

    db.commit()
    return {"detail": "Admin password changed successfully. You can now log in."}
