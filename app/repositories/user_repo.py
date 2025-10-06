from typing import Literal, Sequence, Tuple
from sqlalchemy import select, func, asc, desc
from sqlalchemy.orm import Session

from app.models.user import User
from app.models.enums import Roles


SortBy = Literal["id", "username", "created_at"]
SortDir = Literal["asc", "desc"]


class UserRepository:
    @staticmethod
    def get(db: Session, user_id: int) -> User | None:
        return db.get(User, user_id)

    @staticmethod
    def get_by_username(db: Session, username: str) -> User | None:
        stmt = select(User).where(User.username == username)
        return db.execute(stmt).scalar_one_or_none()

    @staticmethod
    def list(
        db: Session,
        *,
        skip: int = 0,
        limit: int = 50,
        role: Roles | None = None,
        q: str | None = None,
        sort_by: SortBy = "created_at",
        sort_dir: SortDir = "desc",
    ) -> Tuple[Sequence[User], int]:
        stmt = select(User)
        count_stmt = select(func.count(User.id))

        if role:
            stmt = stmt.where(User.role == role)
            count_stmt = count_stmt.where(User.role == role)

        if q:
            like = f"%{q}%"
            stmt = stmt.where(User.username.ilike(like))
            count_stmt = count_stmt.where(User.username.ilike(like))

        order_col = {
            "id": User.id,
            "username": User.username,
            "created_at": User.created_at,
        }[sort_by]
        order_fn = asc if sort_dir == "asc" else desc
        stmt = stmt.order_by(order_fn(order_col))

        stmt = stmt.offset(skip).limit(limit)

        items = db.execute(stmt).scalars().all()
        total = db.execute(count_stmt).scalar_one()
        return items, int(total)

    @staticmethod
    def create(
        db: Session,
        *,
        username: str,
        password_hash: str,
        role: Roles,
    ) -> User:
        user = User(username=username, password_hash=password_hash, role=role)
        db.add(user)
        db.flush()
        return user

    @staticmethod
    def update(
        db: Session,
        user: User,
        *,
        username: str | None = None,
        password_hash: str | None = None,
        role: Roles | None = None,
    ) -> User:
        if username is not None:
            user.username = username
        if password_hash is not None:
            user.password_hash = password_hash
        if role is not None:
            user.role = role
        db.flush()
        return user

    @staticmethod
    def delete(db: Session, user: User) -> None:
        db.delete(user)
        db.flush()