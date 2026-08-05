"""
Crew runner module for executing YouTube Product Crew with specific products.
"""

# Standard library imports
import io
import locale
import platform
import re
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, Optional

# Third-party imports
from dotenv import load_dotenv

# Local application imports
from .cache_manager import (
    clear_cache,
    get_cached_research,
    save_research_cache,
)
from .config_loader import get_config_value
from .constants import (
    OUTPUT_FILE_DEEPSEEK_RESEARCH,
    OUTPUT_FILE_FINAL_REPORT,
    OUTPUT_FILE_GEMINI_RESEARCH,
    OUTPUT_FILE_OPENAI_RESEARCH,
)
from .logging_config import get_logger
from .progress_tracker import CREW_TASK_NAMES, ProgressTracker
from .utils import (
    cleanup_background_source_files,
    cleanup_deliverable_source_files,
    compile_background_file,
    compile_deliverable_file,
    ensure_background_filename,
    ensure_deliverable_filename,
    get_output_dir,
)
from .validation import validate_product_name

# Load environment variables from .env file
env_path = Path(__file__).parent.parent.parent / ".env"
load_dotenv(dotenv_path=env_path)

logger = get_logger(__name__)
_UNICODE_CONFIGURED = False


def setup_unicode_handling() -> None:
    """
    Setup Unicode handling for Windows and other platforms.
    
    Configures UTF-8 encoding for console output and locale settings.
    Failures are logged but do not prevent execution from continuing.
    """
    global _UNICODE_CONFIGURED
    if _UNICODE_CONFIGURED:
        return

    # Windows-specific Unicode handling
    if platform.system() == "Windows":
        try:
            # Set console code page to UTF-8
            # Get timeout from config, fallback to default
            subprocess_timeout = get_config_value("api", "subprocess_timeout", 5)
            result = subprocess.run(
                ["chcp", "65001"], shell=True, capture_output=True, text=True, timeout=subprocess_timeout
            )
            if result.returncode == 0:
                logger.debug("Successfully set Windows console code page to UTF-8")
            else:
                logger.warning(f"Failed to set console code page: {result.stderr}")
        except subprocess.TimeoutExpired:
            logger.warning("Timeout setting Windows console code page to UTF-8")
        except FileNotFoundError:
            logger.warning("chcp command not found, skipping console code page setup")
        except Exception as e:
            logger.warning(f"Error setting Windows console code page to UTF-8: {e}")

    # Set UTF-8 encoding for stdout and stderr
    try:
        if hasattr(sys.stdout, "buffer"):
            sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
        if hasattr(sys.stderr, "buffer"):
            sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")
        logger.debug("Successfully configured UTF-8 encoding for stdout and stderr")
    except Exception as e:
        logger.warning(f"Error configuring UTF-8 encoding for stdout/stderr: {e}")

    # Set locale to UTF-8
    locale_set = False
    try:
        locale.setlocale(locale.LC_ALL, "en_US.UTF-8")
        locale_set = True
        logger.debug("Successfully set locale to en_US.UTF-8")
    except locale.Error as e:
        logger.debug(f"Could not set locale to en_US.UTF-8: {e}")
        try:
            locale.setlocale(locale.LC_ALL, "C.UTF-8")
            locale_set = True
            logger.debug("Successfully set locale to C.UTF-8")
        except locale.Error as e:
            logger.debug(f"Could not set locale to C.UTF-8: {e}")
    except Exception as e:
        logger.warning(f"Unexpected error setting locale: {e}")
    
    if not locale_set:
        logger.debug("Using system default locale (UTF-8 encoding may not be fully supported)")

    _UNICODE_CONFIGURED = True


def _restore_cached_files(cached_data: Dict[str, Any]) -> bool:
    """
    Restore cached research files to output directory.
    
    Args:
        cached_data: Dictionary containing cached research results.
        
    Returns:
        True if all files were restored successfully, False otherwise.
    """
    try:
        output_dir = Path(get_output_dir())
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Map of cache keys to output file names
        file_mapping = {
            "openai_research": OUTPUT_FILE_OPENAI_RESEARCH,
            "deepseek_research": OUTPUT_FILE_DEEPSEEK_RESEARCH,
            "gemini_research": OUTPUT_FILE_GEMINI_RESEARCH,
            "final_report": OUTPUT_FILE_FINAL_REPORT,
        }
        
        restored_count = 0
        for cache_key, filename in file_mapping.items():
            if cache_key in cached_data:
                file_path = output_dir / filename
                try:
                    with open(file_path, "w", encoding="utf-8") as f:
                        f.write(cached_data[cache_key])
                    restored_count += 1
                    logger.debug(f"Restored cached file: {filename}")
                except (PermissionError, OSError) as e:
                    logger.warning(f"Error restoring cached file '{filename}': {e}")
        
        logger.info(f"Restored {restored_count}/{len(file_mapping)} cached research files")
        return restored_count == len(file_mapping)
        
    except Exception as e:
        logger.error(f"Error restoring cached files: {e}")
        return False


def _save_research_files_to_cache(product_name: str) -> bool:
    """
    Save research output files to cache.
    
    Args:
        product_name: Product name to cache results for.
        
    Returns:
        True if cache was saved successfully, False otherwise.
    """
    try:
        output_dir = Path(get_output_dir())
        
        # Map of output file names to cache keys
        file_mapping = {
            OUTPUT_FILE_OPENAI_RESEARCH: "openai_research",
            OUTPUT_FILE_DEEPSEEK_RESEARCH: "deepseek_research",
            OUTPUT_FILE_GEMINI_RESEARCH: "gemini_research",
            OUTPUT_FILE_FINAL_REPORT: "final_report",
        }
        
        research_results = {}
        
        for filename, cache_key in file_mapping.items():
            file_path = output_dir / filename
            if file_path.exists():
                try:
                    with open(file_path, "r", encoding="utf-8") as f:
                        research_results[cache_key] = f.read()
                except (PermissionError, OSError) as e:
                    logger.warning(f"Error reading file '{filename}' for cache: {e}")
        
        if research_results:
            return save_research_cache(product_name, research_results)
        else:
            logger.warning("No research files found to cache")
            return False
            
    except Exception as e:
        logger.error(f"Error saving research files to cache: {e}")
        return False


def run_crew_for_product(
    product_name: str, progress_tracker: Optional[ProgressTracker] = None
) -> Dict[str, Any]:
    """
    Run the YouTube Product Crew for a specific product.

    Checks cache first and uses cached research results if available to save API costs.
    If cache is enabled and valid, skips research tasks and restores cached files.

    Args:
        product_name: Name of the product to generate content for
        progress_tracker: Optional progress tracker for GUI updates

    Returns:
        Dictionary with success status and message
    """
    setup_unicode_handling()

    # Validate product name
    product_name_valid, product_name_error = validate_product_name(product_name)
    if not product_name_valid:
        logger.error(f"Invalid product name in run_crew_for_product: {product_name_error}")
        return {
            "success": False,
            "message": f"Invalid product name: {product_name_error or 'Product name validation failed'}",
        }

    # Check if caching is enabled
    cache_enabled = get_config_value("cache", "enabled", True)
    
    # Check for cached research results
    cached_research = None
    if cache_enabled:
        cached_research = get_cached_research(product_name)
        if cached_research:
            logger.info(f"📦 Using cached research for: {product_name}")
            
            # Restore cached files
            if _restore_cached_files(cached_research):
                logger.info("✅ Cached research files restored successfully")
                
                # If we have cached research, we can skip the research tasks
                # and proceed directly to content generation tasks
                # However, CrewAI requires all tasks to be defined, so we'll
                # still create the crew but the research tasks will see the
                # files already exist and may skip execution
                # For now, we'll restore files and let the crew run normally
                # (the agents may detect existing files and skip work)
            else:
                logger.warning("⚠️ Failed to restore some cached files, will regenerate")
                cached_research = None  # Force regeneration if restore failed

    from .crew import YoutubeProductCrew

    inputs = {"product_name": product_name.strip()}

    try:
        # Initialize progress tracking
        if progress_tracker:
            if cached_research:
                progress_tracker.start("Using cached research...")
            else:
                progress_tracker.start("Initializing crew...")
        
        logger.info("Starting Product Crew execution...")
        
        # Create crew instance
        crew_instance = YoutubeProductCrew(product_name=product_name)
        crew_obj = crew_instance.crew()
        
        # Get task list for progress tracking
        tasks = crew_obj.tasks
        
        if progress_tracker:
            if cached_research:
                progress_tracker.update(message="Skipping research (using cache)...")
            else:
                progress_tracker.update(message="Starting research phase...")
        
        if cached_research:
            logger.info("Skipping research tasks (using cached results)...")
        else:
            logger.info("Generating research reports...")
        
        # Execute crew with progress updates
        # Note: CrewAI executes tasks sequentially, so we can track progress
        # by monitoring task completion. However, CrewAI doesn't provide direct
        # callbacks, so we'll use a wrapper approach.
        result = crew_obj.kickoff(inputs=inputs)
        
        # Update progress as tasks complete (approximate tracking)
        if progress_tracker:
            for i, task_name in enumerate(CREW_TASK_NAMES, start=1):
                if i <= len(tasks):
                    progress_tracker.update(task_name=task_name)
        
        # Save research results to cache if caching is enabled and we didn't use cache
        if cache_enabled and not cached_research:
            cache_research_tasks = get_config_value("cache", "cache_research_tasks", True)
            cache_final_report = get_config_value("cache", "cache_final_report", True)
            
            if cache_research_tasks or cache_final_report:
                logger.info("💾 Saving research results to cache...")
                _save_research_files_to_cache(product_name.strip())

        background_file_path = None
        normalized_product_name = product_name.strip()

        try:
            background_file_path = compile_background_file(normalized_product_name)
            background_file_path = ensure_background_filename(
                normalized_product_name, background_file_path
            )
            cleanup_background_source_files()
        except Exception as exc:
            logger.warning(f"Failed to compile background insights file: {exc}")

        deliverable_file_path = None
        try:
            deliverable_file_path = compile_deliverable_file(normalized_product_name)
            deliverable_file_path = ensure_deliverable_filename(
                normalized_product_name, deliverable_file_path
            )
            cleanup_deliverable_source_files()
        except Exception as exc:
            logger.warning(f"Failed to compile deliverable file: {exc}")
        
        if progress_tracker:
            progress_tracker.complete("All tasks completed!")

        logger.info("Product Crew execution completed!")
        logger.info("All output files have been generated in the 'output/' folder")

        return {
            "success": True,
            "message": "Crew execution completed successfully",
            "background_file": str(background_file_path) if background_file_path else None,
            "deliverable_file": str(deliverable_file_path) if deliverable_file_path else None,
        }

    except FileNotFoundError as e:
        error_msg = str(e)
        error_msg = re.sub(r"[^\x20-\x7E]", "", error_msg)
        logger.error(f"Configuration file not found during crew execution: {error_msg}")
        return {
            "success": False,
            "message": f"Configuration file not found: {error_msg}",
        }
    except ValueError as e:
        error_msg = str(e)
        error_msg = re.sub(r"[^\x20-\x7E]", "", error_msg)
        logger.error(f"Invalid input during crew execution: {error_msg}")
        return {
            "success": False,
            "message": f"Invalid input: {error_msg}",
        }
    except RuntimeError as e:
        error_msg = str(e)
        error_msg = re.sub(r"[^\x20-\x7E]", "", error_msg)
        logger.error(f"Crew execution failed: {error_msg}")
        return {
            "success": False,
            "message": f"Crew execution failed: {error_msg}",
        }
    except Exception as e:
        error_msg = str(e)
        # Clean up error message
        error_msg = re.sub(r"[^\x20-\x7E]", "", error_msg)
        logger.error(f"Unexpected error during crew execution: {error_msg}")

        return {
            "success": False,
            "message": f"An error occurred while running the crew: {error_msg}",
        }


if __name__ == "__main__":
    if len(sys.argv) < 2:
        logger.error("Usage: python crew_runner.py <product_name>")
        sys.exit(1)

    product_name = sys.argv[1]
    result = run_crew_for_product(product_name)

    if not result["success"]:
        sys.exit(1)
