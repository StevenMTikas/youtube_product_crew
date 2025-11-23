"""
Utility functions for YouTube Product Crew.
"""

# Standard library imports
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

# Local application imports
from .constants import (
    BACKGROUND_DIR,
    BACKGROUND_FILE_SUFFIX,
    BACKGROUND_SECTIONS,
    DELIVERABLE_DIR,
    DELIVERABLE_FILE_SUFFIX,
    DELIVERABLE_SECTIONS,
    OUTPUT_DIR,
)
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


def slugify_product_name(product_name: str) -> str:
    """
    Convert product name to a filesystem-friendly slug.

    Args:
        product_name: Raw product name input.

    Returns:
        Slugified string safe for file names.
    """
    if not product_name or not product_name.strip():
        return "product"

    slug = re.sub(r"[^a-z0-9]+", "_", product_name.strip().lower())
    slug = slug.strip("_")
    return slug or "product"


def get_background_dir() -> Path:
    """
    Ensure and return the background output directory.

    Returns:
        Path to the background directory.
    """
    background_path = get_project_root() / BACKGROUND_DIR
    try:
        background_path.mkdir(parents=True, exist_ok=True)
    except PermissionError as exc:
        logger.error(f"Permission denied creating background directory '{background_path}': {exc}")
        raise
    except OSError as exc:
        logger.error(f"OS error creating background directory '{background_path}': {exc}")
        raise
    return background_path


def get_background_file_path(product_name: str) -> Path:
    """
    Build the background file path for a given product name.

    Args:
        product_name: Product name provided by the user.

    Returns:
        Path to the background markdown file.
    """
    slug = slugify_product_name(product_name)
    return get_background_dir() / f"{slug}{BACKGROUND_FILE_SUFFIX}"


def compile_background_file(product_name: str) -> Path:
    """
    Compile individual research and image outputs into a single background file.

    Args:
        product_name: Name of the product executed by the crew.

    Returns:
        Path to the compiled background file.
    """
    background_file = get_background_file_path(product_name)
    with open(background_file, "w", encoding="utf-8") as destination:
        for section_key, title, filename in BACKGROUND_SECTIONS:
            source_path = Path(get_output_dir()) / filename

            if source_path.exists():
                try:
                    content = source_path.read_text(encoding="utf-8").strip()
                except (OSError, UnicodeError) as exc:
                    logger.warning(f"Error reading '{source_path}': {exc}")
                    content = ""

                if content:
                    destination.write(f"## {title}\n\n{content}\n\n")
                else:
                    destination.write(f"## {title}\n\n(No content generated.)\n\n")

                try:
                    source_path.unlink()
                except OSError as exc:
                    logger.warning(f"Could not remove source file '{source_path}': {exc}")
            else:
                destination.write(f"## {title}\n\n(No content generated.)\n\n")

    logger.info(f"Compiled background insights saved to: {background_file}")
    return background_file


def cleanup_background_source_files() -> None:
    """
    Remove individual research and image files once background file is created.

    Silently ignores missing files.
    """
    for _, _, filename in BACKGROUND_SECTIONS:
        source_path = Path(get_output_dir()) / filename
        if source_path.exists():
            try:
                source_path.unlink()
            except OSError as exc:
                logger.warning(f"Could not remove background source file '{source_path}': {exc}")


def ensure_background_filename(product_name: str, background_file: Path) -> Path:
    """
    Ensure the background file uses the slugified product name.

    Args:
        product_name: Product name entered via GUI/CLI.
        background_file: Path returned by compile_background_file.

    Returns:
        Path to the (possibly renamed) background file.
    """
    desired_path = get_background_file_path(product_name)

    try:
        if background_file.resolve() == desired_path.resolve():
            return background_file
    except OSError:
        # Could not resolve path (e.g., file removed). Attempt rename regardless.
        pass

    desired_path.write_text(background_file.read_text(encoding="utf-8"), encoding="utf-8")

    try:
        background_file.unlink()
    except OSError as exc:
        logger.warning(f"Could not remove old background file '{background_file}': {exc}")

    return desired_path


def get_deliverable_dir() -> Path:
    """Return deliverable output directory (output folder)."""
    output_path = Path(get_output_dir())
    output_path.mkdir(parents=True, exist_ok=True)
    return output_path


def get_deliverable_file_path(product_name: str) -> Path:
    """Build the deliverable file path for a given product name."""
    slug = slugify_product_name(product_name)
    return get_deliverable_dir() / f"{slug}{DELIVERABLE_FILE_SUFFIX}"


def persist_deliverable_sources(sections: Dict[str, Any]) -> None:
    """Persist deliverable components to their individual files."""
    for section_key, _, filename in DELIVERABLE_SECTIONS:
        if section_key not in sections:
            continue

        content = sections.get(section_key)
        if content is None:
            continue

        try:
            output_path = Path(get_output_dir()) / filename
            output_path.write_text(str(content), encoding="utf-8")
        except (OSError, UnicodeError) as exc:
            logger.warning(f"Failed to write deliverable source '{filename}': {exc}")


def compile_deliverable_file(product_name: str) -> Path:
    """Compile title/keywords/description/script into product deliverable file."""
    deliverable_file = get_deliverable_file_path(product_name)

    with open(deliverable_file, "w", encoding="utf-8") as destination:
        for _, title, filename in DELIVERABLE_SECTIONS:
            source_path = Path(get_output_dir()) / filename
            if source_path.exists():
                try:
                    content = source_path.read_text(encoding="utf-8").strip()
                except (OSError, UnicodeError) as exc:
                    logger.warning(f"Error reading '{source_path}': {exc}")
                    content = ""
            else:
                content = ""

            destination.write(f"## {title}\n\n")
            destination.write(f"{content or '(No content generated.)'}\n\n")

    logger.info(f"Compiled deliverable saved to: {deliverable_file}")
    return deliverable_file


def cleanup_deliverable_source_files() -> None:
    """Remove deliverable component files."""
    for _, _, filename in DELIVERABLE_SECTIONS:
        source_path = Path(get_output_dir()) / filename
        if source_path.exists():
            try:
                source_path.unlink()
            except OSError as exc:
                logger.warning(f"Could not remove deliverable source file '{source_path}': {exc}")


def ensure_deliverable_filename(product_name: str, deliverable_file: Path) -> Path:
    """Ensure deliverable file uses slugged product name."""
    desired_path = get_deliverable_file_path(product_name)

    try:
        if deliverable_file.resolve() == desired_path.resolve():
            return deliverable_file
    except OSError:
        pass

    desired_path.write_text(deliverable_file.read_text(encoding="utf-8"), encoding="utf-8")

    try:
        deliverable_file.unlink()
    except OSError as exc:
        logger.warning(f"Could not remove old deliverable file '{deliverable_file}': {exc}")

    return desired_path


def persist_background_sources(sections: Dict[str, Any]) -> None:
    """
    Persist background source content to their respective output files.

    Args:
        sections: Mapping of section keys to content strings.
    """
    for section_key, _, filename in BACKGROUND_SECTIONS:
        if section_key not in sections:
            continue

        content = sections.get(section_key)
        if content is None:
            continue

        try:
            output_path = Path(get_output_dir()) / filename
            output_path.write_text(str(content), encoding="utf-8")
        except (OSError, UnicodeError) as exc:
            logger.warning(f"Failed to write background source '{filename}': {exc}")
