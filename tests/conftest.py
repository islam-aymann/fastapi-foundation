import asyncio
from collections.abc import AsyncGenerator, Generator

import httpx
import pytest
from asgi_lifespan import LifespanManager
from faker import Faker
from fastapi import FastAPI
from httpx import AsyncClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import (
    AsyncConnection,
    AsyncEngine,
    AsyncSession,
    create_async_engine,
)
from sqlalchemy.pool import NullPool

from app.auth.models import User
from app.common.database import BaseSQLModel, database_url, get_db
from app.common.utils import create_access_token
from app.main import create_api
from tests.factories import UserFactory, faker
from tests.utils import create_test_database, drop_test_database

test_database_url = database_url.set(database=f"{database_url.database}_test")


@pytest.fixture(scope="session")
def fake() -> Faker:
    return faker


@pytest.fixture(scope="session", autouse=True)
def setup_test_database() -> Generator[None]:
    asyncio.run(create_test_database())
    yield
    asyncio.run(drop_test_database())


@pytest.fixture
async def test_engine() -> AsyncGenerator[AsyncEngine]:
    engine = create_async_engine(
        test_database_url,
        echo=False,
        poolclass=NullPool,
        pool_pre_ping=True,
    )

    try:
        async with engine.connect() as conn:
            async with conn.begin():
                await conn.run_sync(BaseSQLModel.metadata.drop_all)
                await conn.run_sync(BaseSQLModel.metadata.create_all)

            yield engine

            async with conn.begin():
                await conn.run_sync(BaseSQLModel.metadata.drop_all)
    finally:
        await engine.dispose()


async def _db_session_with_persist(
    connection: AsyncConnection,
) -> AsyncGenerator[AsyncSession]:
    async with AsyncSession(bind=connection, expire_on_commit=False) as session:
        yield session

    async with connection.begin():
        for table in reversed(BaseSQLModel.metadata.sorted_tables):
            await connection.execute(
                text(f'TRUNCATE TABLE "{table.name}" RESTART IDENTITY CASCADE')
            )


async def _db_session_with_rollback(
    connection: AsyncConnection,
) -> AsyncGenerator[AsyncSession]:
    transaction = await connection.begin()

    try:
        async with AsyncSession(bind=connection, expire_on_commit=False) as session:
            yield session
    finally:
        await transaction.rollback()


@pytest.fixture
async def db(
    test_engine: AsyncEngine,
    request: pytest.FixtureRequest,
) -> AsyncGenerator[AsyncSession]:
    persist = request.node.get_closest_marker("persist")

    async with test_engine.connect() as connection:
        if persist:
            async for session in _db_session_with_persist(connection):
                yield session
        else:
            async for session in _db_session_with_rollback(connection):
                yield session


@pytest.fixture
def app() -> FastAPI:
    return create_api()


@pytest.fixture
async def anonymous_client(
    app: FastAPI,
    db: AsyncSession,
    request: pytest.FixtureRequest,
) -> AsyncGenerator[AsyncClient]:
    persist = request.node.get_closest_marker("persist")

    async def get_db_override() -> AsyncGenerator[AsyncSession]:
        yield db
        if persist:
            await db.commit()

    app.dependency_overrides[get_db] = get_db_override

    async with (
        LifespanManager(app) as manager,
        AsyncClient(
            transport=httpx.ASGITransport(app=manager.app),
            base_url="http://test",
            follow_redirects=True,
        ) as ac,
    ):
        yield ac

    app.dependency_overrides.clear()


@pytest.fixture
async def test_user(db: AsyncSession) -> User:
    UserFactory.__async_session__ = db
    user = await UserFactory.create_async(
        email="test@example.com",
        phone_number="+201012345678",
        is_active=True,
    )
    await db.commit()
    return user


@pytest.fixture
async def inactive_user(db: AsyncSession) -> User:
    UserFactory.__async_session__ = db
    user = await UserFactory.create_async(
        email="inactive@example.com",
        is_active=False,
    )
    await db.commit()
    return user


@pytest.fixture
def auth_headers(test_user: User) -> dict[str, str]:
    access_token = create_access_token(user_id=test_user.id)
    return {"Authorization": f"Bearer {access_token}"}


@pytest.fixture
async def client(
    anonymous_client: AsyncClient,
    auth_headers: dict[str, str],
) -> AsyncGenerator[AsyncClient]:
    anonymous_client.headers.update(auth_headers)
    yield anonymous_client
    anonymous_client.headers.pop("Authorization", None)
