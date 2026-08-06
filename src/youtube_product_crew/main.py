#!/usr/bin/env python
"""
Main entry point for YouTube Product Crew application.
"""

# Standard library imports
import os
from pathlib import Path
import sys
import warnings

# Third-party imports
from dotenv import load_dotenv

# Local application imports
from .constants import DEFAULT_HOST, DEFAULT_PORT, ENV_PORT, EXTERNAL_HOST
from .crew import YoutubeProductCrew
from .gui import launch_gui
from .logging_config import get_logger


# Load environment variables from .env file
env_path = Path(__file__).parent.parent.parent / ".env"
load_dotenv(dotenv_path=env_path)

# Suppress warnings
warnings.filterwarnings("ignore", category=SyntaxWarning, module="pysbd")

logger = get_logger(__name__)


def run() -> None:
    """
    Run the crew with default product.
    """
    product_name = 'Amazon Fire TV 65" Omni Mini-LED Series'
    inputs = {"product_name": product_name}

    try:
        result = YoutubeProductCrew(product_name=product_name).crew().kickoff(inputs=inputs)
        logger.info("Crew execution completed successfully!")
        logger.info("Check the 'output/' folder for generated files.")

    except FileNotFoundError as e:
        logger.error(f"Configuration file not found: {e}")
        raise RuntimeError(f"Configuration file not found: {e}") from e
    except ValueError as e:
        logger.error(f"Invalid input provided: {e}")
        raise
    except RuntimeError as e:
        logger.error(f"Crew execution failed: {e}")
        raise
    except Exception as e:
        logger.error(f"Unexpected error during crew execution: {e}")
        raise RuntimeError(f"An error occurred while running the crew: {e}") from e


def gui() -> None:
    """
    Launch the URL management GUI.
    Initializes databases and launches Gradio interface.
    """
    logger.info("🚀 Starting YouTube Product Crew URL Manager...")

    # Initialize databases before launching GUI
    try:
        # Add parent directory to path to import setup
        setup_path = Path(__file__).parent.parent.parent
        sys.path.insert(0, str(setup_path))
        from setup import setup_databases

        logger.info("🔧 Initializing databases...")
        setup_databases()
    except Exception as e:
        logger.warning(f"Could not initialize databases: {e}")
        logger.info("Databases will be created on first use.")

    logger.info("📱 Opening Gradio interface...")
    logger.info("⏹️  Press Ctrl+C to stop the server")

    # Determine server settings based on environment
    # If PORT env var is set (e.g., on Render), bind to 0.0.0.0 for external access
    # Otherwise, bind to 127.0.0.1 for local development
    port = os.environ.get(ENV_PORT)
    if port:
        try:
            server_port = int(port)
            # Validate port range (1-65535)
            if server_port < 1 or server_port > 65535:
                logger.warning(f"Invalid port number '{port}' (must be 1-65535), using default port {DEFAULT_PORT}")
                server_name = DEFAULT_HOST
                server_port = None
            else:
                server_name = EXTERNAL_HOST
                logger.info(f"🌐 External access mode (PORT={port})")
        except ValueError:
            logger.warning(f"Invalid port value '{port}' (not a number), using default port {DEFAULT_PORT}")
            server_name = DEFAULT_HOST
            server_port = None
            logger.info("🏠 Local development mode")
    else:
        server_name = DEFAULT_HOST
        server_port = None  # Will use default port
        logger.info("🏠 Local development mode")

    try:
        launch_gui(share=False, server_name=server_name, server_port=server_port)
    except KeyboardInterrupt:
        logger.info("👋 Shutting down URL Manager...")
    except Exception as e:
        logger.error(f"Error starting GUI: {e}")
        sys.exit(1)
