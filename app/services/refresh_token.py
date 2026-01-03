from datetime import datetime
from uuid import UUID

from sqlalchemy import delete
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import RefreshToken
from app.selectors import RefreshTokenSelector
from app.utils import now


class RefreshTokenService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.selector = RefreshTokenSelector(db)

    async def create(
        self,
        user_id: UUID,
        token_hash: str,
        expires_at: datetime,
    ) -> RefreshToken:
        refresh_token = RefreshToken(
            user_id=user_id,
            token_hash=token_hash,
            expires_at=expires_at,
        )

        self.db.add(refresh_token)
        await self.db.flush()
        await self.db.refresh(refresh_token)

        return refresh_token

    async def delete(self, token_id: UUID) -> None:
        token = await self.selector.get_by_id(token_id)

        if token:
            await self.db.delete(token)
            await self.db.flush()

    async def delete_by_token_hash(self, token_hash: str) -> None:
        token = await self.selector.get_by_token_hash(token_hash)

        if token:
            await self.db.delete(token)
            await self.db.flush()

    async def delete_all_for_user(self, user_id: UUID) -> None:
        await self.db.execute(
            delete(RefreshToken).where(RefreshToken.user_id == user_id)
        )
        await self.db.flush()

    async def cleanup_expired_tokens(self, user_id: UUID) -> None:
        await self.db.execute(
            delete(RefreshToken).where(
                RefreshToken.user_id == user_id,
                RefreshToken.expires_at < now(),
            )
        )
        await self.db.flush()
