"""
Database connection and session management
"""

import os
from contextlib import contextmanager
from typing import Generator
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session, scoped_session
from sqlalchemy.pool import QueuePool

from backend.src.config.settings import settings


# Create SQLAlchemy engine
engine = create_engine(
    settings.database_url,
    poolclass="org.postgresql.pool.NullPool",  # Use NullPool for async compatibility
    pool_size=int(settings.database_pool_size) if settings.database_pool_size else 20,
    max_overflow=int(settings.database_max_overflow) if settings.database_max_overflow else 10,
    echo=settings.debug,
    future=True,  # Enable connection pooling
    pool_pre_ping=True,  # Test connections before using
    pool_recycle=3600,  # Recycle connections after 1 hour
    connect_args={
        "connect_timeout": 10,
        "options": "-c timezone=UTC",  # Set timezone to UTC
    },
)

# Create session factory
SessionLocal = scoped_session(
    sessionmaker(
        autocommit=False,
        autoflush=False,
        expire_on_commit=False,
        bind=engine,
    ),
    scoped_func=None,
)

# Thread-safe session class
SessionClass = SessionLocal()


@contextmanager
def get_db_session() -> Generator[Session, None]:
    """
    Context manager for database sessions.

    Yields:
        Session: Database session object

    Example:
        with get_db_session() as db:
            user = db.query(User).filter_by(id=user_id).first()
            db.commit()
    """
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


@contextmanager
def get_db_session_autocommit() -> Generator[Session, None]:
    """
    Context manager for database sessions with autocommit.
    Use for simple operations where you don't need explicit transaction control.

    Yields:
        Session: Database session object with autocommit enabled

    Example:
        with get_db_session_autocommit() as db:
            user = db.query(User).filter_by(id=user_id).first()
            # No explicit commit needed

    Example:
        with get_db_session_autocommit() as db:
            # Simple query, auto-committed
            users = db.query(User).all()
    """
    session = SessionLocal()
    try:
        # Enable autocommit for the session
        session.autocommit = True
        yield session
    finally:
        session.close()


def get_engine():
    """
    Get the SQLAlchemy engine for direct use.

    Returns:
        Engine: SQLAlchemy engine object

    Use case:
        Direct database queries without session management
        Alembic migrations
    """
    return engine


def check_connection() -> bool:
    """
    Check if database connection is working.

    Returns:
        bool: True if connection works, False otherwise

    Example:
        if check_connection():
            print("Database is healthy")
        else:
            print("Database connection failed")
    """
    try:
        with get_db_session() as db:
            db.execute("SELECT 1")
        return True
    except Exception as e:
        print(f"Database connection check failed: {e}")
        return False


def get_pool_status() -> dict:
    """
    Get current database pool status.

    Returns:
        dict: Pool status information

    Use case:
        Health checks, monitoring
    """
    pool = engine.pool
    if hasattr(pool, 'size'):
        return {
            "pool_size": pool.size(),
            "checked_in": pool.checkedout(),
            "overflow": pool.overflow(),
            "checked_out": pool.checkedout(),
        }
    return {
        "status": "unknown",
        "message": "Pool information not available"
    }


def close_all_connections():
    """
    Close all database connections.

    Use case:
        Shutdown, graceful termination

    Example:
        close_all_connections()
        print("All database connections closed")
    """
    pool = engine.pool
    if pool:
        pool.dispose()
        print("Database pool disposed")


def init_db():
    """
    Initialize database tables.

    Use case:
        First-time setup, development

    Example:
        init_db()
        print("Database initialized")
    """
    try:
        from backend.src.models import Base  # Import all models
        Base.metadata.create_all(bind=engine)
        print("Database tables created")
    except Exception as e:
        print(f"Failed to initialize database: {e}")
        raise


def drop_db():
    """
    Drop all database tables.

    ⚠️ DANGER: This will delete all data!

    Use case:
        Development environment reset, testing

    Example:
        drop_db()
        print("All tables dropped")
    """
    try:
        from backend.src.models import Base  # Import all models
        Base.metadata.drop_all(bind=engine)
        print("All database tables dropped")
    except Exception as e:
        print(f"Failed to drop database: {e}")
        raise


def test_connection(max_retries=3) -> bool:
    """
    Test database connection with retries.

    Args:
        max_retries: Maximum number of connection attempts

    Returns:
        bool: True if connection succeeds, False otherwise

    Example:
        if test_connection():
            print("Database connection successful")
        else:
            print("Failed to connect to database")
    """
    for attempt in range(max_retries):
        try:
            with get_db_session() as db:
                db.execute("SELECT 1")
            return True
        except Exception as e:
            print(f"Attempt {attempt + 1} failed: {e}")
            if attempt == max_retries - 1:
                return False
            # Wait before retrying
            import time
            time.sleep(2 ** attempt)
    return False
