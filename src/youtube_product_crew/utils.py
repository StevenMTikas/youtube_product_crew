"""
Utility functions for YouTube Product Crew.
"""
from pathlib import Path


def get_project_root() -> Path:
    """
    Get the absolute path to the project root directory.

    Returns:
        Path object pointing to the project root (where pyproject.toml is located)
    """
    # Start from this file's location and go up to the project root
    # utils.py is in src/youtube_product_crew/, so go up 3 levels
    return Path(__file__).parent.parent.parent


def get_output_dir(subdir: str = "") -> str:
    """
    Get the absolute path to the output directory in the project root.

    Args:
        subdir: Optional subdirectory within output/ (e.g., "images")

    Returns:
        Absolute path string to the output directory
    """
    output_path = get_project_root() / "output"

    if subdir:
        output_path = output_path / subdir

    # Create directory if it doesn't exist
    output_path.mkdir(parents=True, exist_ok=True)

    return str(output_path)


def normalize_keywords(keywords: str) -> str:
    """
    Normalize keywords by removing extra spaces and converting to lowercase.
    
    Args:
        keywords: Comma-separated keywords string
        
    Returns:
        Normalized keywords string
    """
    if not keywords:
        return None
    
    return ', '.join([k.strip().lower() for k in keywords.split(',') if k.strip()])


def validate_required_fields(fields: dict, required: list) -> tuple[bool, str]:
    """
    Validate that required fields are present and not empty.
    
    Args:
        fields: Dictionary of field names to values
        required: List of required field names
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    for field in required:
        if field not in fields or not fields[field] or not str(fields[field]).strip():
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

