import secrets
from datetime import datetime, timedelta
from hashlib import sha256
from uuid import UUID

import jwt
from jwt.exceptions import InvalidTokenError

from app.common.types import TokenPayload
from app.common.utils.functions import now
from config import settings


def create_access_token(
    user_id: UUID,
    expires_delta: timedelta | None = None,
    extra_claims: dict | None = None,
) -> str:
    if expires_delta is None:
        expires_delta = timedelta(minutes=settings.jwt.access_token_expire_minutes)

    current_time = now()
    expire = current_time + expires_delta

    payload = {
        "sub": str(user_id),
        "exp": expire,
        "iat": current_time,
        "type": "access",
    }

    if extra_claims:
        payload.update(extra_claims)

    return jwt.encode(
        payload=payload,
        key=settings.secret_key.get_secret_value(),
        algorithm=settings.jwt.algorithm,
    )


def decode_access_token(token: str) -> TokenPayload | None:
    try:
        payload = jwt.decode(
            jwt=token,
            key=settings.secret_key.get_secret_value(),
            algorithms=[settings.jwt.algorithm],
        )
    except InvalidTokenError:
        return None

    if payload.get("type") != "access":
        return None

    user_id_str: str | None = payload.get("sub")
    if user_id_str is None:
        return None

    try:
        user_id = UUID(user_id_str)
    except ValueError:
        return None

    return TokenPayload(user_id=user_id)


def create_refresh_token() -> str:
    return secrets.token_urlsafe(32)


def hash_token(token: str) -> str:
    return sha256(token.encode()).hexdigest()


def get_refresh_token_expires_at() -> datetime:
    return now() + timedelta(days=settings.jwt.refresh_token_expire_days)
