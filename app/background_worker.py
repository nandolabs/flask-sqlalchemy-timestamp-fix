"""
Background worker module demonstrating proper and improper SQLAlchemy usage.

This module contains both a buggy implementation (bypassing ORM) and a fixed
implementation (using proper ORM sessions) to illustrate common timestamp issues.
"""

import logging
import time
from datetime import datetime, timezone
from sqlalchemy import text
from app.db import engine, get_db_session
from app.models import ProcessingHistory

logger = logging.getLogger(__name__)


def buggy_write_history(filename: str, status: str = "completed"):
    """
    BUGGY IMPLEMENTATION: Writes to database bypassing the ORM.

    This function demonstrates a common bug where background threads write
    directly to the database using raw SQL, bypassing SQLAlchemy's ORM layer.
    This causes the created_at default value to NOT be triggered, resulting
    in NULL timestamps.

    WHY IT'S BUGGY:
    1. Uses engine.begin() instead of a proper Session
    2. Writes raw SQL with INSERT, bypassing the ORM model
    3. Explicitly sets created_at=NULL or omits it
    4. SQLAlchemy's default lambda function never gets called

    Args:
        filename: Name of the file being processed
        status: Processing status (default: "completed")

    Returns:
        int: The ID of the inserted record (or None on error)
    """
    logger.warning(
        f"[BUGGY] Writing history for {filename} using raw SQL - "
        f"timestamps will be NULL!"
    )

    try:
        # BAD PRACTICE: Using engine.begin() bypasses the ORM
        with engine.begin() as connection:
            # BAD PRACTICE: Raw SQL INSERT bypasses model defaults
            result = connection.execute(
                text(
                    "INSERT INTO processing_history "
                    "(filename, status, created_at, error_message) "
                    "VALUES (:filename, :status, NULL, NULL) "
                    "RETURNING id"
                ),
                {
                    "filename": filename,
                    "status": status
                }
            )
            record_id = result.fetchone()[0]
            logger.warning(
                f"[BUGGY] Inserted record {record_id} with NULL timestamp"
            )
            return record_id
    except Exception as e:
        logger.error(f"[BUGGY] Error writing history: {e}")
        return None


def write_history(filename: str, status: str = "completed", error_message: str = None):
    """
    FIXED IMPLEMENTATION: Properly writes to database using ORM.

    This function demonstrates the correct way to write to the database from
    background threads, ensuring that timestamps are properly set.

    WHY IT WORKS:
    1. Creates a new SessionLocal() for thread-safe database access
    2. Uses the ORM model (ProcessingHistory) instead of raw SQL
    3. Explicitly sets created_at to ensure it's never NULL
    4. Proper session lifecycle: commit, rollback on error, always close
    5. Includes logging for debugging

    Args:
        filename: Name of the file being processed
        status: Processing status (default: "completed")
        error_message: Optional error message if processing failed

    Returns:
        int: The ID of the inserted record (or None on error)
    """
    logger.info(f"[FIXED] Writing history for {filename} using ORM")

    # CORRECT: Create a new session for this thread
    db = get_db_session()

    try:
        # CORRECT: Use the ORM model
        record = ProcessingHistory(
            filename=filename,
            status=status,
            created_at=datetime.now(timezone.utc),  # Explicitly set timestamp
            error_message=error_message
        )

        db.add(record)
        db.commit()
        db.refresh(record)

        logger.info(
            f"[FIXED] Successfully inserted record {record.id} "
            f"with timestamp {record.created_at}"
        )
        return record.id

    except Exception as e:
        logger.error(f"[FIXED] Error writing history: {e}")
        db.rollback()
        return None

    finally:
        # IMPORTANT: Always close the session
        db.close()


def simulate_processing(filename: str, use_buggy_version: bool = False):
    """
    Simulate a background processing task that writes to the database.

    This function simulates a long-running background task (like file processing,
    image resizing, or data import) that needs to write progress to the database.

    Args:
        filename: Name of the file being processed
        use_buggy_version: If True, uses the buggy implementation

    Returns:
        int: The ID of the created record
    """
    logger.info(f"Starting processing for {filename}")

    # Simulate some work
    time.sleep(1)

    if use_buggy_version:
        # Use the buggy version (will have NULL timestamp)
        record_id = buggy_write_history(filename, status="completed")
    else:
        # Use the fixed version (will have proper timestamp)
        record_id = write_history(filename, status="completed")

    logger.info(f"Finished processing {filename} (record_id: {record_id})")
    return record_id
