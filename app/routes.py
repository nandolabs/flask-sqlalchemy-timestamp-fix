"""
Flask API routes for the timestamp debugging application.

This module defines the REST API endpoints for triggering background
processing and checking health status.
"""

import threading
import logging
from flask import Blueprint, jsonify, request
from app.background_worker import simulate_processing
from app.db import get_db_session
from app.models import ProcessingHistory

logger = logging.getLogger(__name__)

# Create a Blueprint for API routes
api = Blueprint("api", __name__, url_prefix="/api")


@api.route("/health", methods=["GET"])
def health_check():
    """
    Health check endpoint.

    Returns basic application status and database connectivity.

    Returns:
        JSON response with status and database connection status
    """
    try:
        # Test database connection
        db = get_db_session()
        db.execute("SELECT 1")
        db.close()
        db_status = "connected"
    except Exception as e:
        logger.error(f"Database connection failed: {e}")
        db_status = "disconnected"

    return jsonify({
        "status": "healthy",
        "database": db_status,
        "message": "Flask SQLAlchemy Timestamp Fix Demo"
    }), 200


@api.route("/process", methods=["POST"])
def process_file():
    """
    Trigger background processing for a file.

    This endpoint demonstrates how to properly spawn a background thread
    that writes to the database with correct timestamp handling.

    Request Body:
        {
            "filename": "example.csv",
            "use_buggy_version": false  // optional, default false
        }

    Returns:
        JSON response confirming the processing was started
    """
    data = request.get_json()

    if not data or "filename" not in data:
        return jsonify({
            "error": "Missing required field: filename"
        }), 400

    filename = data["filename"]
    use_buggy_version = data.get("use_buggy_version", False)

    # Spawn a background thread to simulate processing
    thread = threading.Thread(
        target=simulate_processing,
        args=(filename, use_buggy_version)
    )
    thread.start()

    logger.info(
        f"Started background processing for {filename} "
        f"(buggy={use_buggy_version})"
    )

    return jsonify({
        "message": f"Processing started for {filename}",
        "filename": filename,
        "using_buggy_version": use_buggy_version,
        "note": (
            "Using BUGGY version - timestamps will be NULL!"
            if use_buggy_version
            else "Using FIXED version - timestamps will be correct"
        )
    }), 202


@api.route("/history", methods=["GET"])
def get_history():
    """
    Retrieve all processing history records.

    This endpoint allows you to see all records created, including
    which ones have NULL timestamps (buggy) vs proper timestamps (fixed).

    Returns:
        JSON array of all processing history records
    """
    db = get_db_session()

    try:
        records = db.query(ProcessingHistory).order_by(
            ProcessingHistory.id.desc()
        ).all()

        return jsonify({
            "total": len(records),
            "records": [record.to_dict() for record in records]
        }), 200

    except Exception as e:
        logger.error(f"Error fetching history: {e}")
        return jsonify({
            "error": "Failed to fetch processing history"
        }), 500

    finally:
        db.close()


@api.route("/history/<int:record_id>", methods=["GET"])
def get_history_record(record_id):
    """
    Retrieve a specific processing history record.

    This endpoint allows you to inspect individual records to verify
    whether timestamps were properly set.

    Args:
        record_id: The ID of the record to retrieve

    Returns:
        JSON representation of the record
    """
    db = get_db_session()

    try:
        record = db.query(ProcessingHistory).filter(
            ProcessingHistory.id == record_id
        ).first()

        if not record:
            return jsonify({
                "error": f"Record {record_id} not found"
            }), 404

        return jsonify(record.to_dict()), 200

    except Exception as e:
        logger.error(f"Error fetching record {record_id}: {e}")
        return jsonify({
            "error": "Failed to fetch record"
        }), 500

    finally:
        db.close()
