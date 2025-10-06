from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field
from app.models.enums import Priority, Status


class TicketBase(BaseModel):
    title: str = Field(..., min_length=3, max_length=100)
    description: str = Field(..., min_length=5)
    priority: Priority = Priority.medium


class TicketCreate(TicketBase):
    pass


class TicketUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    priority: Priority | None = None


class TicketAssign(BaseModel):
    assigned_to: int

class TicketTransition(BaseModel):
    next_status: Status

class TicketRead(BaseModel):
    id: int
    title: str
    description: str
    status: Status
    priority: Priority
    created_by: int
    assigned_to: int | None
    created_at: datetime
    updated_at: datetime | None
    comments_count: int = 0

    model_config = ConfigDict(from_attributes=True)