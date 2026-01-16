from uuid import UUID

from sqlalchemy import asc, desc, exists, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import noload, selectinload

from app.common.schemas import PaginationParams
from app.common.types import (
    ProductExpandIncludeParams,
    ProductExpandOption,
    ProductIncludeOption,
)
from app.products.models import Product, ProductMedia, ProductVariant
from app.products.schemas import ProductFilterParams, ProductSortParams


class ProductSelector:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def exists_by_id(self, product_id: UUID) -> bool:
        stmt = select(exists().where(Product.id == product_id))
        result = await self.db.scalar(stmt)
        return bool(result)

    async def exists_by_category_id(self, category_id: UUID) -> bool:
        stmt = select(exists().where(Product.category_id == category_id))
        result = await self.db.scalar(stmt)
        return bool(result)

    async def get_by_id(
        self,
        product_id: UUID,
        params: ProductExpandIncludeParams | None = None,
    ) -> Product | None:
        stmt = select(Product).where(Product.id == product_id)
        params = params or ProductExpandIncludeParams()

        for option in ProductExpandOption:
            attr = getattr(Product, option.value, None)
            if attr is None:
                continue

            if option in params.expand:
                stmt = stmt.options(selectinload(attr))
            else:
                stmt = stmt.options(noload(attr))

        result = await self.db.execute(stmt)
        product = result.scalar_one_or_none()

        if product and params.include:
            await self._add_computed_fields(product, params.include)

        return product

    async def _add_computed_fields(
        self,
        product: Product,
        include: list[ProductIncludeOption],
    ) -> None:
        for option in include:
            if option.is_variants_count:
                count = await self.db.scalar(
                    select(func.count(ProductVariant.id)).where(
                        ProductVariant.product_id == product.id
                    )
                )
                product.variants_count = count
            elif option.is_media_count:
                count = await self.db.scalar(
                    select(func.count(ProductMedia.id)).where(
                        ProductMedia.product_id == product.id
                    )
                )
                product.media_count = count

    async def paginate(
        self,
        pagination: PaginationParams,
        filters: ProductFilterParams | None = None,
        sorting: ProductSortParams | None = None,
        expand_include: ProductExpandIncludeParams | None = None,
    ) -> tuple[int, list[Product]]:
        stmt = select(Product)
        expand_include = expand_include or ProductExpandIncludeParams()

        if filters:
            if filters.search:
                stmt = stmt.where(Product.name.ilike(f"%{filters.search}%"))
            if filters.category_id is not None:
                stmt = stmt.where(Product.category_id == filters.category_id)
            if filters.is_active is not None:
                stmt = stmt.where(Product.is_active == filters.is_active)

        count_stmt = select(func.count()).select_from(Product)
        if filters:
            if filters.search:
                count_stmt = count_stmt.where(Product.name.ilike(f"%{filters.search}%"))
            if filters.category_id is not None:
                count_stmt = count_stmt.where(
                    Product.category_id == filters.category_id
                )
            if filters.is_active is not None:
                count_stmt = count_stmt.where(Product.is_active == filters.is_active)

        for option in ProductExpandOption:
            attr = getattr(Product, option.value, None)
            if attr is None:
                continue

            if option in expand_include.expand:
                stmt = stmt.options(selectinload(attr))
            else:
                stmt = stmt.options(noload(attr))

        if sorting:
            sort_column = getattr(Product, sorting.sort_by.value)
            if sorting.sort_order.is_desc:
                stmt = stmt.order_by(desc(sort_column))
            else:
                stmt = stmt.order_by(asc(sort_column))

        stmt = stmt.limit(pagination.limit).offset(pagination.offset)

        result = await self.db.execute(stmt)
        items = list(result.scalars().all())

        if items and expand_include.include:
            for product in items:
                await self._add_computed_fields(product, expand_include.include)

        total_result = await self.db.execute(count_stmt)
        total = total_result.scalar_one()

        return total, items
