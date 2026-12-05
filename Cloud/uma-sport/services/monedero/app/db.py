from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.settings import settings

engine = create_async_engine(settings.db_url, pool_pre_ping=True)
Sesion = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)
