from uuid import UUID

from sqlalchemy import exists, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.products.models import ProductMedia
from app.products.schemas import ProductMediaFilterParams


class ProductMediaSelector:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def exists_by_id(self, media_id: UUID) -> bool:
        stmt = select(exists().where(ProductMedia.id == media_id))
        result = await self.db.scalar(stmt)
        return bool(result)

    async def get_by_id(self, media_id: UUID) -> ProductMedia | None:
        stmt = select(ProductMedia).where(ProductMedia.id == media_id)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_id_and_product_id(
        self, media_id: UUID, product_id: UUID
    ) -> ProductMedia | None:
        stmt = select(ProductMedia).where(
            ProductMedia.id == media_id,
            ProductMedia.product_id == product_id,
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_featured_by_product_id(self, product_id: UUID) -> ProductMedia | None:
        stmt = select(ProductMedia).where(
            ProductMedia.product_id == product_id,
            ProductMedia.is_featured == True,  # noqa: E712
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def list_by_filters(
        self, filters: ProductMediaFilterParams
    ) -> tuple[int, list[ProductMedia]]:
        stmt = select(ProductMedia)
        count_stmt = select(func.count(ProductMedia.id))

        if filters.product_id:
            stmt = stmt.where(ProductMedia.product_id == filters.product_id)
            count_stmt = count_stmt.where(ProductMedia.product_id == filters.product_id)

        result = await self.db.execute(stmt)
        items = list(result.scalars().all())

        total_result = await self.db.execute(count_stmt)
        total = total_result.scalar_one()

        return total, items
