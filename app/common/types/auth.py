from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING
from uuid import UUID

if TYPE_CHECKING:
    from app.auth.models import User


@dataclass(frozen=True, slots=True)
class TokenPayload:
    user_id: UUID


@dataclass(frozen=True, slots=True)
class RefreshTokenResult:
    access_token: str
    refresh_token: str
    token_type: str
    user: User
