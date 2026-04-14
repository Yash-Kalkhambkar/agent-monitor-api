# database.py — sets up the async SQLAlchemy engine, session factory, and Base class.
# All models inherit from Base; sessions are injected into endpoints via get_db().

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import declarative_base, sessionmaker

from app.config import settings

# Create the async engine using the DATABASE_URL from .env
engine = create_async_engine(settings.DATABASE_URL, echo=False)

# Session factory: each request gets its own AsyncSession
AsyncSessionLocal = sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
)

# Base class that all SQLAlchemy models will inherit from
Base = declarative_base()


# Dependency injected into every endpoint that needs a database session.
# Yields a session and ensures it is closed after the request finishes.
async def get_db():
    async with AsyncSessionLocal() as session:
        yield session
