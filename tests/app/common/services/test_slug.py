import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.common.services import SlugService
from app.products.models import Product


@pytest.mark.asyncio
async def test_generate_unique_slug_no_conflict(db: AsyncSession) -> None:
    service = SlugService(db)
    slug = await service.generate_unique_slug("MacBook Pro", Product)
    assert slug == "macbook-pro"


@pytest.mark.asyncio
async def test_generate_unique_slug_with_conflict(db: AsyncSession) -> None:
    service = SlugService(db)
    product1 = Product(name="MacBook Pro", slug="macbook-pro")
    db.add(product1)
    await db.flush()

    slug = await service.generate_unique_slug("MacBook Pro", Product)
    assert slug == "macbook-pro-1"


@pytest.mark.asyncio
async def test_generate_unique_slug_with_multiple_conflicts(db: AsyncSession) -> None:
    service = SlugService(db)
    product1 = Product(name="MacBook Pro", slug="macbook-pro")
    product2 = Product(name="MacBook Pro", slug="macbook-pro-1")
    product3 = Product(name="MacBook Pro", slug="macbook-pro-2")
    db.add_all([product1, product2, product3])
    await db.flush()

    slug = await service.generate_unique_slug("MacBook Pro", Product)
    assert slug == "macbook-pro-3"


@pytest.mark.asyncio
async def test_generate_unique_slug_exclude_current(db: AsyncSession) -> None:
    service = SlugService(db)
    product1 = Product(name="MacBook Pro", slug="macbook-pro")
    db.add(product1)
    await db.flush()
    await db.refresh(product1)

    slug = await service.generate_unique_slug(
        "MacBook Pro", Product, exclude_id=product1.id
    )
    assert slug == "macbook-pro"


@pytest.mark.asyncio
async def test_generate_unique_slug_unicode_handling(db: AsyncSession) -> None:
    service = SlugService(db)
    slug = await service.generate_unique_slug("Café Münchën", Product)
    assert slug == "café-münchën"


@pytest.mark.asyncio
async def test_generate_unique_slug_special_characters(db: AsyncSession) -> None:
    service = SlugService(db)
    slug = await service.generate_unique_slug("Product @ $299.99!", Product)
    assert slug == "product-299-99"


@pytest.mark.asyncio
async def test_generate_unique_slug_arabic_with_conflict(db: AsyncSession) -> None:
    service = SlugService(db)
    product1 = Product(name="منتج رائع", slug="منتج-رائع")
    db.add(product1)
    await db.flush()

    slug = await service.generate_unique_slug("منتج رائع", Product)
    assert slug == "منتج-رائع-1"


@pytest.mark.asyncio
async def test_generate_unique_slug_with_gaps(db: AsyncSession) -> None:
    service = SlugService(db)
    product1 = Product(name="MacBook Pro", slug="macbook-pro")
    product2 = Product(name="MacBook Pro", slug="macbook-pro-5")
    product3 = Product(name="MacBook Pro", slug="macbook-pro-10")
    db.add_all([product1, product2, product3])
    await db.flush()

    slug = await service.generate_unique_slug("MacBook Pro", Product)
    assert slug == "macbook-pro-11"
