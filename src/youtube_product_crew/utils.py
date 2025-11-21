"""
Utility functions for YouTube Product Crew.
"""

# Standard library imports
from pathlib import Path
from typing import Any, Dict, List, Optional

# Local application imports
from .constants import OUTPUT_DIR
from .logging_config import get_logger

logger = get_logger(__name__)


def get_project_root() -> Path:
    """
    Get the absolute path to the project root directory.

    Returns:
        Path object pointing to the project root (where pyproject.toml is located)
        
    Raises:
        FileNotFoundError: When the project root directory does not exist.
        OSError: When there's an operating system error resolving the path.
    """
    # Navigate from this file's location to project root by going up 3 directory levels
    # (src/youtube_product_crew/ -> src/ -> project root) to ensure consistent
    # path resolution regardless of where the script is executed from
    try:
        project_root = Path(__file__).parent.parent.parent.resolve()
        
        # Validate that the path exists
        if not project_root.exists():
            error_msg = f"Project root directory does not exist: {project_root}"
            logger.error(error_msg)
            raise FileNotFoundError(error_msg)
        
        # Validate that it's a directory
        if not project_root.is_dir():
            error_msg = f"Project root path is not a directory: {project_root}"
            logger.error(error_msg)
            raise NotADirectoryError(error_msg)
        
        logger.debug(f"Project root resolved to: {project_root}")
        return project_root
    except (OSError, ValueError) as e:
        error_msg = f"Error resolving project root path: {e}"
        logger.error(error_msg)
        raise OSError(error_msg) from e


def get_output_dir(subdir: str = "") -> str:
    """
    Get the absolute path to the output directory in the project root.

    Args:
        subdir: Optional subdirectory within output/ (e.g., "images")

    Returns:
        Absolute path string to the output directory
        
    Raises:
        PermissionError: When the directory cannot be created due to insufficient permissions.
        OSError: When there's an operating system error creating the directory.
    """
    output_path = get_project_root() / OUTPUT_DIR

    if subdir:
        output_path = output_path / subdir

    # Create directory structure if missing to prevent FileNotFoundError when writing
    # output files, using parents=True to create intermediate directories as needed
    try:
        output_path.mkdir(parents=True, exist_ok=True)
    except PermissionError as e:
        logger.error(f"Permission denied creating output directory '{output_path}': {e}")
        raise PermissionError(f"Cannot create output directory '{output_path}': permission denied") from e
    except OSError as e:
        logger.error(f"OS error creating output directory '{output_path}': {e}")
        raise OSError(f"Error creating output directory '{output_path}': {e}") from e

    return str(output_path)


def normalize_keywords(keywords: str) -> Optional[str]:
    """
    Normalize keywords by removing extra spaces and converting to lowercase.

    Args:
        keywords: Comma-separated keywords string

    Returns:
        Normalized keywords string, or None if input is empty
    """
    if keywords is None or not keywords.strip():
        return None

    return ", ".join([k.strip().lower() for k in keywords.split(",") if k.strip()])


def validate_required_fields(fields: Dict[str, Any], required: List[str]) -> tuple[bool, str]:
    """
    Validate that required fields are present and not empty.

    Args:
        fields: Dictionary of field names to values
        required: List of required field names

    Returns:
        Tuple of (is_valid, error_message)
    """
    for field in required:
        if (
            field not in fields
            or fields[field] is None
            or not str(fields[field]).strip()
        ):
            return False, f"{field.replace('_', ' ').title()} is required"

    return True, ""


def format_error(message: str) -> str:
    """Format an error message with emoji."""
    return f"❌ Error: {message}"


def format_success(message: str) -> str:
    """Format a success message with emoji."""
    return f"✅ {message}"


def format_warning(message: str) -> str:
    """Format a warning message with emoji."""
    return f"⚠️  {message}"
