from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field


class AttachmentCreate(BaseModel):
    file_name: str = Field(min_length=1, max_length=255)
    url: str = Field(min_length=1, max_length=2048)


class AttachmentRead(BaseModel):
    id: int
    ticket_id: int
    file_name: str
    uploaded_by: int
    url: str
    uploaded_at: datetime

    model_config = ConfigDict(from_attributes=True)