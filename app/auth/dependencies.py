from typing import Annotated

from fastapi import Cookie, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer

from app.auth.models import User
from app.auth.selectors import UserSelector
from app.auth.services import AuthService
from app.common.database import SessionDep
from app.common.utils import decode_access_token
from config import settings

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/v1/auth/login", auto_error=False)


def get_auth_service(db: SessionDep) -> AuthService:
    return AuthService(db)


def get_refresh_token_from_cookie(
    refresh_token_cookie: Annotated[
        str | None, Cookie(alias=settings.cookie.refresh_token_name)
    ] = None,
) -> str | None:
    return refresh_token_cookie


async def get_current_user(
    db: SessionDep,
    access_token_cookie: Annotated[
        str | None,
        Cookie(alias=settings.cookie.access_token_name),
    ] = None,
    token_from_header: Annotated[str | None, Depends(oauth2_scheme)] = None,
) -> User:
    token = access_token_cookie or token_from_header

    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
            headers={"WWW-Authenticate": "Bearer"},
        )

    payload = decode_access_token(token)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user_selector = UserSelector(db)
    user = await user_selector.get_by_id(payload.user_id)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return user


async def get_current_active_user(
    current_user: Annotated[User, Depends(get_current_user)],
) -> User:
    if not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Inactive user",
        )

    return current_user


AuthServiceDep = Annotated[AuthService, Depends(get_auth_service)]
CurrentActiveUser = Annotated[User, Depends(get_current_active_user)]
RefreshTokenCookie = Annotated[str | None, Depends(get_refresh_token_from_cookie)]
