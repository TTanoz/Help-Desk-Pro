from datetime import datetime
from pydantic import BaseModel, ConfigDict

class CommentCreate(BaseModel):
    message: str

class CommentRead(CommentCreate):
    id: int
    user_id: int
    ticket_id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)