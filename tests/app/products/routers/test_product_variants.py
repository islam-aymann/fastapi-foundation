from decimal import Decimal
from uuid import uuid4

from fastapi import FastAPI, status
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from tests.factories.models import ProductFactory, ProductVariantFactory


async def test_create_variant(
    client: AsyncClient,
    app: FastAPI,
    db: AsyncSession,
) -> None:
    ProductFactory.__async_session__ = db

    product = await ProductFactory.create_async()
    await db.commit()

    url = app.url_path_for("v1:product_variants:create")

    variant_data = {
        "productId": str(product.id),
        "name": "Standard",
        "sku": "TEST-SKU-001",
        "price": 99.99,
        "stockQuantity": 10,
    }

    response = await client.post(url, json=variant_data)

    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert data["sku"] == "TEST-SKU-001"
    assert Decimal(data["price"]) == Decimal("99.99")
    assert data["stockQuantity"] == 10


async def test_create_variant_duplicate_sku_fails(
    client: AsyncClient,
    app: FastAPI,
    db: AsyncSession,
) -> None:
    ProductFactory.__async_session__ = db
    ProductVariantFactory.__async_session__ = db

    product = await ProductFactory.create_async()
    await ProductVariantFactory.create_async(
        product_id=product.id,
        sku="EXISTING-SKU",
    )
    await db.commit()

    url = app.url_path_for("v1:product_variants:create")

    variant_data = {
        "productId": str(product.id),
        "name": "New Variant",
        "sku": "EXISTING-SKU",
        "price": 99.99,
        "stockQuantity": 10,
    }

    response = await client.post(url, json=variant_data)

    assert response.status_code == status.HTTP_400_BAD_REQUEST


async def test_get_variant(
    client: AsyncClient,
    app: FastAPI,
    db: AsyncSession,
) -> None:
    ProductFactory.__async_session__ = db
    ProductVariantFactory.__async_session__ = db

    product = await ProductFactory.create_async()
    variant = await ProductVariantFactory.create_async(
        product_id=product.id,
        sku="SPECIFIC-SKU",
    )
    await db.commit()

    url = app.url_path_for("v1:product_variants:get", id=variant.id)

    response = await client.get(url)

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["id"] == str(variant.id)
    assert data["sku"] == "SPECIFIC-SKU"


async def test_get_variant_not_found(
    client: AsyncClient,
    app: FastAPI,
    db: AsyncSession,
) -> None:
    ProductFactory.__async_session__ = db

    await ProductFactory.create_async()
    await db.commit()

    variant_id = uuid4()
    url = app.url_path_for("v1:product_variants:get", id=variant_id)

    response = await client.get(url)

    assert response.status_code == status.HTTP_404_NOT_FOUND


async def test_list_variants_by_product(
    client: AsyncClient,
    app: FastAPI,
    db: AsyncSession,
) -> None:
    ProductFactory.__async_session__ = db
    ProductVariantFactory.__async_session__ = db

    product = await ProductFactory.create_async()
    await ProductVariantFactory.create_async(product_id=product.id, sku="VAR-001")
    await ProductVariantFactory.create_async(product_id=product.id, sku="VAR-002")
    await db.commit()

    url = app.url_path_for("v1:product_variants:paginate")

    response = await client.get(url, params={"productId": str(product.id)})

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert len(data["items"]) == 2
    assert data["total"] == 2
    assert {v["sku"] for v in data["items"]} == {"VAR-001", "VAR-002"}


async def test_update_variant(
    client: AsyncClient,
    app: FastAPI,
    db: AsyncSession,
) -> None:
    ProductFactory.__async_session__ = db
    ProductVariantFactory.__async_session__ = db

    product = await ProductFactory.create_async()
    variant = await ProductVariantFactory.create_async(
        product_id=product.id,
        sku="OLD-SKU",
        price=99.99,
        stock_quantity=10,
    )
    await db.commit()

    url = app.url_path_for("v1:product_variants:update", id=variant.id)

    update_data = {
        "sku": "NEW-SKU",
        "price": 149.99,
        "stockQuantity": 20,
    }

    response = await client.patch(url, json=update_data)

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["sku"] == "NEW-SKU"
    assert Decimal(data["price"]) == Decimal("149.99")
    assert data["stockQuantity"] == 20


async def test_update_variant_duplicate_sku_fails(
    client: AsyncClient,
    app: FastAPI,
    db: AsyncSession,
) -> None:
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

    url = app.url_path_for("v1:product_variants:update", id=variant2.id)

    update_data = {"sku": "EXISTING-SKU"}

    response = await client.patch(url, json=update_data)

    assert response.status_code == status.HTTP_400_BAD_REQUEST


async def test_delete_variant(
    client: AsyncClient,
    app: FastAPI,
    db: AsyncSession,
) -> None:
    ProductFactory.__async_session__ = db
    ProductVariantFactory.__async_session__ = db

    product = await ProductFactory.create_async()
    variant1 = await ProductVariantFactory.create_async(product_id=product.id)
    await ProductVariantFactory.create_async(product_id=product.id)
    await db.commit()

    url = app.url_path_for("v1:product_variants:delete", id=variant1.id)

    response = await client.delete(url)

    assert response.status_code == status.HTTP_204_NO_CONTENT


async def test_delete_last_variant_fails(
    client: AsyncClient,
    app: FastAPI,
    db: AsyncSession,
) -> None:
    ProductFactory.__async_session__ = db
    ProductVariantFactory.__async_session__ = db

    product = await ProductFactory.create_async()
    variant = await ProductVariantFactory.create_async(product_id=product.id)
    await db.commit()

    url = app.url_path_for("v1:product_variants:delete", id=variant.id)

    response = await client.delete(url)

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "last" in response.json()["detail"].lower()


async def test_negative_price_rejected(
    client: AsyncClient,
    app: FastAPI,
    db: AsyncSession,
) -> None:
    ProductFactory.__async_session__ = db

    product = await ProductFactory.create_async()
    await db.commit()

    url = app.url_path_for("v1:product_variants:create")

    variant_data = {
        "productId": str(product.id),
        "name": "Standard",
        "sku": "TEST-SKU",
        "price": -10.00,
        "stockQuantity": 10,
    }

    response = await client.post(url, json=variant_data)

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


async def test_negative_stock_rejected(
    client: AsyncClient,
    app: FastAPI,
    db: AsyncSession,
) -> None:
    ProductFactory.__async_session__ = db

    product = await ProductFactory.create_async()
    await db.commit()

    url = app.url_path_for("v1:product_variants:create")

    variant_data = {
        "productId": str(product.id),
        "name": "Standard",
        "sku": "TEST-SKU",
        "price": 99.99,
        "stockQuantity": -5,
    }

    response = await client.post(url, json=variant_data)

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
