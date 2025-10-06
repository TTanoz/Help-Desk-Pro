
from typing import Any

from sqlalchemy.orm import Session
from app.models.audit_log import AuditLog


class AuditRepo:
    @staticmethod
    def create(db: Session, data: dict[str, Any]) -> AuditLog:
        obj = AuditLog(**data)
        db.add(obj)
        db.commit()
        db.refresh(obj)
        return obj