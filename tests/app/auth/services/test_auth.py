from datetime import timedelta

import pytest
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.models import User
from app.auth.schemas import UserRegister
from app.auth.services import AuthService
from app.common.utils import create_refresh_token, hash_token, now
from tests.factories.models import RefreshTokenFactory


async def test_register_creates_user_and_tokens(db: AsyncSession) -> None:
    service = AuthService(db)

    register_data = UserRegister(
        email="newuser@example.com",
        password="TestPassword123!",
        phone_number="+201011111111",
        first_name="John",
        last_name="Doe",
    )
    result = await service.register(register_data)

    assert result.access_token is not None
    assert result.refresh_token is not None
    assert result.token_type == "bearer"
    assert result.user.email == "newuser@example.com"
    assert result.user.phone_number == "+201011111111"
    assert result.user.first_name == "John"
    assert result.user.last_name == "Doe"


async def test_register_duplicate_email_raises(
    db: AsyncSession,
    test_user: User,
) -> None:
    service = AuthService(db)

    register_data = UserRegister(
        email=test_user.email,
        password="TestPassword123!",
    )
    with pytest.raises(HTTPException) as exc_info:
        await service.register(register_data)

    assert exc_info.value.status_code == status.HTTP_400_BAD_REQUEST
    assert "email" in exc_info.value.detail.lower()


async def test_register_duplicate_phone_raises(
    db: AsyncSession,
    test_user: User,
) -> None:
    service = AuthService(db)

    register_data = UserRegister(
        email="different@example.com",
        password="TestPassword123!",
        phone_number=test_user.phone_number,
    )
    with pytest.raises(HTTPException) as exc_info:
        await service.register(register_data)

    assert exc_info.value.status_code == status.HTTP_400_BAD_REQUEST
    assert "phone" in exc_info.value.detail.lower()


async def test_login_with_email_success(
    db: AsyncSession,
    test_user: User,
) -> None:
    service = AuthService(db)

    result = await service.login(
        username=test_user.email,
        password="TestPassword123!",
    )

    assert result.access_token is not None
    assert result.refresh_token is not None
    assert result.user.id == test_user.id


async def test_login_with_phone_success(
    db: AsyncSession,
    test_user: User,
) -> None:
    service = AuthService(db)

    result = await service.login(
        username=test_user.phone_number,
        password="TestPassword123!",
    )

    assert result.access_token is not None
    assert result.refresh_token is not None
    assert result.user.id == test_user.id


async def test_login_invalid_username_format_raises(db: AsyncSession) -> None:
    service = AuthService(db)

    with pytest.raises(HTTPException) as exc_info:
        await service.login(
            username="not-email-or-phone",
            password="TestPassword123!",
        )

    assert exc_info.value.status_code == status.HTTP_401_UNAUTHORIZED


async def test_login_nonexistent_user_raises(db: AsyncSession) -> None:
    service = AuthService(db)

    with pytest.raises(HTTPException) as exc_info:
        await service.login(
            username="nonexistent@example.com",
            password="TestPassword123!",
        )

    assert exc_info.value.status_code == status.HTTP_401_UNAUTHORIZED


async def test_login_wrong_password_raises(
    db: AsyncSession,
    test_user: User,
) -> None:
    service = AuthService(db)

    with pytest.raises(HTTPException) as exc_info:
        await service.login(
            username=test_user.email,
            password="WrongPassword123!",
        )

    assert exc_info.value.status_code == status.HTTP_401_UNAUTHORIZED


async def test_login_inactive_user_raises(
    db: AsyncSession,
    inactive_user: User,
) -> None:
    service = AuthService(db)

    with pytest.raises(HTTPException) as exc_info:
        await service.login(
            username=inactive_user.email,
            password="TestPassword123!",
        )

    assert exc_info.value.status_code == status.HTTP_403_FORBIDDEN
    assert "inactive" in exc_info.value.detail.lower()


async def test_refresh_tokens_success(
    db: AsyncSession,
    test_user: User,
) -> None:
    service = AuthService(db)

    login_result = await service.login(
        username=test_user.email,
        password="TestPassword123!",
    )
    old_refresh_token = login_result.refresh_token

    result = await service.refresh_tokens(old_refresh_token)

    assert result.access_token is not None
    assert result.refresh_token is not None
    assert result.refresh_token != old_refresh_token
    assert result.user.id == test_user.id


async def test_refresh_tokens_invalid_token_raises(db: AsyncSession) -> None:
    service = AuthService(db)

    with pytest.raises(HTTPException) as exc_info:
        await service.refresh_tokens("invalid_token_12345")

    assert exc_info.value.status_code == status.HTTP_401_UNAUTHORIZED
    assert "invalid" in exc_info.value.detail.lower()


async def test_refresh_tokens_expired_token_raises(
    db: AsyncSession,
    test_user: User,
) -> None:
    service = AuthService(db)

    RefreshTokenFactory.__async_session__ = db
    plaintext_token = create_refresh_token()
    token_hash = hash_token(plaintext_token)

    await RefreshTokenFactory.create_async(
        user_id=test_user.id,
        token_hash=token_hash,
        expires_at=now() - timedelta(days=1),
    )
    await db.commit()

    with pytest.raises(HTTPException) as exc_info:
        await service.refresh_tokens(plaintext_token)

    assert exc_info.value.status_code == status.HTTP_401_UNAUTHORIZED
    assert "expired" in exc_info.value.detail.lower()


async def test_logout_deletes_refresh_token(
    db: AsyncSession,
    test_user: User,
) -> None:
    service = AuthService(db)

    login_result = await service.login(
        username=test_user.email,
        password="TestPassword123!",
    )
    refresh_token = login_result.refresh_token

    await service.logout(refresh_token)

    token_hash = hash_token(refresh_token)
    stored_token = await service.refresh_token_selector.get_by_token_hash(token_hash)
    assert stored_token is None


async def test_logout_all_deletes_all_tokens(
    db: AsyncSession,
    test_user: User,
) -> None:
    from sqlalchemy import select

    from app.auth.models import RefreshToken
    from app.common.utils import now

    service = AuthService(db)

    await service.login(username=test_user.email, password="TestPassword123!")
    await service.login(username=test_user.email, password="TestPassword123!")
    await service.login(username=test_user.email, password="TestPassword123!")

    result = await db.execute(
        select(RefreshToken).where(
            RefreshToken.user_id == test_user.id,
            RefreshToken.expires_at > now(),
        )
    )
    tokens_before = list(result.scalars().all())
    assert len(tokens_before) == 3

    await service.logout_all(test_user.id)

    result = await db.execute(
        select(RefreshToken).where(
            RefreshToken.user_id == test_user.id,
            RefreshToken.expires_at > now(),
        )
    )
    tokens_after = list(result.scalars().all())
    assert len(tokens_after) == 0


async def test_cleanup_expired_tokens(
    db: AsyncSession,
    test_user: User,
) -> None:
    from sqlalchemy import select

    from app.auth.models import RefreshToken

    RefreshTokenFactory.__async_session__ = db

    active_token = await RefreshTokenFactory.create_async(
        user_id=test_user.id,
        expires_at=now() + timedelta(days=7),
    )
    await RefreshTokenFactory.create_async(
        user_id=test_user.id,
        expires_at=now() - timedelta(days=1),
    )
    await RefreshTokenFactory.create_async(
        user_id=test_user.id,
        expires_at=now() - timedelta(hours=1),
    )
    await db.commit()

    service = AuthService(db)
    await service.cleanup_expired_tokens(test_user.id)

    result = await db.execute(
        select(RefreshToken).where(
            RefreshToken.user_id == test_user.id,
            RefreshToken.expires_at > now(),
        )
    )
    tokens = list(result.scalars().all())
    assert len(tokens) == 1
    assert tokens[0].id == active_token.id
