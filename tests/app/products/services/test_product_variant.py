from decimal import Decimal

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.products.schemas import ProductVariantCreate, ProductVariantUpdate
from app.products.services import ProductVariantService
from tests.factories.models import ProductFactory, ProductVariantFactory


async def test_create_variant(db: AsyncSession) -> None:
    ProductFactory.__async_session__ = db

    product = await ProductFactory.create_async()
    await db.commit()

    service = ProductVariantService(db)

    variant_data = ProductVariantCreate(
        product_id=product.id,
        name="Test Variant",
        sku="TEST-SKU-123",
        price=Decimal("299.99"),
        stock_quantity=15,
    )

    variant = await service.create(variant_data)
    await db.commit()

    assert variant.name == "Test Variant"
    assert variant.sku == "TEST-SKU-123"
    assert variant.price == Decimal("299.99")
    assert variant.stock_quantity == 15


async def test_create_variant_duplicate_sku_raises_error(db: AsyncSession) -> None:
    ProductFactory.__async_session__ = db
    ProductVariantFactory.__async_session__ = db

    product = await ProductFactory.create_async()
    await ProductVariantFactory.create_async(
        product_id=product.id,
        sku="EXISTING-SKU",
    )
    await db.commit()

    service = ProductVariantService(db)

    variant_data = ProductVariantCreate(
        product_id=product.id,
        name="New Variant",
        sku="EXISTING-SKU",
        price=Decimal("99.99"),
        stock_quantity=10,
    )

    with pytest.raises(ValueError, match="SKU"):
        await service.create(variant_data)


async def test_update_variant(db: AsyncSession) -> None:
    ProductFactory.__async_session__ = db
    ProductVariantFactory.__async_session__ = db

    product = await ProductFactory.create_async()
    variant = await ProductVariantFactory.create_async(
        product_id=product.id,
        sku="OLD-SKU",
        price=Decimal("99.99"),
        stock_quantity=10,
    )

    service = ProductVariantService(db)

    update_data = ProductVariantUpdate(
        sku="NEW-SKU",
        price=Decimal("149.99"),
        stock_quantity=20,
    )

    updated = await service.update(variant, update_data)
    await db.commit()

    assert updated.sku == "NEW-SKU"
    assert updated.price == Decimal("149.99")
    assert updated.stock_quantity == 20


async def test_update_variant_duplicate_sku_raises_error(db: AsyncSession) -> None:
    ProductFactory.__async_session__ = db
    ProductVariantFactory.__async_session__ = db

    product = await ProductFactory.create_async()
    await ProductVariantFactory.create_async(
        product_id=product.id,
        sku="EXISTING-SKU",
    )
    variant2 = await ProductVariantFactory.create_async(
        product_id=product.id,
        sku="OTHER-SKU",
    )
    await db.commit()

    service = ProductVariantService(db)

    update_data = ProductVariantUpdate(
        sku="EXISTING-SKU",
    )

    with pytest.raises(ValueError, match="SKU"):
        await service.update(variant2, update_data)


async def test_delete_variant(db: AsyncSession) -> None:
    ProductFactory.__async_session__ = db
    ProductVariantFactory.__async_session__ = db

    product = await ProductFactory.create_async()
    variant1 = await ProductVariantFactory.create_async(product_id=product.id)
    await ProductVariantFactory.create_async(product_id=product.id)
    await db.commit()

    service = ProductVariantService(db)

    await service.delete(variant1)
    await db.commit()

    result = await service.selector.get_by_id(variant1.id)
    assert result is None


async def test_delete_last_variant_raises_error(db: AsyncSession) -> None:
    ProductFactory.__async_session__ = db
    ProductVariantFactory.__async_session__ = db

    product = await ProductFactory.create_async()
    variant = await ProductVariantFactory.create_async(product_id=product.id)
    await db.commit()

    service = ProductVariantService(db)

    with pytest.raises(ValueError, match="last"):
        await service.delete(variant)
