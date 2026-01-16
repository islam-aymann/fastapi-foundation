import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.categories.schemas import CategoryCreate, CategoryUpdate
from app.categories.services import CategoryService
from tests.factories.models import CategoryFactory, ProductFactory


async def test_create_category(db: AsyncSession) -> None:
    service = CategoryService(db)

    category_data = CategoryCreate(
        name="Electronics",
        description="Electronic devices",
    )

    category = await service.create(category_data)
    await db.commit()

    assert category.name == "Electronics"
    assert category.slug == "electronics"
    assert category.parent_id is None


async def test_create_category_with_parent(db: AsyncSession) -> None:
    CategoryFactory.__async_session__ = db

    parent = await CategoryFactory.create_async(name="Electronics")
    await db.commit()

    service = CategoryService(db)

    category_data = CategoryCreate(
        name="Computers",
        description="Desktop and laptop computers",
        parent_id=parent.id,
    )

    category = await service.create(category_data)
    await db.commit()

    assert category.name == "Computers"
    assert category.parent_id == parent.id


async def test_create_category_generates_unique_slug(db: AsyncSession) -> None:
    CategoryFactory.__async_session__ = db

    await CategoryFactory.create_async(
        name="Electronics",
        slug="electronics",
    )
    await db.commit()

    service = CategoryService(db)

    category_data = CategoryCreate(
        name="Electronics",
        description="Another electronics category",
        parent_id=None,
    )

    with pytest.raises(ValueError, match="already exists"):
        await service.create(category_data)
        await db.commit()


async def test_update_category(db: AsyncSession) -> None:
    CategoryFactory.__async_session__ = db

    category = await CategoryFactory.create_async(
        name="Electronics",
        slug="electronics",
    )
    await db.commit()

    service = CategoryService(db)

    update_data = CategoryUpdate(
        name="Electronics & Gadgets",
        description="Updated description",
    )

    updated = await service.update(category, update_data)
    await db.commit()

    assert updated.name == "Electronics & Gadgets"
    assert updated.slug == "electronics-gadgets"


async def test_update_category_move_to_new_parent(db: AsyncSession) -> None:
    CategoryFactory.__async_session__ = db

    parent1 = await CategoryFactory.create_async(name="Tech")
    parent2 = await CategoryFactory.create_async(name="Electronics")
    child = await CategoryFactory.create_async(name="Computers", parent_id=parent1.id)
    await db.commit()

    service = CategoryService(db)

    update_data = CategoryUpdate(
        parent_id=parent2.id,
    )

    updated = await service.update(child, update_data)
    await db.commit()

    assert updated.parent_id == parent2.id


async def test_update_category_prevents_circular_reference(db: AsyncSession) -> None:
    CategoryFactory.__async_session__ = db

    category_a = await CategoryFactory.create_async(name="A")
    category_b = await CategoryFactory.create_async(name="B", parent_id=category_a.id)
    category_c = await CategoryFactory.create_async(name="C", parent_id=category_b.id)
    await db.commit()

    service = CategoryService(db)

    update_data = CategoryUpdate(
        parent_id=category_c.id,
    )

    with pytest.raises(ValueError, match="circular"):
        await service.update(category_a, update_data)
        await db.commit()


async def test_delete_category_without_children(db: AsyncSession) -> None:
    CategoryFactory.__async_session__ = db

    category = await CategoryFactory.create_async()
    await db.commit()

    service = CategoryService(db)

    await service.delete(category)
    await db.commit()

    result = await service.selector.get_by_id(category.id)
    assert result is None


async def test_delete_category_with_children_fails(db: AsyncSession) -> None:
    CategoryFactory.__async_session__ = db

    parent = await CategoryFactory.create_async(name="Electronics")
    await CategoryFactory.create_async(name="Computers", parent_id=parent.id)
    await db.commit()

    service = CategoryService(db)

    with pytest.raises(ValueError, match="children"):
        await service.delete(parent)
        await db.commit()


async def test_create_child_category_under_category_with_products_fails(
    db: AsyncSession,
) -> None:
    CategoryFactory.__async_session__ = db
    ProductFactory.__async_session__ = db

    parent = await CategoryFactory.create_async(name="Electronics")
    await ProductFactory.create_async(name="Smartphone", category_id=parent.id)
    await db.commit()

    service = CategoryService(db)

    category_data = CategoryCreate(
        name="Laptops",
        parent_id=parent.id,
    )

    with pytest.raises(
        ValueError, match="Cannot add children to a category that has products assigned"
    ):
        await service.create(category_data)
        await db.commit()


async def test_move_category_to_parent_with_products_fails(db: AsyncSession) -> None:
    CategoryFactory.__async_session__ = db
    ProductFactory.__async_session__ = db

    parent1 = await CategoryFactory.create_async(name="Electronics")
    parent2 = await CategoryFactory.create_async(name="Books")
    child = await CategoryFactory.create_async(name="Laptops", parent_id=parent1.id)
    await ProductFactory.create_async(name="Novel", category_id=parent2.id)
    await db.commit()

    service = CategoryService(db)

    update_data = CategoryUpdate(
        parent_id=parent2.id,
    )

    with pytest.raises(
        ValueError, match="Cannot move category to a parent that has products assigned"
    ):
        await service.update(child, update_data)
        await db.commit()
