"""
Crew execution handlers for the Gradio GUI.

This module provides functions for executing the YouTube Product Crew workflow
via the GUI interface, including running the crew with affiliate links and
managing form state.

Note on Return Values:
    Functions in this module return strings for display in the Gradio interface.
    Success messages are formatted with format_success(), error messages with
    format_error(). This pattern is intentional for GUI integration and allows
    errors to be displayed to users without raising exceptions.
"""

# Standard library imports
import asyncio
from typing import AsyncGenerator, Callable, Generator, Optional, Tuple

# Third-party imports
import gradio as gr

# Local application imports
from .affiliate_database import affiliate_db_manager
from .async_crew_runner import run_crew_hybrid
from .logging_config import get_logger
from .progress_tracker import ProgressTracker
from .utils import format_error, format_success, format_warning
from .validation import (
    validate_affiliate_url,
    validate_category,
    validate_description,
    validate_product_name,
)

logger = get_logger(__name__)


def reset_form() -> Tuple[str, str, str, str, str]:
    """
    Reset all form fields to empty values.
    
    Used by the GUI to clear form fields when the reset button is clicked.
    
    Returns:
        Tuple of five empty strings corresponding to the form fields:
        (product_name, affiliate_url, product_description, category, output)
    """
    return "", "", "", "", ""


def run_crew_with_affiliate_link(
    product_name: str,
    affiliate_url: str,
    product_description: str,
    category: str,
    progress: gr.Progress = None,
) -> Generator[str, None, None]:
    """
    Run the YouTube Product Crew with a specific product and add affiliate link.
    
    This function performs two main operations:
    1. Adds the affiliate link to the database (if not already present)
    2. Runs the full YouTube Product Crew workflow to generate content
    
    Uses Gradio progress tracking to show real-time progress during execution.
    All output files are saved to the 'output/' folder.
    
    Args:
        product_name: Name of the product to generate content for. Must be non-empty.
        affiliate_url: Affiliate URL for the product. Must be non-empty.
        product_description: Optional description of the product.
        category: Optional category for the product.
        progress: Gradio Progress object for tracking execution progress.
        
    Yields:
        Progress updates as formatted strings containing:
        - Success/warning messages for affiliate link addition
        - Progress updates during crew execution
        - Success/error messages for crew execution
        - List of generated output files
        - Error messages if validation fails or execution errors occur
    """
    try:
        # Validate required inputs
        product_name_valid, product_name_error = validate_product_name(product_name)
        if not product_name_valid:
            yield format_error(product_name_error or "Invalid product name")
            return

        affiliate_url_valid, affiliate_url_error = validate_affiliate_url(affiliate_url)
        if not affiliate_url_valid:
            yield format_error(affiliate_url_error or "Invalid affiliate URL")
            return
        
        # Validate optional inputs if provided
        if product_description and product_description.strip():
            description_valid, description_error = validate_description(product_description, "Product description")
            if not description_valid:
                yield format_error(description_error or "Invalid product description")
                return
        
        if category and category.strip():
            category_valid, category_error = validate_category(category)
            if not category_valid:
                yield format_error(category_error or "Invalid category")
                return

        # Initialize progress tracking
        progress_tracker = None
        if progress:
            def progress_callback(current: int, total: int, message: str) -> None:
                """Callback for progress updates."""
                if progress:
                    progress(current / total, desc=message)
            
            progress_tracker = ProgressTracker(progress_callback=progress_callback)
        
        result_messages = []
        yield "🚀 Starting crew execution...\n\n"

        # Step 1: Add affiliate link to database
        try:
            if progress:
                progress(0.05, desc="Adding affiliate link to database...")
            
            affiliate_link = affiliate_db_manager.add_affiliate_link(
                product_name=product_name.strip(),
                affiliate_url=affiliate_url.strip(),
                product_description=product_description.strip() if product_description else None,
                category=category.strip() if category else None,
            )
            success_msg = format_success(
                f"✅ Added affiliate link: {affiliate_link.product_name} (ID: {affiliate_link.id})"
            )
            result_messages.append(success_msg)
            yield "\n".join(result_messages) + "\n\n"
        except Exception as e:
            logger.warning(f"Could not add affiliate link: {e}")
            warning_msg = format_warning(f"⚠️ Could not add affiliate link: {str(e)}")
            result_messages.append(warning_msg)
            yield "\n".join(result_messages) + "\n\n"

        # Step 2: Run the Product Crew
        try:
            from .crew_runner import run_crew_for_product

            yield "\n".join(result_messages) + "\n\n🎬 Running Product Crew...\n\n"
            
            # Run crew with progress tracking
            result = run_crew_for_product(
                product_name.strip(),
                progress_tracker=progress_tracker,
            )

            if result.get("success", False):
                result_messages.append(
                    format_success(f"✅ Ran Product Crew for: {product_name.strip()}")
                )
                result_messages.append("\n📁 Output files generated:")
                result_messages.append("   • script.md - YouTube video script")
                result_messages.append("   • keywords.md - SEO keywords and tags")
                result_messages.append("   • title.md - Video title options")
                result_messages.append("   • description.md - Video description")

                background_file = result.get("background_file")
                if background_file:
                    result_messages.append(
                        f"   • Background insights: {background_file}"
                    )

                result_messages.append("\n🎬 Your YouTube content is ready!")
            else:
                logger.error(f"Product Crew execution failed: {result.get('message', 'Unknown error')}")
                result_messages.append(
                    format_error(f"❌ Running Product Crew: {result.get('message', 'Unknown error')}")
                )

        except Exception as e:
            logger.error(f"Error running Product Crew: {e}")
            result_messages.append(format_error(f"❌ Running Product Crew: {str(e)}"))

        yield "\n".join(result_messages)

    except Exception as e:
        logger.error(f"Unexpected error in run_crew_with_affiliate_link: {e}")
        yield format_error(f"❌ Unexpected error: {str(e)}")


async def run_crew_with_affiliate_link_async(
    product_name: str,
    affiliate_url: str,
    product_description: str,
    category: str,
    progress_callback: Optional[Callable[[int, int, str], None]] = None,
) -> AsyncGenerator[str, None]:
    """
    Run the Product Crew asynchronously with affiliate link support.

    Args:
        product_name: Name of the product to generate content for.
        affiliate_url: Affiliate link associated with the product.
        product_description: Optional description of the product.
        category: Optional product category.
        progress_callback: Optional callback invoked with (current, total, message)
            to keep the GUI responsive during async execution.

    Yields:
        Formatted status updates for display in the GUI.
    """

    def _validate_optional_field(
        value: str, validator: Callable[[str], Tuple[bool, Optional[str]]], label: str
    ) -> Optional[str]:
        """Validate optional text input if present."""
        if value and value.strip():
            valid, error = validator(value)
            if not valid:
                return error or f"Invalid {label}"
        return None

    try:
        product_name_valid, product_name_error = validate_product_name(product_name)
        if not product_name_valid:
            yield format_error(product_name_error or "Invalid product name")
            return

        affiliate_url_valid, affiliate_url_error = validate_affiliate_url(affiliate_url)
        if not affiliate_url_valid:
            yield format_error(affiliate_url_error or "Invalid affiliate URL")
            return

        description_error = _validate_optional_field(
            product_description, lambda value: validate_description(value, "Product description"), "product description"
        )
        if description_error:
            yield format_error(description_error)
            return

        category_error = _validate_optional_field(category, validate_category, "category")
        if category_error:
            yield format_error(category_error)
            return

        result_messages = []
        yield "🚀 Starting crew execution (async)...\n\n"

        try:
            affiliate_link = affiliate_db_manager.add_affiliate_link(
                product_name=product_name.strip(),
                affiliate_url=affiliate_url.strip(),
                product_description=product_description.strip() if product_description else None,
                category=category.strip() if category else None,
            )
            success_msg = format_success(
                f"✅ Added affiliate link: {affiliate_link.product_name} (ID: {affiliate_link.id})"
            )
            result_messages.append(success_msg)
            yield "\n".join(result_messages) + "\n\n"
        except Exception as exc:
            logger.warning(f"Could not add affiliate link asynchronously: {exc}")
            warning_msg = format_warning(f"⚠️ Could not add affiliate link: {str(exc)}")
            result_messages.append(warning_msg)
            yield "\n".join(result_messages) + "\n\n"

        current_progress = 0
        total_progress = 0
        current_message = "Initializing crew execution..."

        def tracker_callback(current: int, total: int, message: str) -> None:
            nonlocal current_progress, total_progress, current_message
            current_progress = current
            total_progress = total
            current_message = message

        progress_tracker = ProgressTracker(progress_callback=tracker_callback)
        total_progress = progress_tracker.total_tasks
        crew_complete = asyncio.Event()
        progress_task = None

        async def progress_updater() -> None:
            """Background task relaying progress to GUI callback."""
            while not crew_complete.is_set():
                if progress_callback:
                    try:
                        progress_callback(current_progress, total_progress, current_message)
                    except Exception as exc:
                        logger.warning(f"Progress callback failed: {exc}")
                await asyncio.sleep(0.5)
            if progress_callback:
                try:
                    progress_callback(total_progress, total_progress, "Crew execution completed!")
                except Exception as exc:
                    logger.warning(f"Progress callback completion update failed: {exc}")

        if progress_callback:
            progress_task = asyncio.create_task(progress_updater())

        try:
            result = await run_crew_hybrid(
                product_name=product_name.strip(),
                progress_tracker=progress_tracker,
            )
        except Exception as exc:  # Fallback to synchronous runner if hybrid fails
            logger.error(f"Hybrid crew execution failed, falling back to sequential run: {exc}")
            from .crew_runner import run_crew_for_product

            result = await asyncio.to_thread(
                run_crew_for_product,
                product_name.strip(),
                progress_tracker=progress_tracker,
            )
        finally:
            crew_complete.set()
            if progress_task:
                await progress_task

        if result.get("success", False):
            result_messages.append(format_success(f"✅ Ran Product Crew for: {product_name.strip()}"))
            result_messages.append("\n📁 Output files generated:")
            result_messages.append("   • script.md - YouTube video script")
            result_messages.append("   • keywords.md - SEO keywords and tags")
            result_messages.append("   • title.md - Video title options")
            result_messages.append("   • description.md - Video description")

            background_file = result.get("background_file")
            if background_file:
                result_messages.append(
                    f"   • Background insights: {background_file}"
                )

            deliverable_file = result.get("deliverable_file")
            if deliverable_file:
                result_messages.append(
                    f"   • Final deliverable: {deliverable_file}"
                )

            deliverable_file = result.get("deliverable_file")
            if deliverable_file:
                result_messages.append(
                    f"   • Final deliverable: {deliverable_file}"
                )

            result_messages.append("\n🎬 Your YouTube content is ready!")

            content_errors = result.get("content_errors") or []
            if content_errors:
                warning_block = "\n".join(content_errors)
                result_messages.append(format_warning(f"⚠️ Some content tasks reported issues:\n{warning_block}"))
        else:
            logger.error(f"Async Product Crew execution failed: {result.get('message', 'Unknown error')}")
            result_messages.append(
                format_error(f"❌ Running Product Crew: {result.get('message', 'Unknown error')}")
            )

        yield "\n".join(result_messages)

    except Exception as exc:
        logger.error(f"Unexpected error in run_crew_with_affiliate_link_async: {exc}")
        yield format_error(f"❌ Unexpected error: {str(exc)}")

