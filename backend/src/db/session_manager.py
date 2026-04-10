"""
Database session management for FamilyTree backend
"""

from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, AsyncSessionLocal
from sqlalchemy.orm import sessionmaker

# This would be imported from backend.src.config.settings in production
# For now, using placeholder DATABASE_URL
DATABASE_URL = "postgresql+asyncpg://user:password@localhost/familytree"

# Create async engine
engine = create_async_engine(DATABASE_URL)

# Create async session factory
async_session_factory = sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
)

# Local session storage for non-async contexts
async_session_local = AsyncSessionLocal(engine)


async def get_db_session() -> AsyncGenerator[AsyncSession]:
    """
    Get database session for async operations.

    This function provides a database session with proper
    connection pooling and transaction management.
    """
    async with async_session_local() as session:
        yield session


async def get_db():
    """
    Get database session for synchronous operations.
    """
    return async_session_local()


def get_engine():
    """
    Get the database engine.
    """
    return engine


def get_session_factory():
    """
    Get the session factory for dependency injection.
    """
    return async_session_factory
