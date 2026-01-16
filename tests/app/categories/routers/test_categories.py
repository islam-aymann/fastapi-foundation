from uuid import uuid4

from fastapi import FastAPI, status
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from tests.factories import CategoryFactory


async def test_create_root_category(
    client: AsyncClient,
    app: FastAPI,
    db: AsyncSession,
) -> None:
    url = app.url_path_for("v1:categories:create")

    category_data = {
        "name": "Electronics",
        "description": "Electronic devices and accessories",
        "displayOrder": 1,
    }

    response = await client.post(url, json=category_data)

    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert data["name"] == "Electronics"
    assert data["slug"] == "electronics"
    assert data["description"] == "Electronic devices and accessories"
    assert "parentId" not in data
    assert data["displayOrder"] == 1
    assert data["isActive"] is True


async def test_create_child_category(
    client: AsyncClient,
    app: FastAPI,
    db: AsyncSession,
) -> None:
    CategoryFactory.__async_session__ = db

    parent = await CategoryFactory.create_async(name="Electronics", slug="electronics")
    await db.commit()

    url = app.url_path_for("v1:categories:create")

    category_data = {
        "name": "Computers",
        "description": "Desktop and laptop computers",
        "parentId": str(parent.id),
        "displayOrder": 1,
    }

    response = await client.post(url, json=category_data)

    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert data["name"] == "Computers"
    assert data["slug"] == "computers"
    assert data["parentId"] == str(parent.id)
    assert data["isActive"] is True


async def test_duplicate_name_same_level_fails(
    client: AsyncClient,
    app: FastAPI,
    db: AsyncSession,
) -> None:
    CategoryFactory.__async_session__ = db

    await CategoryFactory.create_async(name="Electronics", slug="electronics")
    await db.commit()

    url = app.url_path_for("v1:categories:create")

    category_data = {
        "name": "Electronics",
        "description": "Another electronics category",
    }

    response = await client.post(url, json=category_data)

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "already exists" in response.json()["detail"].lower()


async def test_duplicate_name_different_level_succeeds(
    client: AsyncClient,
    app: FastAPI,
    db: AsyncSession,
) -> None:
    CategoryFactory.__async_session__ = db

    parent = await CategoryFactory.create_async(name="Electronics", slug="electronics")
    await db.commit()

    url = app.url_path_for("v1:categories:create")

    category_data = {
        "name": "Electronics",
        "description": "Electronics subcategory with same name",
        "parentId": str(parent.id),
    }

    response = await client.post(url, json=category_data)

    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert data["name"] == "Electronics"
    assert data["parentId"] == str(parent.id)


async def test_get_category_by_id(
    client: AsyncClient,
    app: FastAPI,
    db: AsyncSession,
) -> None:
    CategoryFactory.__async_session__ = db

    category = await CategoryFactory.create_async(name="Electronics")
    await db.commit()

    url = app.url_path_for("v1:categories:get", id=category.id)

    response = await client.get(url)

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["id"] == str(category.id)
    assert data["name"] == "Electronics"


async def test_get_category_by_id_not_found(
    client: AsyncClient,
    app: FastAPI,
    db: AsyncSession,
) -> None:
    url = app.url_path_for("v1:categories:get", id=uuid4())

    response = await client.get(url)

    assert response.status_code == status.HTTP_404_NOT_FOUND


async def test_list_categories(
    client: AsyncClient,
    app: FastAPI,
    db: AsyncSession,
) -> None:
    CategoryFactory.__async_session__ = db

    await CategoryFactory.create_async(name="Electronics", display_order=1)
    await CategoryFactory.create_async(name="Clothing", display_order=2)
    await db.commit()

    url = app.url_path_for("v1:categories:list")

    response = await client.get(url)

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert len(data["items"]) >= 2

    for item in data["items"]:
        assert "id" in item
        assert "name" in item
        assert "slug" in item
        assert "description" not in item
        assert "displayOrder" not in item
        assert "isActive" not in item
        assert "createdAt" not in item
        assert "updatedAt" not in item


async def test_update_category(
    client: AsyncClient,
    app: FastAPI,
    db: AsyncSession,
) -> None:
    CategoryFactory.__async_session__ = db

    category = await CategoryFactory.create_async(name="Electronics")
    await db.commit()

    url = app.url_path_for("v1:categories:update", id=category.id)

    update_data = {
        "name": "Electronics & Gadgets",
        "description": "Updated description",
    }

    response = await client.patch(url, json=update_data)

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["name"] == "Electronics & Gadgets"
    assert data["slug"] == "electronics-gadgets"
    assert data["description"] == "Updated description"


async def test_move_category_to_new_parent(
    client: AsyncClient,
    app: FastAPI,
    db: AsyncSession,
) -> None:
    CategoryFactory.__async_session__ = db

    parent1 = await CategoryFactory.create_async(name="Electronics")
    parent2 = await CategoryFactory.create_async(name="Tech")
    child = await CategoryFactory.create_async(
        name="Computers",
        parent_id=parent1.id,
    )
    await db.commit()

    url = app.url_path_for("v1:categories:update", id=child.id)

    update_data = {
        "parentId": str(parent2.id),
    }

    response = await client.patch(url, json=update_data)

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["parentId"] == str(parent2.id)


async def test_circular_reference_prevention(
    client: AsyncClient,
    app: FastAPI,
    db: AsyncSession,
) -> None:
    CategoryFactory.__async_session__ = db

    category_a = await CategoryFactory.create_async(name="A")
    category_b = await CategoryFactory.create_async(
        name="B",
        parent_id=category_a.id,
    )
    category_c = await CategoryFactory.create_async(
        name="C",
        parent_id=category_b.id,
    )
    await db.commit()

    url = app.url_path_for("v1:categories:update", id=category_a.id)

    update_data = {
        "parentId": str(category_c.id),
    }

    response = await client.patch(url, json=update_data)

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "circular" in response.json()["detail"].lower()


async def test_deactivate_category(
    client: AsyncClient,
    app: FastAPI,
    db: AsyncSession,
) -> None:
    CategoryFactory.__async_session__ = db

    category = await CategoryFactory.create_async(name="Electronics")
    await db.commit()

    url = app.url_path_for("v1:categories:update", id=category.id)

    update_data = {
        "isActive": False,
    }

    response = await client.patch(url, json=update_data)

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["isActive"] is False


async def test_delete_category_without_children(
    client: AsyncClient,
    app: FastAPI,
    db: AsyncSession,
) -> None:
    CategoryFactory.__async_session__ = db

    category = await CategoryFactory.create_async(name="Electronics")
    await db.commit()

    url = app.url_path_for("v1:categories:delete", id=category.id)

    response = await client.delete(url)

    assert response.status_code == status.HTTP_204_NO_CONTENT


async def test_delete_category_with_children_fails(
    client: AsyncClient,
    app: FastAPI,
    db: AsyncSession,
) -> None:
    CategoryFactory.__async_session__ = db

    parent = await CategoryFactory.create_async(name="Electronics")
    await CategoryFactory.create_async(
        name="Computers",
        parent_id=parent.id,
    )
    await db.commit()

    url = app.url_path_for("v1:categories:delete", id=parent.id)

    response = await client.delete(url)

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "children" in response.json()["detail"].lower()


async def test_slug_generation_with_conflicts(
    client: AsyncClient,
    app: FastAPI,
    db: AsyncSession,
) -> None:
    CategoryFactory.__async_session__ = db

    await CategoryFactory.create_async(
        name="Electronics",
        slug="electronics",
    )
    await db.commit()

    url = app.url_path_for("v1:categories:create")

    category_data = {
        "name": "Electronics",
        "description": "Another electronics category",
        "parentId": None,
    }

    response = await client.post(url, json=category_data)

    assert response.status_code == status.HTTP_400_BAD_REQUEST
