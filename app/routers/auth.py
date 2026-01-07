from typing import Annotated

from fastapi import (
    APIRouter,
    BackgroundTasks,
    Depends,
    Form,
    HTTPException,
    Response,
    status,
)
from fastapi.security import OAuth2PasswordRequestFormStrict

from app.dependencies import AuthServiceDep, CurrentActiveUser, RefreshTokenCookie
from app.schemas import AuthRead, TokenRefresh, UserRegister
from app.tasks import cleanup_expired_tokens_task
from app.types import RefreshTokenResult
from app.utils import clear_auth_cookies, set_auth_cookies

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post(
    path="/register",
    response_model=AuthRead,
    status_code=status.HTTP_201_CREATED,
    name="auth:register",
)
async def register(
    data: UserRegister,
    response: Response,
    service: AuthServiceDep,
) -> RefreshTokenResult:
    result = await service.register(
        email=data.email,
        password=data.password,
        phone_number=data.phone_number,
        first_name=data.first_name,
        last_name=data.last_name,
    )

    set_auth_cookies(response, result.access_token, result.refresh_token)

    return result


@router.post(
    path="/login",
    response_model=AuthRead,
    name="auth:login",
)
async def login(
    form_data: Annotated[OAuth2PasswordRequestFormStrict, Depends()],
    response: Response,
    background_tasks: BackgroundTasks,
    service: AuthServiceDep,
) -> RefreshTokenResult:
    result = await service.login(
        username=form_data.username,
        password=form_data.password,
    )

    set_auth_cookies(response, result.access_token, result.refresh_token)

    background_tasks.add_task(cleanup_expired_tokens_task, result.user.id)

    return result


@router.post(
    path="/refresh",
    response_model=AuthRead,
    name="auth:refresh",
)
async def refresh(
    response: Response,
    background_tasks: BackgroundTasks,
    service: AuthServiceDep,
    refresh_token_cookie: RefreshTokenCookie,
    form_data: Annotated[TokenRefresh | None, Form()] = None,
) -> RefreshTokenResult:
    refresh_token = refresh_token_cookie or (form_data and form_data.refresh_token)

    if not refresh_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token not provided",
            headers={"WWW-Authenticate": "Bearer"},
        )

    result = await service.refresh_tokens(refresh_token)

    set_auth_cookies(response, result.access_token, result.refresh_token)

    background_tasks.add_task(cleanup_expired_tokens_task, result.user.id)

    return result


@router.post(
    path="/logout",
    status_code=status.HTTP_204_NO_CONTENT,
    name="auth:logout",
)
async def logout(
    response: Response,
    service: AuthServiceDep,
    refresh_token_cookie: RefreshTokenCookie,
    form_data: Annotated[TokenRefresh | None, Form()] = None,
) -> None:
    refresh_token = refresh_token_cookie or (form_data and form_data.refresh_token)

    if refresh_token:
        await service.logout(refresh_token)

    clear_auth_cookies(response)


@router.post(
    path="/logout-all",
    status_code=status.HTTP_204_NO_CONTENT,
    name="auth:logout-all",
)
async def logout_all(
    response: Response,
    current_user: CurrentActiveUser,
    service: AuthServiceDep,
) -> None:
    await service.logout_all(current_user.id)
    clear_auth_cookies(response)
