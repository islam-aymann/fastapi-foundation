from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.schemas import UserFullCreate
from app.auth.services import UserService
from app.common.utils import hash_password


async def test_create_user(db: AsyncSession) -> None:
    service = UserService(db)

    user_data = UserFullCreate(
        email="newuser@example.com",
        hashed_password=hash_password("TestPassword123!"),
        phone_number="+201099999999",
        first_name="Jane",
        last_name="Smith",
    )

    user = await service.create(user_data)

    assert user.id is not None
    assert user.email == "newuser@example.com"
    assert user.phone_number == "+201099999999"
    assert user.first_name == "Jane"
    assert user.last_name == "Smith"
    assert user.is_active is True


async def test_create_user_with_minimal_fields(db: AsyncSession) -> None:
    service = UserService(db)

    user_data = UserFullCreate(
        email="minimal@example.com",
        hashed_password=hash_password("TestPassword123!"),
    )

    user = await service.create(user_data)

    assert user.id is not None
    assert user.email == "minimal@example.com"
    assert user.phone_number is None
    assert user.first_name is None
    assert user.last_name is None
    assert user.is_active is True
