from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.models import User
from app.auth.selectors import RefreshTokenSelector
from tests.factories.models import RefreshTokenFactory


async def test_get_refresh_token_by_id(
    db: AsyncSession,
    test_user: User,
) -> None:
    RefreshTokenFactory.__async_session__ = db
    token = await RefreshTokenFactory.create_async(user_id=test_user.id)
    await db.commit()

    selector = RefreshTokenSelector(db)
    result = await selector.get_by_id(token.id)

    assert result is not None
    assert result.id == token.id
    assert result.user_id == test_user.id


async def test_get_refresh_token_by_token_hash(
    db: AsyncSession,
    test_user: User,
) -> None:
    RefreshTokenFactory.__async_session__ = db
    token = await RefreshTokenFactory.create_async(
        user_id=test_user.id,
        token_hash="test_hash_12345",
    )
    await db.commit()

    selector = RefreshTokenSelector(db)
    result = await selector.get_by_token_hash("test_hash_12345")

    assert result is not None
    assert result.id == token.id
    assert result.token_hash == "test_hash_12345"


async def test_get_refresh_token_by_id_not_found(db: AsyncSession) -> None:
    from uuid import uuid4

    selector = RefreshTokenSelector(db)
    result = await selector.get_by_id(uuid4())

    assert result is None


async def test_get_refresh_token_by_token_hash_not_found(db: AsyncSession) -> None:
    selector = RefreshTokenSelector(db)
    result = await selector.get_by_token_hash("nonexistent_hash")

    assert result is None
