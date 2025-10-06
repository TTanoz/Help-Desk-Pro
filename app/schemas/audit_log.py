from datetime import datetime
from pydantic import BaseModel


class AuditLogRead(BaseModel):
    id: int
    correlation_id: str | None
    user_id: int | None
    ip: str | None
    ua: str | None
    method: str
    path: str
    status: int
    duration_ms: float
    request_body: dict | None
    response_body: dict | str | None
    created_at: datetime

    class Config:
        from_attributes = True