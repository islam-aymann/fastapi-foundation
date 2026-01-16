from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from tenacity import retry, retry_if_exception_type, stop_after_attempt

from app.categories.selectors import CategorySelector
from app.common.services import SlugService
from app.products.models import Product
from app.products.schemas import ProductCreate, ProductUpdate
from app.products.selectors import ProductSelector, ProductVariantSelector


class ProductService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.selector = ProductSelector(db)
        self.variant_selector = ProductVariantSelector(db)
        self.category_selector = CategorySelector(db)
        self.slug_service = SlugService(db)

    @retry(
        stop=stop_after_attempt(3),
        retry=retry_if_exception_type(IntegrityError),
        reraise=True,
    )
    async def create(self, data: ProductCreate) -> Product:
        if data.category_id is not None and not await self.category_selector.is_leaf(
            data.category_id
        ):
            msg = (
                "Products can only be assigned to leaf categories "
                "(categories without children)"
            )
            raise ValueError(msg)

        slug = await self.slug_service.generate_unique_slug(data.name, Product)
        product = Product(**data.model_dump_for_db(), slug=slug)

        self.db.add(product)
        await self.db.flush()
        await self.db.refresh(product)

        return await self.selector.get_by_id(product.id) or product

    @retry(
        stop=stop_after_attempt(3),
        retry=retry_if_exception_type(IntegrityError),
        reraise=True,
    )
    async def update(self, product: Product, data: ProductUpdate) -> Product:
        if (
            data.category_id is not None
            and data.category_id != product.category_id
            and not await self.category_selector.is_leaf(data.category_id)
        ):
            msg = (
                "Products can only be assigned to leaf categories "
                "(categories without children)"
            )
            raise ValueError(msg)

        if data.name is not None and data.name != product.name:
            slug = await self.slug_service.generate_unique_slug(
                data.name,
                Product,
                exclude_id=product.id,
            )
            product.slug = slug

        update_data = data.model_dump_for_schema()
        for key, value in update_data.items():
            setattr(product, key, value)

        await self.db.flush()
        return product

    async def delete(self, product: Product) -> None:
        await self.db.delete(product)
        await self.db.flush()
