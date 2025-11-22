"""
URL management handlers for the Gradio GUI.

This module provides functions for managing content URLs in the database
via the GUI interface, including adding, viewing, updating, deleting, and
searching URLs.

Note on Return Values:
    Functions in this module return strings for display in the Gradio interface.
    Success messages are formatted with format_success(), error messages with
    format_error(). This pattern is intentional for GUI integration and allows
    errors to be displayed to users without raising exceptions.
"""

# Standard library imports
from typing import List

# Local application imports
from .database import db_manager
from .gui_helpers import (
    generic_add_interface,
    generic_delete_interface,
    generic_get_interface,
    generic_search_interface,
    generic_update_interface,
)
from .logging_config import get_logger
from .utils import format_error
from .validation import (
    validate_content_type,
    validate_description,
    validate_id,
    validate_keywords,
    validate_product_name,
    validate_search_term,
    validate_title,
    validate_url,
)

logger = get_logger(__name__)


def add_url_interface(
    url: str, title: str, keywords: str, content_type: str, description: str
) -> str:
    """
    Add a new URL to the database via the GUI interface.
    
    Validates required fields (url and title) and adds a new content URL
    record to the database. Keywords are automatically normalized.
    
    Args:
        url: The URL to add. Must be unique and non-empty.
        title: Title of the content. Must be non-empty.
        keywords: Optional comma-separated keywords for the content.
        content_type: Type of content. Should be one of: "youtube", "social", or "other".
        description: Optional description of the content.
        
    Returns:
        Formatted success message with the added record's ID, or formatted
        error message if validation fails or an error occurs.
    """
    # Validate all inputs
    url_valid, url_error = validate_url(url, "URL")
    if not url_valid:
        return format_error(url_error or "Invalid URL")
    
    title_valid, title_error = validate_title(title)
    if not title_valid:
        return format_error(title_error or "Invalid title")
    
    content_type_valid, content_type_error = validate_content_type(content_type)
    if not content_type_valid:
        return format_error(content_type_error or "Invalid content type")
    
    keywords_valid, keywords_error = validate_keywords(keywords)
    if not keywords_valid:
        return format_error(keywords_error or "Invalid keywords")
    
    description_valid, description_error = validate_description(description)
    if not description_valid:
        return format_error(description_error or "Invalid description")
    
    return generic_add_interface(
        db_manager,
        "add_url",
        {
            "url": "url",
            "title": "title",
            "keywords": "keywords",
            "content_type": "content_type",
            "description": "description",
        },
        ["url", "title"],
        url=url,
        title=title,
        keywords=keywords,
        content_type=content_type,
        description=description,
    )


def get_urls_interface(content_type: str = "all") -> List[List[str]]:
    """
    Get URLs from the database for display in the GUI.
    
    Retrieves all active URLs from the database, optionally filtered by
    content type. Results are formatted as rows for display in a Gradio
    Dataframe.
    
    Args:
        content_type: Filter by content type. Use "all" to get all content types.
            Valid values: "all", "youtube", "social", "other".
            
    Returns:
        List of rows, where each row contains: [id, title, url, content_type,
        keywords, description, is_active]. All values are converted to strings.
    """
    # Validate content_type if not "all"
    if content_type != "all":
        content_type_valid, content_type_error = validate_content_type(content_type)
        if not content_type_valid:
            return [[format_error(content_type_error or "Invalid content type")] + [""] * 6]
    
    content_type_filter = None if content_type == "all" else content_type
    return generic_get_interface(
        db_manager,
        "get_urls",
        ["id", "title", "url", "content_type", "keywords", "description", "is_active"],
        content_type=content_type_filter,
    )


def search_urls_interface(search_term: str) -> List[List[str]]:
    """
    Search URLs in the database via the GUI interface.
    
    Searches for URLs matching the search term in title, keywords, or
    description fields. If search term is empty, returns all URLs.
    
    Args:
        search_term: Search term to match against URL titles, keywords, and
            descriptions. Case-insensitive partial matching is used.
            
    Returns:
        List of matching rows, where each row contains: [id, title, url,
        content_type, keywords, description, is_active]. All values are
        converted to strings.
    """
    # Validate search term
    search_valid, search_error = validate_search_term(search_term)
    if not search_valid:
        return [[format_error(search_error or "Invalid search term")] + [""] * 6]
    
    return generic_search_interface(
        db_manager,
        "search_urls",
        ["id", "title", "url", "content_type", "keywords", "description", "is_active"],
        search_term,
        fallback_get_method="get_urls",
    )


def update_url_interface(
    url_id: str, title: str, url: str, keywords: str, content_type: str, description: str
) -> str:
    """
    Update an existing URL in the database via the GUI interface.
    
    Updates the specified URL record with new values. Only non-empty fields
    are updated. Keywords are automatically normalized.
    
    Args:
        url_id: String representation of the URL record ID to update.
            Must be a valid integer.
        title: New title for the URL. Can be empty to keep existing value.
        url: New URL. Can be empty to keep existing value.
        keywords: New comma-separated keywords. Can be empty to keep existing value.
        content_type: New content type. Can be empty to keep existing value.
        description: New description. Can be empty to keep existing value.
        
    Returns:
        Formatted success message with the updated record's ID and title, or
        formatted error message if validation fails, record not found, or
        an error occurs.
    """
    # Validate ID
    id_valid, id_int, id_error = validate_id(url_id, "URL ID")
    if not id_valid:
        return format_error(id_error or "Invalid URL ID")
    
    # Validate fields if provided (non-empty)
    if url and url.strip():
        url_valid, url_error = validate_url(url, "URL")
        if not url_valid:
            return format_error(url_error or "Invalid URL")
    
    if title and title.strip():
        title_valid, title_error = validate_title(title)
        if not title_valid:
            return format_error(title_error or "Invalid title")
    
    if content_type and content_type.strip():
        content_type_valid, content_type_error = validate_content_type(content_type)
        if not content_type_valid:
            return format_error(content_type_error or "Invalid content type")
    
    if keywords and keywords.strip():
        keywords_valid, keywords_error = validate_keywords(keywords)
        if not keywords_valid:
            return format_error(keywords_error or "Invalid keywords")
    
    if description and description.strip():
        description_valid, description_error = validate_description(description)
        if not description_valid:
            return format_error(description_error or "Invalid description")
    
    return generic_update_interface(
        db_manager,
        "update_url",
        url_id,
        {
            "title": "title",
            "url": "url",
            "keywords": "keywords",
            "content_type": "content_type",
            "description": "description",
        },
        title=title,
        url=url,
        keywords=keywords,
        content_type=content_type,
        description=description,
    )


def delete_url_interface(url_id: str) -> str:
    """
    Delete a URL from the database via the GUI interface.
    
    Permanently deletes the specified URL record from the database.
    
    Args:
        url_id: String representation of the URL record ID to delete.
            Must be a valid integer.
            
    Returns:
        Formatted success message with the deleted record's ID, or formatted
        error message if validation fails, record not found, or an error occurs.
    """
    # Validate ID
    id_valid, id_int, id_error = validate_id(url_id, "URL ID")
    if not id_valid:
        return format_error(id_error or "Invalid URL ID")
    
    return generic_delete_interface(db_manager, "delete_url", url_id)


def get_relevant_urls_for_product(product_name: str) -> str:
    """
    Get relevant URLs for a specific product via the GUI interface.
    
    Finds URLs that match keywords from the product name and formats them
    for display. Used to help users find relevant content URLs for their
    product descriptions.
    
    Args:
        product_name: Name of the product to search for. Keywords are extracted
            from this name for matching against URL titles, keywords, and descriptions.
            
    Returns:
        Formatted string listing relevant URLs with their details, or an error
        message if the product name is empty, no URLs are found, or an error occurs.
    """
    try:
        # Validate product name
        product_name_valid, product_name_error = validate_product_name(product_name)
        if not product_name_valid:
            return format_error(product_name_error or "Invalid product name")

        urls = db_manager.get_relevant_urls_for_product(product_name.strip())

        if not urls:
            return f"❌ No relevant URLs found for product: {product_name}"

        result = f"🔍 Found {len(urls)} relevant URLs for '{product_name}':\n\n"
        for i, url in enumerate(urls, 1):
            result += f"{i}. **{url.title}**\n"
            result += f"   URL: {url.url}\n"
            result += f"   Type: {url.content_type}\n"
            if url.keywords:
                result += f"   Keywords: {url.keywords}\n"
            if url.description:
                result += f"   Description: {url.description}\n"
            result += "\n"

        return result
    except Exception as e:
        logger.error(f"Error finding relevant URLs for product '{product_name}': {e}")
        return f"❌ Error finding relevant URLs: {str(e)}"

