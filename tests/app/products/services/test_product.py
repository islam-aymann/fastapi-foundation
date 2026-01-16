import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.products.schemas import ProductCreate, ProductUpdate
from app.products.services import ProductService
from tests.factories.models import CategoryFactory, ProductFactory


async def test_create_product(db: AsyncSession) -> None:
    service = ProductService(db)

    product_data = ProductCreate(
        name="Test Product",
        description="Test Description",
    )

    product = await service.create(product_data)
    await db.commit()

    assert product.name == "Test Product"
    assert product.slug == "test-product"
    assert len(product.variants) == 0


async def test_create_product_generates_unique_slug(db: AsyncSession) -> None:
    ProductFactory.__async_session__ = db

    await ProductFactory.create_async(
        name="Test Product",
        slug="test-product",
    )
    await db.commit()

    service = ProductService(db)

    product_data = ProductCreate(
        name="Test Product",
        description="Another test product",
    )

    product = await service.create(product_data)
    await db.commit()

    assert product.slug in ["test-product-1", "test-product-2"]
    assert product.slug != "test-product"


async def test_update_product(db: AsyncSession) -> None:
    ProductFactory.__async_session__ = db

    product = await ProductFactory.create_async(
        name="Original Name",
        slug="original-name",
    )

    service = ProductService(db)

    update_data = ProductUpdate(
        name="Updated Name",
        description="Updated Description",
    )

    updated = await service.update(product, update_data)
    await db.commit()

    assert updated.name == "Updated Name"
    assert updated.slug == "updated-name"
    assert updated.description == "Updated Description"


async def test_update_product_name_regenerates_slug(db: AsyncSession) -> None:
    ProductFactory.__async_session__ = db

    product = await ProductFactory.create_async(
        name="Old Name",
        slug="old-name",
    )

    service = ProductService(db)

    update_data = ProductUpdate(
        name="Completely New Name",
    )

    updated = await service.update(product, update_data)
    await db.commit()

    assert updated.name == "Completely New Name"
    assert updated.slug == "completely-new-name"


async def test_delete_product(db: AsyncSession) -> None:
    ProductFactory.__async_session__ = db

    product = await ProductFactory.create_async()
    await db.commit()

    service = ProductService(db)

    await service.delete(product)
    await db.commit()

    result = await service.selector.get_by_id(product.id)
    assert result is None


async def test_create_product_with_non_leaf_category_fails(db: AsyncSession) -> None:
    CategoryFactory.__async_session__ = db

    parent_category = await CategoryFactory.create_async(name="Electronics")
    await CategoryFactory.create_async(name="Laptops", parent_id=parent_category.id)
    await db.commit()

    service = ProductService(db)

    product_data = ProductCreate(
        name="Test Product",
        description="Test Description",
        category_id=parent_category.id,
    )

    with pytest.raises(
        ValueError, match="Products can only be assigned to leaf categories"
    ):
        await service.create(product_data)
        await db.commit()


async def test_update_product_to_non_leaf_category_fails(db: AsyncSession) -> None:
    CategoryFactory.__async_session__ = db
    ProductFactory.__async_session__ = db

    leaf_category = await CategoryFactory.create_async(name="Smartphones")
    parent_category = await CategoryFactory.create_async(name="Electronics")
    await CategoryFactory.create_async(name="Laptops", parent_id=parent_category.id)

    product = await ProductFactory.create_async(
        name="Test Product",
        category_id=leaf_category.id,
    )
    await db.commit()

    service = ProductService(db)

    update_data = ProductUpdate(
        category_id=parent_category.id,
    )

    with pytest.raises(
        ValueError, match="Products can only be assigned to leaf categories"
    ):
        await service.update(product, update_data)
        await db.commit()
