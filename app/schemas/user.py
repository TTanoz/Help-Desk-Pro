from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import Roles
from app.schemas.auth import UsernameType, PasswordType

class UserBase(BaseModel):
    username: UsernameType
    role: Roles

class UserCreate(UserBase):
    password: PasswordType

class UserRead(UserBase):
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class UserUpdate(BaseModel):
    username: str | None = None
    password: str | None = None
    role: Roles | None = None

class UserMeUpdate(BaseModel):
    username: str | None = Field(None, min_length=3, max_length=20)
    old_password: str | None = Field(None, min_length=8, max_length=64)
    new_password: str | None = Field(None, min_length=8, max_length=64)