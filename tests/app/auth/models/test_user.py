from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.models import User
from tests.factories import UserFactory


async def test_user_name_property_with_both_names(
    db: AsyncSession,
    test_user: User,
) -> None:
    assert test_user.name == f"{test_user.first_name} {test_user.last_name}"


async def test_user_name_property_with_first_name_only(db: AsyncSession) -> None:
    UserFactory.__async_session__ = db
    user = await UserFactory.create_async(
        first_name="John",
        last_name=None,
    )
    await db.commit()

    assert user.name == "John"


async def test_user_name_property_with_last_name_only(db: AsyncSession) -> None:
    UserFactory.__async_session__ = db
    user = await UserFactory.create_async(
        first_name=None,
        last_name="Doe",
    )
    await db.commit()

    assert user.name == "Doe"


async def test_user_name_property_with_no_names(db: AsyncSession) -> None:
    UserFactory.__async_session__ = db
    user = await UserFactory.create_async(
        first_name=None,
        last_name=None,
    )
    await db.commit()

    assert user.name == ""


async def test_user_repr(db: AsyncSession, test_user: User) -> None:
    user_repr = repr(test_user)

    assert "User(" in user_repr
    assert f"id={test_user.id}" in user_repr
