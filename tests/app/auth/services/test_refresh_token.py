from datetime import timedelta
from uuid import uuid4

from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.models import User
from app.auth.schemas import RefreshTokenFullCreate
from app.auth.services import RefreshTokenService
from app.common.utils import get_refresh_token_expires_at, now
from tests.factories.models import RefreshTokenFactory


async def test_create_refresh_token(
    db: AsyncSession,
    test_user: User,
) -> None:
    service = RefreshTokenService(db)

    token_data = RefreshTokenFullCreate(
        user_id=test_user.id,
        token_hash="test_hash_12345",
        expires_at=get_refresh_token_expires_at(),
    )

    token = await service.create(token_data)

    assert token.id is not None
    assert token.user_id == test_user.id
    assert token.token_hash == "test_hash_12345"
    assert token.expires_at > now()


async def test_delete_refresh_token_by_id(
    db: AsyncSession,
    test_user: User,
) -> None:
    RefreshTokenFactory.__async_session__ = db
    token = await RefreshTokenFactory.create_async(user_id=test_user.id)
    await db.commit()

    service = RefreshTokenService(db)
    await service.delete(token.id)
    await db.commit()

    result = await service.selector.get_by_id(token.id)
    assert result is None


async def test_delete_nonexistent_token_by_id_does_nothing(
    db: AsyncSession,
) -> None:
    service = RefreshTokenService(db)
    await service.delete(uuid4())


async def test_delete_refresh_token_by_hash(
    db: AsyncSession,
    test_user: User,
) -> None:
    RefreshTokenFactory.__async_session__ = db
    await RefreshTokenFactory.create_async(
        user_id=test_user.id,
        token_hash="specific_hash_12345",
    )
    await db.commit()

    service = RefreshTokenService(db)
    await service.delete_by_token_hash("specific_hash_12345")
    await db.commit()

    result = await service.selector.get_by_token_hash("specific_hash_12345")
    assert result is None


async def test_delete_nonexistent_token_by_hash_does_nothing(
    db: AsyncSession,
) -> None:
    service = RefreshTokenService(db)
    await service.delete_by_token_hash("nonexistent_hash")


async def test_delete_all_for_user(
    db: AsyncSession,
    test_user: User,
) -> None:
    from sqlalchemy import select

    from app.auth.models import RefreshToken

    RefreshTokenFactory.__async_session__ = db

    await RefreshTokenFactory.create_async(user_id=test_user.id)
    await RefreshTokenFactory.create_async(user_id=test_user.id)
    await RefreshTokenFactory.create_async(user_id=test_user.id)
    await db.commit()

    service = RefreshTokenService(db)
    await service.delete_all_for_user(test_user.id)
    await db.commit()

    result = await db.execute(
        select(RefreshToken).where(
            RefreshToken.user_id == test_user.id,
            RefreshToken.expires_at > now(),
        )
    )
    tokens = list(result.scalars().all())
    assert len(tokens) == 0


async def test_cleanup_expired_tokens_removes_only_expired(
    db: AsyncSession,
    test_user: User,
) -> None:
    from sqlalchemy import select

    from app.auth.models import RefreshToken

    RefreshTokenFactory.__async_session__ = db

    active_token1 = await RefreshTokenFactory.create_async(
        user_id=test_user.id,
        expires_at=now() + timedelta(days=7),
    )
    active_token2 = await RefreshTokenFactory.create_async(
        user_id=test_user.id,
        expires_at=now() + timedelta(hours=1),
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

    service = RefreshTokenService(db)
    await service.cleanup_expired_tokens(test_user.id)
    await db.commit()

    result = await db.execute(
        select(RefreshToken).where(
            RefreshToken.user_id == test_user.id,
            RefreshToken.expires_at > now(),
        )
    )
    active_tokens = list(result.scalars().all())
    assert len(active_tokens) == 2
    assert active_token1.id in [t.id for t in active_tokens]
    assert active_token2.id in [t.id for t in active_tokens]
