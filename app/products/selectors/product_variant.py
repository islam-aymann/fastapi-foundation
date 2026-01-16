from uuid import UUID

from sqlalchemy import asc, desc, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.common.schemas import PaginationParams
from app.products.models import ProductVariant
from app.products.schemas import ProductVariantFilterParams, ProductVariantSortParams


class ProductVariantSelector:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, variant_id: UUID) -> ProductVariant | None:
        stmt = select(ProductVariant).where(ProductVariant.id == variant_id)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_id_and_product_id(
        self,
        variant_id: UUID,
        product_id: UUID,
    ) -> ProductVariant | None:
        stmt = select(ProductVariant).where(
            ProductVariant.id == variant_id,
            ProductVariant.product_id == product_id,
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def check_sku_exists(
        self,
        sku: str,
        exclude_id: UUID | None = None,
    ) -> bool:
        stmt = select(ProductVariant.id).where(ProductVariant.sku == sku)

        if exclude_id:
            stmt = stmt.where(ProductVariant.id != exclude_id)

        result = await self.db.execute(stmt)
        return result.scalar_one_or_none() is not None

    async def paginate(
        self,
        pagination: PaginationParams,
        filters: ProductVariantFilterParams,
        sorting: ProductVariantSortParams | None = None,
    ) -> tuple[int, list[ProductVariant]]:
        stmt = select(ProductVariant)
        count_stmt = select(func.count(ProductVariant.id))

        if filters.product_id:
            stmt = stmt.where(ProductVariant.product_id == filters.product_id)
            count_stmt = count_stmt.where(
                ProductVariant.product_id == filters.product_id
            )

        if sorting:
            sort_column = getattr(ProductVariant, sorting.sort_by.value)
            if sorting.sort_order.is_desc:
                stmt = stmt.order_by(desc(sort_column))
            else:
                stmt = stmt.order_by(asc(sort_column))

        stmt = stmt.limit(pagination.limit).offset(pagination.offset)

        result = await self.db.execute(stmt)
        items = list(result.scalars().all())

        total_result = await self.db.execute(count_stmt)
        total = total_result.scalar_one()

        return total, items

    async def count_by_product_id(self, product_id: UUID) -> int:
        stmt = select(func.count()).where(ProductVariant.product_id == product_id)
        result = await self.db.execute(stmt)
        return result.scalar_one()
