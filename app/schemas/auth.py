from typing import Annotated, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.schemas.base import BaseSchemaModel
from app.types import PhoneNumberE164


class UserRegister(BaseSchemaModel):
    email: EmailStr
    phone_number: PhoneNumberE164 | None = None
    password: Annotated[str, Field(min_length=8, max_length=100)]
    first_name: str | None = None
    last_name: str | None = None


class TokenRefresh(BaseModel):
    grant_type: Literal["refresh_token"] = "refresh_token"
    refresh_token: Annotated[str, Field(min_length=1)]


class UserRead(BaseSchemaModel):
    id: UUID
    email: str
    phone_number: str | None
    first_name: str | None
    last_name: str | None
    name: str
    is_active: bool


class AuthRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    access_token: str
    refresh_token: str
    token_type: Literal["bearer"] = "bearer"
    user: UserRead
