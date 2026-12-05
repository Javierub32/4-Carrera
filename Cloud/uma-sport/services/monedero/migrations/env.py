import asyncio
from logging.config import fileConfig

from alembic import context
from sqlalchemy.ext.asyncio import create_async_engine

from app.settings import settings

if context.config.config_file_name is not None:
    fileConfig(context.config.config_file_name)


def ejecutar(conexion):
    context.configure(connection=conexion)
    with context.begin_transaction():
        context.run_migrations()


async def main():
    engine = create_async_engine(settings.db_url)
    async with engine.connect() as conexion:
        await conexion.run_sync(ejecutar)
    await engine.dispose()


asyncio.run(main())
