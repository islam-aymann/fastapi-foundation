from uuid import uuid4

from sqlalchemy.ext.asyncio import AsyncSession

from app.products.selectors import ProductVariantSelector
from tests.factories.models import ProductFactory, ProductVariantFactory


async def test_get_by_id(db: AsyncSession) -> None:
    ProductFactory.__async_session__ = db
    ProductVariantFactory.__async_session__ = db

    product = await ProductFactory.create_async()
    variant = await ProductVariantFactory.create_async(product_id=product.id)
    await db.commit()

    selector = ProductVariantSelector(db)

    result = await selector.get_by_id(variant.id)

    assert result is not None
    assert result.id == variant.id


async def test_get_by_id_not_found(db: AsyncSession) -> None:
    selector = ProductVariantSelector(db)

    result = await selector.get_by_id(uuid4())

    assert result is None


async def test_check_sku_exists(db: AsyncSession) -> None:
    ProductFactory.__async_session__ = db
    ProductVariantFactory.__async_session__ = db

    product = await ProductFactory.create_async()
    await ProductVariantFactory.create_async(
        product_id=product.id,
        sku="EXISTING-SKU",
    )
    await db.commit()

    selector = ProductVariantSelector(db)

    exists = await selector.check_sku_exists("EXISTING-SKU")
    not_exists = await selector.check_sku_exists("NON-EXISTENT-SKU")

    assert exists is True
    assert not_exists is False


async def test_check_sku_exists_exclude_current(db: AsyncSession) -> None:
    ProductFactory.__async_session__ = db
    ProductVariantFactory.__async_session__ = db

    product = await ProductFactory.create_async()
    variant = await ProductVariantFactory.create_async(
        product_id=product.id,
        sku="UNIQUE-SKU",
    )
    await db.commit()

    selector = ProductVariantSelector(db)

    exists_without_exclude = await selector.check_sku_exists("UNIQUE-SKU")
    exists_with_exclude = await selector.check_sku_exists(
        "UNIQUE-SKU",
        exclude_id=variant.id,
    )

    assert exists_without_exclude is True
    assert exists_with_exclude is False


async def test_count_by_product_id(db: AsyncSession) -> None:
    ProductFactory.__async_session__ = db
    ProductVariantFactory.__async_session__ = db

    product = await ProductFactory.create_async()
    await ProductVariantFactory.create_async(product_id=product.id)
    await ProductVariantFactory.create_async(product_id=product.id)
    await ProductVariantFactory.create_async(product_id=product.id)
    await db.commit()

    selector = ProductVariantSelector(db)

    count = await selector.count_by_product_id(product.id)

    assert count == 3
