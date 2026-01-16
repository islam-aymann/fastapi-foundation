from uuid import UUID

from sqlalchemy import exists, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.products.models import ProductVariantMedia


class ProductVariantMediaSelector:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, id_: UUID) -> ProductVariantMedia | None:
        stmt = select(ProductVariantMedia).where(ProductVariantMedia.id == id_)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def exists_association(self, variant_id: UUID, media_id: UUID) -> bool:
        stmt = select(
            exists().where(
                ProductVariantMedia.variant_id == variant_id,
                ProductVariantMedia.media_id == media_id,
            )
        )
        result = await self.db.scalar(stmt)
        return bool(result)

    async def get_association(
        self, variant_id: UUID, media_id: UUID
    ) -> ProductVariantMedia | None:
        stmt = select(ProductVariantMedia).where(
            ProductVariantMedia.variant_id == variant_id,
            ProductVariantMedia.media_id == media_id,
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_primary_by_variant_id(
        self, variant_id: UUID
    ) -> ProductVariantMedia | None:
        stmt = select(ProductVariantMedia).where(
            ProductVariantMedia.variant_id == variant_id,
            ProductVariantMedia.is_primary == True,  # noqa: E712
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_all_by_variant_id(
        self, variant_id: UUID
    ) -> list[ProductVariantMedia]:
        stmt = (
            select(ProductVariantMedia)
            .where(ProductVariantMedia.variant_id == variant_id)
            .order_by(ProductVariantMedia.display_order)
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())
