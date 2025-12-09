"""
Test suite for verifying proper timestamp handling in SQLAlchemy.

This test module demonstrates that the fixed implementation properly
sets created_at timestamps, while also providing examples of how to
test database operations in a Flask application.
"""

import pytest
import time
from datetime import datetime, timezone
from app.db import SessionLocal, Base, engine, init_db
from app.models import ProcessingHistory
from app.background_worker import write_history


@pytest.fixture(scope="function")
def db_session():
    """
    Create a new database session for each test.

    This fixture ensures tests run in isolation with a clean database state.
    After each test, it rolls back any changes and closes the session.
    """
    # Create tables
    Base.metadata.create_all(bind=engine)

    # Create a new session
    session = SessionLocal()

    yield session

    # Cleanup
    session.rollback()
    session.close()
    Base.metadata.drop_all(bind=engine)


def test_timestamp_is_set_with_fixed_method(db_session):
    """
    Test that the fixed write_history() method properly sets created_at.

    This test verifies that:
    1. A record is successfully created
    2. The created_at field is NOT NULL
    3. The created_at timestamp is recent (within last minute)
    4. The created_at timestamp is timezone-aware
    """
    # Arrange
    test_filename = "test_file.csv"
    test_status = "completed"

    # Act
    record_id = write_history(test_filename, test_status)

    # Assert - Record was created
    assert record_id is not None, "Record ID should not be None"

    # Fetch the record from the database
    record = db_session.query(ProcessingHistory).filter(
        ProcessingHistory.id == record_id
    ).first()

    # Assert - Record exists
    assert record is not None, f"Record {record_id} should exist in database"

    # Assert - created_at is NOT NULL
    assert record.created_at is not None, (
        "created_at must NOT be NULL - this is the main bug we're fixing!"
    )

    # Assert - created_at is a datetime object
    assert isinstance(record.created_at, datetime), (
        "created_at should be a datetime object"
    )

    # Assert - created_at is timezone-aware
    assert record.created_at.tzinfo is not None, (
        "created_at should be timezone-aware"
    )

    # Assert - created_at is recent (within last minute)
    now = datetime.now(timezone.utc)
    time_diff = (now - record.created_at).total_seconds()
    assert time_diff < 60, (
        f"created_at should be recent (within 60 seconds), "
        f"but was {time_diff} seconds ago"
    )

    # Assert - Other fields are correct
    assert record.filename == test_filename
    assert record.status == test_status
    assert record.error_message is None


def test_record_creation_with_error_message(db_session):
    """
    Test that error messages are properly stored.

    This test verifies that the write_history() function correctly
    handles optional error messages.
    """
    # Arrange
    test_filename = "failed_file.csv"
    test_status = "failed"
    test_error = "File format is invalid"

    # Act
    record_id = write_history(test_filename, test_status, test_error)

    # Assert
    assert record_id is not None

    record = db_session.query(ProcessingHistory).filter(
        ProcessingHistory.id == record_id
    ).first()

    assert record is not None
    assert record.filename == test_filename
    assert record.status == test_status
    assert record.error_message == test_error
    assert record.created_at is not None


def test_multiple_records_have_unique_timestamps():
    """
    Test that multiple records created in sequence have different timestamps.

    This ensures that created_at is being set dynamically, not as a
    static default value.
    """
    # Ensure tables exist
    Base.metadata.create_all(bind=engine)

    # Arrange
    filenames = ["file1.csv", "file2.csv", "file3.csv"]

    # Act
    record_ids = []
    for filename in filenames:
        record_id = write_history(filename, "completed")
        record_ids.append(record_id)
        # Small delay to ensure different timestamps
        time.sleep(0.01)

    # Assert - All records were created
    assert len(record_ids) == 3
    assert all(rid is not None for rid in record_ids)

    # Fetch all records
    db = SessionLocal()
    try:
        records = db.query(ProcessingHistory).filter(
            ProcessingHistory.id.in_(record_ids)
        ).all()

        # Assert - All records have timestamps
        timestamps = [r.created_at for r in records]
        assert all(ts is not None for ts in timestamps)

        # Assert - Timestamps are unique (or at least not all the same)
        # Note: In very fast execution, some might be the same due to
        # timestamp precision, but at least the first and last should differ
        assert timestamps[0] != timestamps[-1] or len(set(timestamps)) > 1

    finally:
        db.close()


def test_model_to_dict_serialization():
    """
    Test that the ProcessingHistory model can be serialized to JSON.

    This verifies that the to_dict() method works correctly, which is
    important for API responses.
    """
    # Ensure tables exist
    Base.metadata.create_all(bind=engine)

    # Arrange & Act
    record_id = write_history("test.csv", "completed")

    assert record_id is not None, "Record creation failed"

    db = SessionLocal()
    try:
        record = db.query(ProcessingHistory).filter(
            ProcessingHistory.id == record_id
        ).first()

        assert record is not None, f"Record with id {record_id} not found"

        # Convert to dict
        record_dict = record.to_dict()

        # Assert - Dict has all expected keys
        assert "id" in record_dict
        assert "filename" in record_dict
        assert "status" in record_dict
        assert "created_at" in record_dict
        assert "error_message" in record_dict

        # Assert - created_at is serialized as ISO format string
        assert isinstance(record_dict["created_at"], str)
        assert "T" in record_dict["created_at"]  # ISO format contains 'T'

    finally:
        db.close()
