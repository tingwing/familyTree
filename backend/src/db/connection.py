"""
Database connection and session management
"""

import os
from contextlib import contextmanager
from typing import Generator, Any
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Boolean, Text, text
from sqlalchemy.orm import sessionmaker, Session, scoped_session, declarative_base
from sqlalchemy.pool import QueuePool

from src.config.settings import settings

# Create declarative base for models
Base = declarative_base()

# Determine database type and configure connection args accordingly
if settings.database_url.startswith("postgresql"):
    # PostgreSQL-specific connection args
    connect_args = {
        "connect_timeout": 10,
        "options": "-c timezone=UTC",
    }
elif settings.database_url.startswith("sqlite"):
    # SQLite doesn't support these PostgreSQL-specific args
    connect_args = {}
else:
    # Default empty args for other databases
    connect_args = {}

# Create SQLAlchemy engine
engine = create_engine(
    settings.database_url,
    echo=settings.debug,
    future=True,
    pool_pre_ping=True,
    connect_args=connect_args,
)

# Create session factory
SessionLocal = scoped_session(
    sessionmaker(
        autocommit=False,
        autoflush=False,
        expire_on_commit=False,
        bind=engine,
    ),
)

# Thread-safe session class
SessionClass = SessionLocal()

@contextmanager
def get_db_session() -> Generator[Session, Any, None]:
    """
    Context manager for database sessions.
    """
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()

@contextmanager
def get_db_session_autocommit() -> Generator[Session, Any, None]:
    """
    Context manager for database sessions with autocommit.
    """
    session = SessionLocal()
    try:
        session.autocommit = True
        yield session
    finally:
        session.close()

def get_engine():
    """
    Get the SQLAlchemy engine for direct use.
    """
    return engine

def check_connection() -> bool:
    """
    Check if database connection is working.
    """
    try:
        with get_db_session() as db:
            db.execute(text("SELECT 1"))
        return True
    except Exception as e:
        print(f"Database connection check failed: {e}")
        return False

def get_pool_status() -> dict:
    """
    Get current database pool status.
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
    """
    pool = engine.pool
    if pool:
        pool.dispose()
        print("Database pool disposed")

def init_db():
    """
    Initialize database tables.
    """
    try:
        from src.models import Base  # Import all models
        Base.metadata.create_all(bind=engine)
        print("Database tables created")
    except Exception as e:
        print(f"Failed to initialize database: {e}")
        raise

def drop_db():
    """
    Drop all database tables.
    
    ⚠️ DANGER: This will delete all data!
    """
    try:
        from src.models import Base  # Import all models
        Base.metadata.drop_all(bind=engine)
        print("All database tables dropped")
    except Exception as e:
        print(f"Failed to drop database: {e}")
        raise

def test_connection(max_retries=3) -> bool:
    """
    Test database connection with retries.
    """
    for attempt in range(max_retries):
        try:
            with get_db_session() as db:
                db.execute(text("SELECT 1"))
            return True
        except Exception as e:
            print(f"Attempt {attempt + 1} failed: {e}")
            if attempt == max_retries - 1:
                return False
            import time
            time.sleep(2 ** attempt)
    return False
