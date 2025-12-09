"""
SQLAlchemy models for the Flask timestamp debugging application.

This module defines the ProcessingHistory model which tracks background
processing tasks with proper timestamp handling.
"""

from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, DateTime, Text
from app.db import Base


class ProcessingHistory(Base):
    """
    Model for tracking processing history with automatic timestamps.

    This model demonstrates proper timestamp handling in SQLAlchemy,
    especially important when records are created from background threads.

    Attributes:
        id: Primary key
        filename: Name of the file being processed
        status: Processing status (pending, processing, completed, failed)
        created_at: Timestamp when the record was created (auto-set)
        error_message: Optional error message if processing failed
    """

    __tablename__ = "processing_history"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String(255), nullable=False, index=True)
    status = Column(
        String(50),
        nullable=False,
        default="pending"
    )
    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )
    error_message = Column(Text, nullable=True)

    def __repr__(self):
        return (
            f"<ProcessingHistory(id={self.id}, "
            f"filename='{self.filename}', "
            f"status='{self.status}', "
            f"created_at={self.created_at})>"
        )

    def to_dict(self):
        """
        Convert model instance to dictionary for JSON serialization.

        Returns:
            dict: Dictionary representation of the model
        """
        return {
            "id": self.id,
            "filename": self.filename,
            "status": self.status,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "error_message": self.error_message
        }
