from pydantic import EmailStr
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import User
from app.selectors import UserSelector


class UserService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.selector = UserSelector(db)

    async def create(
        self,
        email: EmailStr | str,
        hashed_password: str,
        phone_number: str | None = None,
        first_name: str | None = None,
        last_name: str | None = None,
    ) -> User:
        user = User(
            email=email,
            phone_number=phone_number,
            hashed_password=hashed_password,
            first_name=first_name,
            last_name=last_name,
        )

        self.db.add(user)
        await self.db.flush()
        await self.db.refresh(user)

        return user
