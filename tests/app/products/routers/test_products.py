from uuid import uuid4

from fastapi import FastAPI, status
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from tests.factories import ProductFactory


async def test_create_product(
    client: AsyncClient,
    app: FastAPI,
    db: AsyncSession,
) -> None:
    url = app.url_path_for("v1:products:create")

    product_data = {
        "name": "MacBook Pro",
        "description": "Powerful laptop",
    }

    response = await client.post(url, json=product_data)

    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert data["name"] == "MacBook Pro"
    assert data["slug"] == "macbook-pro"
    assert data["description"] == "Powerful laptop"
    assert data["variants"] == []


async def test_slug_generation_with_conflicts(
    client: AsyncClient,
    app: FastAPI,
    db: AsyncSession,
) -> None:
    ProductFactory.__async_session__ = db

    await ProductFactory.create_async(
        name="MacBook Pro",
        slug="macbook-pro",
    )
    await db.commit()

    url = app.url_path_for("v1:products:create")

    product_data = {
        "name": "MacBook Pro",
        "description": "Another MacBook Pro",
    }

    response = await client.post(url, json=product_data)

    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert data["slug"] in ["macbook-pro-1", "macbook-pro-2"]
    assert data["slug"] != "macbook-pro"


async def test_get_product_by_id(
    client: AsyncClient,
    app: FastAPI,
    db: AsyncSession,
) -> None:
    ProductFactory.__async_session__ = db

    product = await ProductFactory.create_async(name="Test Product")
    await db.commit()

    url = app.url_path_for("v1:products:get", id=product.id)

    response = await client.get(url)

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["id"] == str(product.id)
    assert data["name"] == "Test Product"


async def test_get_product_by_id_not_found(
    client: AsyncClient,
    app: FastAPI,
    db: AsyncSession,
) -> None:
    product_id = uuid4()
    url = app.url_path_for("v1:products:get", id=product_id)

    response = await client.get(url)

    assert response.status_code == status.HTTP_404_NOT_FOUND


async def test_update_product(
    client: AsyncClient,
    app: FastAPI,
    db: AsyncSession,
) -> None:
    ProductFactory.__async_session__ = db

    product = await ProductFactory.create_async(
        name="Original Name",
        description="Original Description",
    )
    await db.commit()

    url = app.url_path_for("v1:products:update", id=product.id)

    update_data = {
        "name": "Updated Name",
        "description": "Updated Description",
    }

    response = await client.patch(url, json=update_data)

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["name"] == "Updated Name"
    assert data["description"] == "Updated Description"
    assert data["slug"] == "updated-name"


async def test_delete_product(
    client: AsyncClient,
    app: FastAPI,
    db: AsyncSession,
) -> None:
    ProductFactory.__async_session__ = db

    product = await ProductFactory.create_async()
    await db.commit()

    url = app.url_path_for("v1:products:delete", id=product.id)

    response = await client.delete(url)

    assert response.status_code == status.HTTP_204_NO_CONTENT

    get_url = app.url_path_for("v1:products:get", id=product.id)
    get_response = await client.get(get_url)
    assert get_response.status_code == status.HTTP_404_NOT_FOUND


async def test_list_products_default_pagination(
    client: AsyncClient,
    app: FastAPI,
    db: AsyncSession,
) -> None:
    ProductFactory.__async_session__ = db

    await ProductFactory.create_async(name="Product 1")
    await ProductFactory.create_async(name="Product 2")
    await ProductFactory.create_async(name="Product 3")
    await db.commit()

    url = app.url_path_for("v1:products:paginate")
    response = await client.get(url)

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert len(data["items"]) == 3
    assert data["total"] == 3


async def test_list_products_custom_pagination(
    client: AsyncClient,
    app: FastAPI,
    db: AsyncSession,
) -> None:
    ProductFactory.__async_session__ = db

    for i in range(10):
        await ProductFactory.create_async(name=f"Product {i}")
    await db.commit()

    url = app.url_path_for("v1:products:paginate")
    response = await client.get(url, params={"page": 2, "page_size": 5})

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert len(data["items"]) == 5
    assert data["total"] == 10


async def test_list_products_empty(
    client: AsyncClient,
    app: FastAPI,
    db: AsyncSession,
) -> None:
    url = app.url_path_for("v1:products:paginate")
    response = await client.get(url)

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["items"] == []
    assert data["total"] == 0


async def test_list_products_filter_by_search(
    client: AsyncClient,
    app: FastAPI,
    db: AsyncSession,
) -> None:
    ProductFactory.__async_session__ = db

    await ProductFactory.create_async(name="MacBook Pro")
    await ProductFactory.create_async(name="MacBook Air")
    await ProductFactory.create_async(name="iPhone 15")
    await db.commit()

    url = app.url_path_for("v1:products:paginate")
    response = await client.get(url, params={"search": "macbook"})

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert len(data["items"]) == 2
    assert data["total"] == 2
    names = {item["name"] for item in data["items"]}
    assert names == {"MacBook Pro", "MacBook Air"}


async def test_list_products_filter_by_is_active(
    client: AsyncClient,
    app: FastAPI,
    db: AsyncSession,
) -> None:
    ProductFactory.__async_session__ = db

    await ProductFactory.create_async(name="Active 1", is_active=True)
    await ProductFactory.create_async(name="Active 2", is_active=True)
    await ProductFactory.create_async(name="Inactive", is_active=False)
    await db.commit()

    url = app.url_path_for("v1:products:paginate")
    response = await client.get(url, params={"is_active": True})

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert len(data["items"]) == 2
    assert data["total"] == 2
    assert all(item["isActive"] is True for item in data["items"])


async def test_list_products_combined_filters(
    client: AsyncClient,
    app: FastAPI,
    db: AsyncSession,
) -> None:
    ProductFactory.__async_session__ = db

    await ProductFactory.create_async(name="MacBook Pro", is_active=True)
    await ProductFactory.create_async(name="MacBook Air", is_active=False)
    await ProductFactory.create_async(name="iPhone 15", is_active=True)
    await db.commit()

    url = app.url_path_for("v1:products:paginate")
    response = await client.get(url, params={"search": "macbook", "is_active": True})

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert len(data["items"]) == 1
    assert data["total"] == 1
    assert data["items"][0]["name"] == "MacBook Pro"


async def test_list_products_sort_by_name_asc(
    client: AsyncClient,
    app: FastAPI,
    db: AsyncSession,
) -> None:
    ProductFactory.__async_session__ = db

    await ProductFactory.create_async(name="Zebra")
    await ProductFactory.create_async(name="Apple")
    await ProductFactory.create_async(name="Mango")
    await db.commit()

    url = app.url_path_for("v1:products:paginate")
    response = await client.get(url, params={"sort_by": "name", "sort_order": "asc"})

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    names = [item["name"] for item in data["items"]]
    assert names == ["Apple", "Mango", "Zebra"]


async def test_list_products_sort_by_created_at_desc(
    client: AsyncClient,
    app: FastAPI,
    db: AsyncSession,
) -> None:
    ProductFactory.__async_session__ = db

    await ProductFactory.create_async(name="Zebra")
    await ProductFactory.create_async(name="Apple")
    await ProductFactory.create_async(name="Mango")
    await db.commit()

    url = app.url_path_for("v1:products:paginate")
    response = await client.get(url, params={"sort_by": "name", "sort_order": "desc"})

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    names = [item["name"] for item in data["items"]]
    assert names == ["Zebra", "Mango", "Apple"]


async def test_list_products_pagination_beyond_total(
    client: AsyncClient,
    app: FastAPI,
    db: AsyncSession,
) -> None:
    ProductFactory.__async_session__ = db

    for i in range(5):
        await ProductFactory.create_async(name=f"Product {i}")
    await db.commit()

    url = app.url_path_for("v1:products:paginate")
    response = await client.get(url, params={"page": 3})

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["items"] == []
    assert data["total"] == 5


async def test_list_products_with_expand_and_include(
    client: AsyncClient,
    app: FastAPI,
    db: AsyncSession,
) -> None:
    from tests.factories import ProductVariantFactory

    ProductFactory.__async_session__ = db
    ProductVariantFactory.__async_session__ = db

    product = await ProductFactory.create_async(name="MacBook Pro")
    await ProductVariantFactory.create_async(product_id=product.id, sku="MBP-001")
    await ProductVariantFactory.create_async(product_id=product.id, sku="MBP-002")
    await db.commit()

    url = app.url_path_for("v1:products:paginate")
    response = await client.get(
        url, params={"expand": "variants", "include": "variants_count"}
    )

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert len(data["items"]) == 1
    product_data = data["items"][0]
    assert len(product_data["variants"]) == 2
    assert product_data["variantsCount"] == 2
