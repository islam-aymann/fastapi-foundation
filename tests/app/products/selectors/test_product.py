from sqlalchemy.ext.asyncio import AsyncSession

from app.common.types import ProductExpandIncludeParams, ProductExpandOption
from app.products.selectors import ProductSelector
from tests.factories.models import ProductFactory, ProductVariantFactory


async def test_get_by_id(db: AsyncSession) -> None:
    ProductFactory.__async_session__ = db
    ProductVariantFactory.__async_session__ = db

    product = await ProductFactory.create_async()
    await ProductVariantFactory.create_async(product_id=product.id)
    await db.commit()

    selector = ProductSelector(db)

    result = await selector.get_by_id(
        product.id,
        params=ProductExpandIncludeParams(expand=[ProductExpandOption.VARIANTS]),
    )

    assert result is not None
    assert result.id == product.id
    assert len(result.variants) >= 1


async def test_get_by_id_not_found(db: AsyncSession) -> None:
    from uuid import uuid4

    selector = ProductSelector(db)

    result = await selector.get_by_id(uuid4())

    assert result is None


async def test_get_by_id_without_expand(db: AsyncSession) -> None:
    ProductFactory.__async_session__ = db
    ProductVariantFactory.__async_session__ = db

    product = await ProductFactory.create_async()
    await ProductVariantFactory.create_async(product_id=product.id)
    await db.commit()

    selector = ProductSelector(db)

    result = await selector.get_by_id(product.id)

    assert result is not None
    assert result.id == product.id


async def test_get_by_id_with_expand(db: AsyncSession) -> None:
    ProductFactory.__async_session__ = db
    ProductVariantFactory.__async_session__ = db

    product = await ProductFactory.create_async()
    variant = await ProductVariantFactory.create_async(product_id=product.id)
    await db.commit()

    selector = ProductSelector(db)

    result = await selector.get_by_id(
        product.id,
        params=ProductExpandIncludeParams(
            expand=[ProductExpandOption.VARIANTS, ProductExpandOption.MEDIA]
        ),
    )

    assert result is not None
    assert result.id == product.id
    assert len(result.variants) == 1
    assert result.variants[0].id == variant.id
