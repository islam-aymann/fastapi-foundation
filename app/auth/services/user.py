from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.models import User
from app.auth.schemas import UserFullCreate
from app.auth.selectors import UserSelector


class UserService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.selector = UserSelector(db)

    async def create(self, data: UserFullCreate) -> User:
        user = User(**data.model_dump_for_db())

        self.db.add(user)
        await self.db.flush()
        await self.db.refresh(user)

        return user
