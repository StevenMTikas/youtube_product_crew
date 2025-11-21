"""
Logging configuration for YouTube Product Crew.
Provides centralized logging setup with consistent formatting.
"""

# Standard library imports
import logging
import sys
from pathlib import Path
from typing import Optional

# Local application imports
from .constants import LOG_DATE_FORMAT, LOG_FORMAT


def setup_logging(
    log_level: str = "INFO", log_file: Optional[str] = None, log_format: Optional[str] = None
) -> logging.Logger:
    """
    Set up logging configuration for the application.

    Args:
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_file: Optional path to log file. If None, logs only to console.
        log_format: Optional custom format string. If None, uses default format.

    Returns:
        Configured logger instance
    """
    # Convert string level to logging constant
    # Note: Config values are not used here to avoid circular import
    # Log level can be set via parameter or environment variable
    numeric_level = getattr(logging, log_level.upper(), logging.INFO)

    # Default format - use constant (config loading would cause circular import)
    if log_format is None:
        log_format = LOG_FORMAT

    # Use constant for date format (config loading would cause circular import)
    # Create formatter
    formatter = logging.Formatter(log_format, datefmt=LOG_DATE_FORMAT)

    # Get root logger
    logger = logging.getLogger("youtube_product_crew")
    logger.setLevel(numeric_level)

    # Remove existing handlers to avoid duplicates
    logger.handlers.clear()

    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(numeric_level)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    # File handler (if specified)
    if log_file:
        log_path = Path(log_file)
        try:
            # Create log directory if it doesn't exist
            log_path.parent.mkdir(parents=True, exist_ok=True)
        except PermissionError as e:
            # Log to console if we can't create log directory
            logger.warning(f"Permission denied creating log directory '{log_path.parent}': {e}")
            logger.warning("Falling back to console-only logging")
            return logger
        except OSError as e:
            # Log to console if there's an OS error creating log directory
            logger.warning(f"OS error creating log directory '{log_path.parent}': {e}")
            logger.warning("Falling back to console-only logging")
            return logger

        try:
            file_handler = logging.FileHandler(log_file, encoding="utf-8")
            file_handler.setLevel(numeric_level)
            file_handler.setFormatter(formatter)
            logger.addHandler(file_handler)
        except PermissionError as e:
            # Log to console if we can't write to log file
            logger.warning(f"Permission denied creating log file '{log_file}': {e}")
            logger.warning("Falling back to console-only logging")
        except OSError as e:
            # Log to console if there's an OS error creating log file
            logger.warning(f"OS error creating log file '{log_file}': {e}")
            logger.warning("Falling back to console-only logging")

    # Prevent propagation to root logger
    logger.propagate = False

    return logger


def get_logger(name: Optional[str] = None) -> logging.Logger:
    """
    Get a logger instance for a specific module.

    Args:
        name: Module name (e.g., __name__). If None, returns root logger.

    Returns:
        Logger instance
    """
    if name:
        return logging.getLogger(f"youtube_product_crew.{name}")
    return logging.getLogger("youtube_product_crew")


# Initialize default logging on import
_default_logger = setup_logging()
