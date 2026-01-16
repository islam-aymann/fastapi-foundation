from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine

from app.common.database import database_url


async def create_test_database() -> None:
    test_database_url = database_url.set(database=f"{database_url.database}_test")
    postgres_url = database_url.set(database="postgres")
    engine = create_async_engine(postgres_url, isolation_level="AUTOCOMMIT")

    async with engine.connect() as conn:
        # Terminate all connections to the test database before dropping
        await conn.execute(
            text(
                "SELECT pg_terminate_backend(pid) "
                "FROM pg_stat_activity "
                f"WHERE datname = '{test_database_url.database}' "
                "AND pid <> pg_backend_pid()"
            )
        )

        await conn.execute(
            text(f"DROP DATABASE IF EXISTS {test_database_url.database}")
        )
        await conn.execute(text(f"CREATE DATABASE {test_database_url.database}"))

    await engine.dispose()


async def drop_test_database() -> None:
    test_database_url = database_url.set(database=f"{database_url.database}_test")
    postgres_url = database_url.set(database="postgres")
    engine = create_async_engine(postgres_url, isolation_level="AUTOCOMMIT")

    async with engine.connect() as conn:
        # Terminate all connections to the test database before dropping
        await conn.execute(
            text(
                "SELECT pg_terminate_backend(pid) "
                "FROM pg_stat_activity "
                f"WHERE datname = '{test_database_url.database}' "
                "AND pid <> pg_backend_pid()"
            )
        )

        await conn.execute(
            text(f"DROP DATABASE IF EXISTS {test_database_url.database}")
        )

    await engine.dispose()
