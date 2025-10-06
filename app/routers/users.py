from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, Response, status, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.deps import admin_required, get_current_user
from app.schemas.user import UserCreate, UserRead, UserUpdate, UserMeUpdate
from app.schemas.common import ListResponse
from app.models.enums import Roles
from app.services.user_service import UserService
from app.models.user import User
from app.core.security import verify_pw, hash_pw

router = APIRouter(prefix="/users", tags=["Users"])


@router.post(
    "/",
    response_model=UserRead,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(admin_required
)],
)
def create_user(
    user_in: UserCreate,
    response: Response,
    db: Annotated[Session, Depends(get_db)],
):
    user = UserService.create_user(db, user_in.username, user_in.password, user_in.role)
    response.headers["Location"] = f"/users/{user.id}"
    return user


@router.get(
    "/",
    response_model=ListResponse[UserRead],
    dependencies=[Depends(admin_required
)],
)
def list_users(
    db: Annotated[Session, Depends(get_db)],
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    role: Roles | None = Query(None),
    q: str | None = Query(None, description="Filter by username (icontains)"),
):
    return UserService.list_users(db, skip=skip, limit=limit, role=role, q=q)


@router.get(
    "/{user_id}",
    response_model=UserRead,
    dependencies=[Depends(admin_required
)],
)
def get_user(
    user_id: int,
    db: Annotated[Session, Depends(get_db)],
):
    return UserService.get_user(db, user_id)

@router.patch("/me", response_model=UserRead)
def update_me(
    user_in: UserMeUpdate,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
):
    user = current_user

    if user_in.new_password:
        if not user_in.old_password:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Old password required to change password",
            )
        if not verify_pw(user_in.old_password, user.password_hash):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid current password",
            )
        user.password_hash = hash_pw(user_in.new_password)

    if user_in.username and user_in.username != user.username:
        user.username = user_in.username

    db.commit()
    db.refresh(user)
    return user


@router.patch(
    "/{user_id}",
    response_model=UserRead,
    dependencies=[Depends(admin_required
)],
)
def update_user_as_admin(
    user_id: int,
    user_in: UserUpdate,
    db: Annotated[Session, Depends(get_db)],
):
    return UserService.update_user(
        db,
        user_id,
        username=user_in.username,
        password=user_in.password,
        role=user_in.role,
    )


@router.delete(
    "/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(admin_required
)],
)
def delete_user(
    user_id: int,
    db: Annotated[Session, Depends(get_db)],
):
    ok = UserService.delete_user(db, user_id)
    if not ok:
        raise HTTPException(status_code=404, detail="User not found")

