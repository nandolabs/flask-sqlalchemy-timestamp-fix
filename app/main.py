"""
Flask application entry point.

This module initializes the Flask application, sets up logging,
initializes the database, and registers API routes.
"""

import logging
import os
from flask import Flask
from app.db import init_db
from app.routes import api

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)


def create_app():
    """
    Flask application factory.

    Creates and configures the Flask application instance with all
    necessary setup including database initialization and route registration.

    Returns:
        Flask: Configured Flask application instance
    """
    app = Flask(__name__)

    # Load configuration from environment
    app.config["DATABASE_URL"] = os.getenv(
        "DATABASE_URL",
        "postgresql://postgres:postgres@localhost:5432/flask_timestamp_db"
    )

    # Initialize database
    logger.info("Initializing database...")
    init_db()
    logger.info("Database initialized successfully")

    # Register blueprints
    app.register_blueprint(api)
    logger.info("API routes registered")

    # Log all registered routes
    logger.info("Available routes:")
    for rule in app.url_map.iter_rules():
        logger.info(f"  {rule.endpoint}: {rule.rule} [{', '.join(rule.methods)}]")

    return app


if __name__ == "__main__":
    app = create_app()

    # Run the development server
    port = int(os.getenv("PORT", 5000))
    debug = os.getenv("FLASK_DEBUG", "False").lower() == "true"

    logger.info(f"Starting Flask server on port {port} (debug={debug})")
    app.run(host="0.0.0.0", port=port, debug=debug)
