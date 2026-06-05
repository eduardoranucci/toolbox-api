from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from src.core.config import settings

engine = None
AsyncSessionLocal = None

if settings.enable_database and settings.database_url:
    engine = create_async_engine(
        settings.database_url,
        echo=settings.env == "development",
        pool_pre_ping=True,
    )
    AsyncSessionLocal = async_sessionmaker(engine, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


async def get_db() -> AsyncGenerator[AsyncSession]:
    if not settings.enable_database or AsyncSessionLocal is None:
        raise RuntimeError("Database is disabled or not configured.")
        
    async with AsyncSessionLocal() as session:
        yield session
