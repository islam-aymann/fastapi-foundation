from uuid import UUID

from sqlalchemy import Integer, cast, exists, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.common.database import UUIDSlugMixin
from app.common.utils import slugify_text


class SlugService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def generate_unique_slug(
        self,
        base_text: str,
        model: type[UUIDSlugMixin],
        exclude_id: UUID | None = None,
    ) -> str:
        base_slug = slugify_text(base_text)

        stmt = exists().where(model.slug == base_slug)
        if exclude_id is not None:
            stmt = stmt.where(model.id != exclude_id)

        base_exists = await self.db.scalar(select(stmt))

        if not base_exists:
            return base_slug

        stmt = select(
            func.coalesce(
                func.max(
                    cast(func.substring(model.slug, f"{base_slug}-(\\d+)"), Integer)
                ),
                0,
            )
        ).where(model.slug.regexp_match(f"^{base_slug}-\\d+$"))

        if exclude_id is not None:
            stmt = stmt.where(model.id != exclude_id)

        max_num = await self.db.scalar(stmt)
        return f"{base_slug}-{max_num + 1}"
