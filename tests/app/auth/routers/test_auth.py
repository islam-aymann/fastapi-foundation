from fastapi import FastAPI, status
from httpx import AsyncClient

from app.auth.models import User
from tests.factories.schemas import UserRegisterFactory


async def test_register_endpoint(
    anonymous_client: AsyncClient,
    app: FastAPI,
) -> None:
    url = app.url_path_for("v1:auth:register")

    register_data = UserRegisterFactory.build()

    response = await anonymous_client.post(
        url,
        json=register_data.model_dump(by_alias=True),
    )

    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert data["user"]["email"] == register_data.email
    assert "access_token" in data
    assert "refresh_token" in data

    assert "access_token" in response.cookies
    assert "refresh_token" in response.cookies
    assert response.cookies["access_token"] is not None
    assert response.cookies["refresh_token"] is not None


async def test_login_with_email(
    anonymous_client: AsyncClient,
    app: FastAPI,
    test_user: User,
) -> None:
    url = app.url_path_for("v1:auth:login")

    response = await anonymous_client.post(
        url,
        data={
            "grant_type": "password",
            "username": test_user.email,
            "password": "TestPassword123!",
        },
    )

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["user"]["email"] == test_user.email
    assert "access_token" in data
    assert "refresh_token" in data

    assert "access_token" in response.cookies
    assert "refresh_token" in response.cookies


async def test_login_with_phone(
    anonymous_client: AsyncClient,
    app: FastAPI,
    test_user: User,
) -> None:
    url = app.url_path_for("v1:auth:login")

    response = await anonymous_client.post(
        url,
        data={
            "grant_type": "password",
            "username": test_user.phone_number,
            "password": "TestPassword123!",
        },
    )

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["user"]["email"] == test_user.email
    assert "access_token" in data
    assert "refresh_token" in data

    assert "access_token" in response.cookies
    assert "refresh_token" in response.cookies


async def test_refresh_tokens(
    anonymous_client: AsyncClient,
    app: FastAPI,
    test_user: User,
) -> None:
    login_url = app.url_path_for("v1:auth:login")
    login_response = await anonymous_client.post(
        login_url,
        data={
            "grant_type": "password",
            "username": test_user.email,
            "password": "TestPassword123!",
        },
    )
    refresh_token = login_response.json()["refresh_token"]

    refresh_url = app.url_path_for("v1:auth:refresh")
    response = await anonymous_client.post(
        refresh_url,
        data={
            "grant_type": "refresh_token",
            "refresh_token": refresh_token,
        },
    )

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["user"]["email"] == test_user.email
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["refresh_token"] != refresh_token

    assert "access_token" in response.cookies
    assert "refresh_token" in response.cookies


async def test_logout(
    anonymous_client: AsyncClient,
    app: FastAPI,
    test_user: User,
) -> None:
    login_url = app.url_path_for("v1:auth:login")
    login_response = await anonymous_client.post(
        login_url,
        data={
            "grant_type": "password",
            "username": test_user.email,
            "password": "TestPassword123!",
        },
    )
    refresh_token = login_response.json()["refresh_token"]

    logout_url = app.url_path_for("v1:auth:logout")
    response = await anonymous_client.post(
        logout_url,
        data={
            "grant_type": "refresh_token",
            "refresh_token": refresh_token,
        },
    )

    assert response.status_code == status.HTTP_204_NO_CONTENT


async def test_logout_all(
    client: AsyncClient,
    app: FastAPI,
) -> None:
    url = app.url_path_for("v1:auth:logout-all")

    response = await client.post(url)

    assert response.status_code == status.HTTP_204_NO_CONTENT


async def test_register_duplicate_email(
    anonymous_client: AsyncClient,
    app: FastAPI,
    test_user: User,
) -> None:
    url = app.url_path_for("v1:auth:register")

    register_data = UserRegisterFactory.build(
        email=test_user.email,
    )

    response = await anonymous_client.post(
        url,
        json=register_data.model_dump(by_alias=True),
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    data = response.json()
    assert "email" in data["detail"].lower()


async def test_register_duplicate_phone(
    anonymous_client: AsyncClient,
    app: FastAPI,
    test_user: User,
) -> None:
    url = app.url_path_for("v1:auth:register")

    register_data = UserRegisterFactory.build(
        phone_number=test_user.phone_number,
    )

    response = await anonymous_client.post(
        url,
        json=register_data.model_dump(by_alias=True),
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    data = response.json()
    assert "phone" in data["detail"].lower()


async def test_login_wrong_password(
    anonymous_client: AsyncClient,
    app: FastAPI,
    test_user: User,
) -> None:
    url = app.url_path_for("v1:auth:login")

    response = await anonymous_client.post(
        url,
        data={
            "grant_type": "password",
            "username": test_user.email,
            "password": "WrongPassword123!",
        },
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    data = response.json()
    assert (
        "credentials" in data["detail"].lower() or "password" in data["detail"].lower()
    )


async def test_login_inactive_user(
    anonymous_client: AsyncClient,
    app: FastAPI,
    inactive_user: User,
) -> None:
    url = app.url_path_for("v1:auth:login")

    response = await anonymous_client.post(
        url,
        data={
            "grant_type": "password",
            "username": inactive_user.email,
            "password": "TestPassword123!",
        },
    )

    assert response.status_code == status.HTTP_403_FORBIDDEN
    data = response.json()
    assert "active" in data["detail"].lower() or "inactive" in data["detail"].lower()


async def test_login_nonexistent_user(
    anonymous_client: AsyncClient,
    app: FastAPI,
) -> None:
    url = app.url_path_for("v1:auth:login")

    response = await anonymous_client.post(
        url,
        data={
            "grant_type": "password",
            "username": "nonexistent@example.com",
            "password": "TestPassword123!",
        },
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


async def test_refresh_with_invalid_token(
    anonymous_client: AsyncClient,
    app: FastAPI,
) -> None:
    url = app.url_path_for("v1:auth:refresh")

    response = await anonymous_client.post(
        url,
        data={
            "grant_type": "refresh_token",
            "refresh_token": "invalid_token_12345",
        },
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


async def test_refresh_without_token(
    anonymous_client: AsyncClient,
    app: FastAPI,
) -> None:
    url = app.url_path_for("v1:auth:refresh")

    response = await anonymous_client.post(url)

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    data = response.json()
    assert "refresh token" in data["detail"].lower()


async def test_access_protected_endpoint_without_token(
    anonymous_client: AsyncClient,
    app: FastAPI,
) -> None:
    url = app.url_path_for("v1:profiles:me")

    response = await anonymous_client.get(url)

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


async def test_access_protected_endpoint_with_invalid_token(
    anonymous_client: AsyncClient,
    app: FastAPI,
) -> None:
    url = app.url_path_for("v1:profiles:me")

    response = await anonymous_client.get(
        url,
        headers={"Authorization": "Bearer invalid_token_12345"},
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
