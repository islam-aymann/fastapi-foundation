from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.models import User
from app.auth.selectors import UserSelector


async def test_get_user_by_id(db: AsyncSession, test_user: User) -> None:
    selector = UserSelector(db)

    user = await selector.get_by_id(test_user.id)

    assert user is not None
    assert user.id == test_user.id
    assert user.email == test_user.email


async def test_get_user_by_email(db: AsyncSession, test_user: User) -> None:
    selector = UserSelector(db)

    user = await selector.get_by_email(test_user.email)

    assert user is not None
    assert user.id == test_user.id
    assert user.email == test_user.email


async def test_get_user_by_phone_number(db: AsyncSession, test_user: User) -> None:
    selector = UserSelector(db)

    user = await selector.get_by_phone_number(test_user.phone_number)

    assert user is not None
    assert user.id == test_user.id
    assert user.phone_number == test_user.phone_number


async def test_get_user_by_id_not_found(db: AsyncSession) -> None:
    from uuid import uuid4

    selector = UserSelector(db)

    user = await selector.get_by_id(uuid4())

    assert user is None


async def test_get_user_by_email_not_found(db: AsyncSession) -> None:
    selector = UserSelector(db)

    user = await selector.get_by_email("nonexistent@example.com")

    assert user is None
