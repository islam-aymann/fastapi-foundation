from uuid import uuid4

from sqlalchemy.ext.asyncio import AsyncSession

from app.categories.selectors import CategorySelector
from tests.factories.models import CategoryFactory


async def test_get_by_id(db: AsyncSession) -> None:
    CategoryFactory.__async_session__ = db

    category = await CategoryFactory.create_async(name="Electronics")
    await db.commit()

    selector = CategorySelector(db)

    result = await selector.get_by_id(category.id)

    assert result is not None
    assert result.id == category.id
    assert result.name == "Electronics"


async def test_get_by_id_not_found(db: AsyncSession) -> None:
    selector = CategorySelector(db)

    result = await selector.get_by_id(uuid4())

    assert result is None


async def test_check_name_exists_at_level_root(db: AsyncSession) -> None:
    CategoryFactory.__async_session__ = db

    await CategoryFactory.create_async(name="Electronics")
    await db.commit()

    selector = CategorySelector(db)

    exists = await selector.check_name_exists_at_level("Electronics", None)

    assert exists is True


async def test_check_name_exists_at_level_child(db: AsyncSession) -> None:
    CategoryFactory.__async_session__ = db

    parent = await CategoryFactory.create_async(name="Electronics")
    await CategoryFactory.create_async(name="Computers", parent_id=parent.id)
    await db.commit()

    selector = CategorySelector(db)

    exists = await selector.check_name_exists_at_level("Computers", parent.id)

    assert exists is True


async def test_check_name_exists_at_level_different_parent(db: AsyncSession) -> None:
    CategoryFactory.__async_session__ = db

    parent1 = await CategoryFactory.create_async(name="Electronics")
    parent2 = await CategoryFactory.create_async(name="Clothing")
    await CategoryFactory.create_async(name="Computers", parent_id=parent1.id)
    await db.commit()

    selector = CategorySelector(db)

    exists = await selector.check_name_exists_at_level("Computers", parent2.id)

    assert exists is False


async def test_check_name_exists_at_level_exclude_current(db: AsyncSession) -> None:
    CategoryFactory.__async_session__ = db

    category = await CategoryFactory.create_async(name="Electronics")
    await db.commit()

    selector = CategorySelector(db)

    exists = await selector.check_name_exists_at_level(
        "Electronics",
        None,
        exclude_id=category.id,
    )

    assert exists is False


async def test_get_ancestors_recursive_cte(db: AsyncSession) -> None:
    CategoryFactory.__async_session__ = db

    electronics = await CategoryFactory.create_async(name="Electronics")
    computers = await CategoryFactory.create_async(
        name="Computers",
        parent_id=electronics.id,
    )
    laptops = await CategoryFactory.create_async(
        name="Laptops",
        parent_id=computers.id,
    )
    await db.commit()

    selector = CategorySelector(db)

    ancestors = await selector.get_ancestors(laptops.id)

    assert len(ancestors) == 2
    names = [a.name for a in ancestors]
    assert "Electronics" in names
    assert "Computers" in names


async def test_get_ancestors_root_category(db: AsyncSession) -> None:
    CategoryFactory.__async_session__ = db

    electronics = await CategoryFactory.create_async(name="Electronics")
    await db.commit()

    selector = CategorySelector(db)

    ancestors = await selector.get_ancestors(electronics.id)

    assert len(ancestors) == 0


async def test_has_children(db: AsyncSession) -> None:
    CategoryFactory.__async_session__ = db

    parent = await CategoryFactory.create_async(name="Electronics")
    await CategoryFactory.create_async(name="Computers", parent_id=parent.id)
    await db.commit()

    selector = CategorySelector(db)

    result = await selector.has_children(parent.id)

    assert result is True


async def test_has_children_false(db: AsyncSession) -> None:
    CategoryFactory.__async_session__ = db

    category = await CategoryFactory.create_async(name="Electronics")
    await db.commit()

    selector = CategorySelector(db)

    result = await selector.has_children(category.id)

    assert result is False
