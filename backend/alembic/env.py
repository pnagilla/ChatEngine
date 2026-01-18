import asyncio
import os
from logging.config import fileConfig
from sqlalchemy import pool
from sqlalchemy.engine import Connection
from sqlalchemy.ext.asyncio import async_engine_from_config, create_async_engine
from alembic import context

# Import settings and models
from backend.shared.config.settings import settings
from backend.shared.database.base import Base
from backend.shared.database import models

config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# FORCE the URL from environment if it exists, otherwise use settings
database_url = os.getenv("DATABASE_URL", settings.DATABASE_URL)
# Remove query parameters for asyncpg compatibility
database_url = database_url.split('?')[0]
config.set_main_option("sqlalchemy.url", database_url)

target_metadata = Base.metadata

def do_run_migrations(connection: Connection) -> None:
    context.configure(connection=connection, target_metadata=target_metadata)
    with context.begin_transaction():
        context.run_migrations()

async def run_async_migrations() -> None:
    # Use the URL we just forced into the config
    # Add SSL config for production
    connect_args = {}
    if os.getenv("ENVIRONMENT") == "production":
        connect_args["ssl"] = "require"

    connectable = async_engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
        connect_args=connect_args,
    )

    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)
    await connectable.dispose()

def run_migrations_online() -> None:
    asyncio.run(run_async_migrations())

def run_migrations_offline() -> None:
    url = config.get_main_option("sqlalchemy.url")
    context.configure(url=url, target_metadata=target_metadata, literal_binds=True)
    with context.begin_transaction():
        context.run_migrations()

if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()