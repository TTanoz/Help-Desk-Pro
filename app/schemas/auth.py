from typing import Annotated, TypeAlias
from datetime import datetime
from pydantic import BaseModel, ConfigDict, StringConstraints

from app.models.enums import Roles


UsernameType: TypeAlias = Annotated[str, StringConstraints(
    min_length=3, max_length=20, pattern=r"^[A-Za-z0-9_]+$"
)]
PasswordType: TypeAlias = Annotated[str, StringConstraints(
    min_length=8, max_length=64
)]


class RegisterRequest(BaseModel):
    username: UsernameType
    password: PasswordType

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int

class LoginRequest(BaseModel):
    username: UsernameType
    password: PasswordType


class Me(BaseModel):
    id: int
    username: str
    role: Roles
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)