from uuid import UUID

from app.auth.services import AuthService
from app.common.database import SessionLocal


async def cleanup_expired_tokens_task(user_id: UUID) -> None:
    async with SessionLocal() as session:
        try:
            service = AuthService(session)
            await service.cleanup_expired_tokens(user_id)
            await session.commit()
        except Exception:
            await session.rollback()
            raise
