from datetime import datetime
from typing import Annotated, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.common.schemas import BaseSchemaModel
from app.common.types import PhoneNumberE164


class UserBase(BaseSchemaModel):
    email: EmailStr
    phone_number: PhoneNumberE164 | None = None
    first_name: str | None = None
    last_name: str | None = None


class UserRegister(UserBase):
    password: Annotated[str, Field(min_length=8, max_length=100)]


class UserFullCreate(UserBase):
    hashed_password: str


class TokenRefresh(BaseModel):
    grant_type: Literal["refresh_token"] = "refresh_token"
    refresh_token: Annotated[str, Field(min_length=1)]


class UserRead(UserBase):
    id: UUID
    is_active: bool


class AuthRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    access_token: str
    refresh_token: str
    token_type: Literal["bearer"] = "bearer"
    user: UserRead


class RefreshTokenFullCreate(BaseSchemaModel):
    user_id: UUID
    token_hash: str
    expires_at: datetime
