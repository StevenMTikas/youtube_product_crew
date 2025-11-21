"""
Custom tool for YouTube description writer to access relevant URLs from the database.
"""

# Standard library imports
from typing import Any, Dict, List

# Local application imports
from ..config_loader import get_config_value
from ..constants import MAX_URLS_PER_PRODUCT
from ..database import db_manager
from ..logging_config import get_logger
from ..validation import validate_product_name

logger = get_logger(__name__)


def url_search_tool(product_name: str, max_urls: int = MAX_URLS_PER_PRODUCT) -> str:
    """
    Search for relevant URLs for a product in the database.
    
    Finds URLs that match keywords from the product name and formats them
    as instructions for the YouTube description writer agent. Includes URL
    details, content types, and usage recommendations.
    
    Args:
        product_name: Name of the product to search for. Keywords are extracted
            from this name for matching against URL titles, keywords, and descriptions.
        max_urls: Maximum number of URLs to return. Defaults to MAX_URLS_PER_PRODUCT.
        
    Returns:
        Formatted string containing relevant URLs and instructions for the
        description writer. If no URLs are found, returns a message indicating
        no relevant URLs were found. If an error occurs, returns an error message string.
        
    Example:
        >>> result = url_search_tool("Amazon Fire TV", max_urls=3)
        >>> print(result)
        Found 3 relevant URLs for 'Amazon Fire TV':
        
        1. **Product Review Video**
           - URL: https://youtube.com/watch?v=...
           - Type: youtube
           ...
    """
    try:
        # Validate product name
        product_name_valid, product_name_error = validate_product_name(product_name)
        if not product_name_valid:
            logger.error(f"Invalid product name in url_search_tool: {product_name_error}")
            return f"Error: {product_name_error or 'Invalid product name'}"
        
        # Validate max_urls
        if max_urls is None or max_urls <= 0:
            logger.error(f"Invalid max_urls in url_search_tool: {max_urls}")
            return f"Error: max_urls must be a positive integer"
        
        # Get max URLs limit from config, fallback to default
        max_urls_limit = get_config_value("image_generation", "max_urls_per_product", 50)
        if max_urls > max_urls_limit:
            logger.warning(f"max_urls {max_urls} exceeds recommended limit of {max_urls_limit}, capping at {max_urls_limit}")
            max_urls = max_urls_limit
        
        # Get relevant URLs from database
        urls = db_manager.get_relevant_urls_for_product(product_name.strip(), limit=max_urls)

        if not urls:
            return f"No relevant URLs found for product: {product_name}"

        # Format the URLs for the description writer
        result = f"Found {len(urls)} relevant URLs for '{product_name}':\n\n"

        for i, url in enumerate(urls, 1):
            result += f"{i}. **{url.title}**\n"
            result += f"   - URL: {url.url}\n"
            result += f"   - Type: {url.content_type}\n"
            if url.keywords:
                result += f"   - Keywords: {url.keywords}\n"
            if url.description:
                result += f"   - Description: {url.description}\n"
            result += "\n"

        result += "\n**Instructions for YouTube Description:**\n"
        result += "- Include 2-3 of the most relevant URLs in your description\n"
        result += "- Prioritize URLs that match the product's target audience\n"
        result += "- Use the titles and descriptions to create compelling link text\n"
        result += "- Consider the content type (YouTube, social, other) for context\n"

        return result

    except ValueError as e:
        logger.error(f"Invalid input for URL search: {e}")
        return f"Error searching for URLs: Invalid input - {str(e)}"
    except AttributeError as e:
        logger.error(f"Database manager error during URL search: {e}")
        return f"Error searching for URLs: Database error - {str(e)}"
    except Exception as e:
        logger.error(f"Unexpected error searching for URLs: {e}")
        return f"Error searching for URLs: {str(e)}"
