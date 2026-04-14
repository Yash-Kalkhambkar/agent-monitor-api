# alembic/env.py — configures Alembic to use the async SQLAlchemy engine.
# Uses asyncio.run + run_sync so migrations work with asyncpg.

import asyncio
from logging.config import fileConfig

from alembic import context
from sqlalchemy.ext.asyncio import create_async_engine

# Import Base so Alembic can detect all model metadata automatically
from app.database import Base
from app.config import settings

# Import all models so their tables are registered on Base.metadata
import app.models  # noqa: F401

# Alembic Config object — gives access to values in alembic.ini
config = context.config

# Set up Python logging from the alembic.ini [loggers] section
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Point Alembic at our models so it can auto-generate migrations
target_metadata = Base.metadata


# Run migrations in "offline" mode (generates SQL without a live DB connection).
def run_migrations_offline() -> None:
    context.configure(
        url=settings.DATABASE_URL,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()


# Inner function that runs migrations synchronously inside an async connection.
def do_run_migrations(connection):
    context.configure(connection=connection, target_metadata=target_metadata)
    with context.begin_transaction():
        context.run_migrations()


# Run migrations in "online" mode using an async engine and asyncio.
async def run_migrations_online() -> None:
    # Create a fresh async engine using the DATABASE_URL from .env
    connectable = create_async_engine(settings.DATABASE_URL)

    async with connectable.connect() as connection:
        # run_sync lets us call the synchronous Alembic migration runner
        await connection.run_sync(do_run_migrations)

    await connectable.dispose()


# Entry point: choose offline or online mode based on Alembic's configuration
if context.is_offline_mode():
    run_migrations_offline()
else:
    asyncio.run(run_migrations_online())
