from sqlalchemy import URL
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from config import settings

database_url = URL.create(
    drivername="postgresql+psycopg",
    username=settings.db.username,
    password=settings.db.password.get_secret_value(),
    host=settings.db.host,
    port=settings.db.port,
    database=settings.db.name,
)

engine = create_async_engine(
    url=database_url,
    echo=settings.db.echo,
    echo_pool=settings.db.echo_pool,
    pool_size=settings.db.pool_size,
    max_overflow=settings.db.max_overflow,
    pool_pre_ping=settings.db.pool_pre_ping,
)

SessionLocal = async_sessionmaker(bind=engine, expire_on_commit=False)
