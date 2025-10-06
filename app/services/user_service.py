from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from app.repositories.user_repo import UserRepository
from app.core.security import hash_pw
from app.models.enums import Roles


class UserService:
    @staticmethod
    def create_user(db: Session, username: str, password: str, role: Roles):
        if UserRepository.get_by_username(db, username):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Username already taken",
            )

        password_hash = hash_pw(password)
        user = UserRepository.create(
            db,
            username=username,
            password_hash=password_hash,
            role=role,
        )
        db.commit()
        db.refresh(user)
        return user

    @staticmethod
    def list_users(db: Session, skip=0, limit=50, role: Roles | None = None, q: str | None = None):
        items, total = UserRepository.list(db, skip=skip, limit=limit, role=role, q=q)
        return {"items": items, "total": total, "skip": skip, "limit": limit}

    @staticmethod
    def get_user(db: Session, user_id: int):
        user = UserRepository.get(db, user_id)
        if not user:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
        return user

    @staticmethod
    def update_user(db: Session, user_id: int, username: str | None = None, password: str | None = None, role: Roles | None = None):
        user = UserRepository.get(db, user_id)
        if not user:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

        password_hash = hash_pw(password) if password else None
        UserRepository.update(db, user, username=username, password_hash=password_hash, role=role)
        db.commit()
        db.refresh(user)
        return user

    @staticmethod
    def delete_user(db: Session, user_id: int):
        user = UserRepository.get(db, user_id)
        if not user:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

        UserRepository.delete(db, user)
        db.commit()
        return True
