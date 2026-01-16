from uuid import UUID

from fastapi import HTTPException, status
from pydantic import ValidationError
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.models import User
from app.auth.schemas import RefreshTokenFullCreate, UserFullCreate, UserRegister
from app.auth.selectors import RefreshTokenSelector, UserSelector
from app.auth.services.refresh_token import RefreshTokenService
from app.auth.services.user import UserService
from app.common.types import RefreshTokenResult
from app.common.utils import (
    EMAIL_ADAPTER,
    PHONE_ADAPTER,
    create_access_token,
    create_refresh_token,
    get_refresh_token_expires_at,
    hash_password,
    hash_token,
    now,
    verify_password,
)


class AuthService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.user_selector = UserSelector(db)
        self.user_service = UserService(db)
        self.refresh_token_selector = RefreshTokenSelector(db)
        self.refresh_token_service = RefreshTokenService(db)

    async def register(self, data: UserRegister) -> RefreshTokenResult:
        existing_user = await self.user_selector.get_by_email(data.email)
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered",
            )

        if data.phone_number:
            existing_phone = await self.user_selector.get_by_phone_number(
                data.phone_number
            )
            if existing_phone:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Phone number already registered",
                )

        hashed_password = hash_password(data.password)
        user_data = UserFullCreate(
            **data.model_dump_for_schema(exclude={"password"}),
            hashed_password=hashed_password,
        )
        user = await self.user_service.create(user_data)

        return await self._create_token_pair_for_user(user)

    async def login(self, username: str, password: str) -> RefreshTokenResult:
        user = None
        validated = False

        try:
            email = EMAIL_ADAPTER.validate_python(username)
            user = await self.user_selector.get_by_email(email)
            validated = True
        except ValidationError:
            pass

        if not validated:
            try:
                phone = PHONE_ADAPTER.validate_python(username)
                user = await self.user_selector.get_by_phone_number(phone)
                validated = True
            except ValidationError:
                pass

        if not validated:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid credentials",
                headers={"WWW-Authenticate": "Bearer"},
            )

        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid credentials",
                headers={"WWW-Authenticate": "Bearer"},
            )

        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Account is inactive",
            )

        if not verify_password(password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid credentials",
                headers={"WWW-Authenticate": "Bearer"},
            )

        return await self._create_token_pair_for_user(user)

    async def refresh_tokens(self, refresh_token: str) -> RefreshTokenResult:
        refresh_token_hashed = hash_token(refresh_token)
        stored_token = await self.refresh_token_selector.get_by_token_hash(
            refresh_token_hashed
        )

        if not stored_token:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid refresh token",
                headers={"WWW-Authenticate": "Bearer"},
            )

        if stored_token.expires_at < now():
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Refresh token has expired",
                headers={"WWW-Authenticate": "Bearer"},
            )

        await self.refresh_token_service.delete(stored_token.id)

        user = await self.user_selector.get_by_id(stored_token.user_id)

        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found",
                headers={"WWW-Authenticate": "Bearer"},
            )

        return await self._create_token_pair_for_user(user)

    async def logout(self, refresh_token: str) -> None:
        refresh_token_hashed = hash_token(refresh_token)
        await self.refresh_token_service.delete_by_token_hash(refresh_token_hashed)

    async def logout_all(self, user_id: UUID) -> None:
        await self.refresh_token_service.delete_all_for_user(user_id)

    async def cleanup_expired_tokens(self, user_id: UUID) -> None:
        await self.refresh_token_service.cleanup_expired_tokens(user_id)

    async def _create_token_pair_for_user(self, user: User) -> RefreshTokenResult:
        access_token = create_access_token(user_id=user.id)
        refresh_token = create_refresh_token()
        refresh_token_hashed = hash_token(refresh_token)
        expires_at = get_refresh_token_expires_at()

        token_data = RefreshTokenFullCreate(
            user_id=user.id,
            token_hash=refresh_token_hashed,
            expires_at=expires_at,
        )
        await self.refresh_token_service.create(token_data)

        return RefreshTokenResult(
            access_token=access_token,
            refresh_token=refresh_token,
            token_type="bearer",
            user=user,
        )
