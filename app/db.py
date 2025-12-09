"""
Database configuration and session management for Flask SQLAlchemy application.

This module sets up the database engine and session factory for proper
SQLAlchemy usage in multi-threaded environments.
"""

import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# Database URL from environment or default to PostgreSQL
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:postgres@localhost:5432/flask_timestamp_db"
)

# Create SQLAlchemy engine
engine = create_engine(
    DATABASE_URL,
    echo=True,  # Log SQL statements for debugging
    pool_pre_ping=True,  # Verify connections before using
)

# Session factory for creating new database sessions
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# Base class for SQLAlchemy models
Base = declarative_base()


def init_db():
    """
    Initialize database by creating all tables defined in models.

    This should be called once at application startup.
    """
    from app.models import ProcessingHistory  # Import here to avoid circular imports
    Base.metadata.create_all(bind=engine)


def get_db_session():
    """
    Get a new database session.

    This function should be used in request handlers and background tasks
    to ensure proper session management with automatic cleanup.

    Usage:
        db = get_db_session()
        try:
            # Use db session
            db.commit()
        except Exception:
            db.rollback()
            raise
        finally:
            db.close()

    Returns:
        Session: A new SQLAlchemy session
    """
    return SessionLocal()
