from fastapi import Response

from config import settings


def set_auth_cookies(
    response: Response,
    access_token: str,
    refresh_token: str,
) -> None:
    response.set_cookie(
        key=settings.cookie.access_token_name,
        value=access_token,
        max_age=settings.jwt.access_token_expire_minutes * 60,
        httponly=True,
        secure=settings.cookie.secure,
        samesite=settings.cookie.samesite,
        domain=settings.cookie.domain,
    )

    response.set_cookie(
        key=settings.cookie.refresh_token_name,
        value=refresh_token,
        max_age=settings.jwt.refresh_token_expire_days * 24 * 60 * 60,
        httponly=True,
        secure=settings.cookie.secure,
        samesite=settings.cookie.samesite,
        domain=settings.cookie.domain,
    )


def clear_auth_cookies(response: Response) -> None:
    response.delete_cookie(
        key=settings.cookie.access_token_name,
        domain=settings.cookie.domain,
    )
    response.delete_cookie(
        key=settings.cookie.refresh_token_name,
        domain=settings.cookie.domain,
    )
