#!/usr/bin/env python
"""
Web service entry point for deployment (Hugging Face Spaces, etc.).
Initializes databases and launches Gradio GUI.
"""

import os
import sys
import warnings
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file (if it exists)
env_path = Path(__file__).parent / ".env"
if env_path.exists():
    load_dotenv(dotenv_path=env_path)

# Add src directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

warnings.filterwarnings("ignore", category=SyntaxWarning, module="pysbd")

from youtube_product_crew.logging_config import get_logger

logger = get_logger(__name__)


def initialize_databases():
    """Initialize databases on startup."""
    try:
        from setup import setup_databases

        logger.info("🔧 Initializing databases...")
        if setup_databases():
            logger.info("✅ Databases initialized successfully!")
            return True
        else:
            logger.warning("Database initialization completed with warnings")
            return False
    except Exception as e:
        logger.error(f"Error initializing databases: {e}")
        # Continue anyway - databases will be created on first use
        return False


def main():
    """Main entry point for web service."""
    # Get PORT from environment (Render provides this)
    port = int(os.environ.get("PORT", 7860))

    logger.info("🚀 Starting YouTube Product Crew Web Service...")
    logger.info(f"📡 Server will bind to 0.0.0.0:{port}")

    # Initialize databases
    initialize_databases()

    # Import and launch GUI
    from youtube_product_crew.gui import launch_gui

    try:
        # Launch Gradio GUI bound to 0.0.0.0 for external access
        launch_gui(share=False, server_name="0.0.0.0", server_port=port)
    except KeyboardInterrupt:
        logger.info("👋 Shutting down web service...")
    except Exception as e:
        logger.error(f"Error starting web service: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
