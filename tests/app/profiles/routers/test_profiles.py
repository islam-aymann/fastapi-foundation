from fastapi import FastAPI, status
from httpx import AsyncClient

from app.auth.models import User


async def test_get_current_user_profile(
    client: AsyncClient,
    app: FastAPI,
    test_user: User,
) -> None:
    url = app.url_path_for("v1:profiles:me")

    response = await client.get(url)

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["user"]["email"] == test_user.email
    assert data["user"]["id"] == str(test_user.id)
