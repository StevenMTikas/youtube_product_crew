"""
Affiliate link management handlers for the Gradio GUI.

This module provides functions for managing affiliate links in the database
via the GUI interface, including adding, viewing, updating, and deleting
affiliate links.

Note on Return Values:
    Functions in this module return strings for display in the Gradio interface.
    Success messages are formatted with format_success(), error messages with
    format_error(). This pattern is intentional for GUI integration and allows
    errors to be displayed to users without raising exceptions.
"""

# Standard library imports
from typing import List

# Local application imports
from .affiliate_database import affiliate_db_manager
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
    validate_affiliate_url,
    validate_category,
    validate_description,
    validate_id,
    validate_product_name,
    validate_search_term,
)

logger = get_logger(__name__)


def add_affiliate_link_interface(
    product_name: str, affiliate_url: str, product_description: str, category: str
) -> str:
    """
    Add a new affiliate link to the database via the GUI interface.
    
    Validates required fields (product_name and affiliate_url) and adds a
    new affiliate link record to the database.
    
    Args:
        product_name: Name of the product. Must be non-empty.
        affiliate_url: The affiliate URL for the product. Must be non-empty.
        product_description: Optional description of the product.
        category: Optional category for the product (e.g., "Electronics", "Home").
        
    Returns:
        Formatted success message with the added record's ID, or formatted
        error message if validation fails or an error occurs.
    """
    # Validate all inputs
    product_name_valid, product_name_error = validate_product_name(product_name)
    if not product_name_valid:
        return format_error(product_name_error or "Invalid product name")
    
    affiliate_url_valid, affiliate_url_error = validate_affiliate_url(affiliate_url)
    if not affiliate_url_valid:
        return format_error(affiliate_url_error or "Invalid affiliate URL")
    
    if product_description and product_description.strip():
        description_valid, description_error = validate_description(product_description, "Product description")
        if not description_valid:
            return format_error(description_error or "Invalid product description")
    
    if category and category.strip():
        category_valid, category_error = validate_category(category)
        if not category_valid:
            return format_error(category_error or "Invalid category")
    
    return generic_add_interface(
        affiliate_db_manager,
        "add_affiliate_link",
        {
            "product_name": "product_name",
            "affiliate_url": "affiliate_url",
            "product_description": "product_description",
            "category": "category",
        },
        ["product_name", "affiliate_url"],
        product_name=product_name,
        affiliate_url=affiliate_url,
        product_description=product_description,
        category=category,
    )


def get_affiliate_links_interface() -> List[List[str]]:
    """
    Get affiliate links from the database for display in the GUI.
    
    Retrieves all active affiliate links from the database and formats them
    as rows for display in a Gradio Dataframe.
    
    Returns:
        List of rows, where each row contains: [id, product_name, affiliate_url,
        category, product_description, is_active]. All values are converted to strings.
    """
    return generic_get_interface(
        affiliate_db_manager,
        "get_affiliate_links",
        ["id", "product_name", "affiliate_url", "category", "product_description", "is_active"],
    )


def search_affiliate_links_interface(search_term: str) -> List[List[str]]:
    """
    Search affiliate links in the database via the GUI interface.
    
    Searches for affiliate links matching the search term in product name,
    description, or category fields. If search term is empty, returns all
    affiliate links.
    
    Args:
        search_term: Search term to match against product names, descriptions,
            and categories. Case-insensitive partial matching is used.
            
    Returns:
        List of matching rows, where each row contains: [id, product_name,
        affiliate_url, category, product_description, is_active]. All values are
        converted to strings.
    """
    # Validate search term
    search_valid, search_error = validate_search_term(search_term)
    if not search_valid:
        return [[format_error(search_error or "Invalid search term")] + [""] * 5]
    
    return generic_search_interface(
        affiliate_db_manager,
        "search_affiliate_links",
        ["id", "product_name", "affiliate_url", "category", "product_description", "is_active"],
        search_term,
        fallback_get_method="get_affiliate_links",
    )


def update_affiliate_link_interface(
    link_id: str, product_name: str, affiliate_url: str, product_description: str, category: str
) -> str:
    """
    Update an existing affiliate link in the database via the GUI interface.
    
    Updates the specified affiliate link record with new values. Only non-empty
    fields are updated.
    
    Args:
        link_id: String representation of the affiliate link record ID to update.
            Must be a valid integer.
        product_name: New product name. Can be empty to keep existing value.
        affiliate_url: New affiliate URL. Can be empty to keep existing value.
        product_description: New product description. Can be empty to keep existing value.
        category: New category. Can be empty to keep existing value.
        
    Returns:
        Formatted success message with the updated record's ID and product name, or
        formatted error message if validation fails, record not found, or
        an error occurs.
    """
    # Validate ID
    id_valid, id_int, id_error = validate_id(link_id, "Link ID")
    if not id_valid:
        return format_error(id_error or "Invalid link ID")
    
    # Validate fields if provided (non-empty)
    if product_name and product_name.strip():
        product_name_valid, product_name_error = validate_product_name(product_name)
        if not product_name_valid:
            return format_error(product_name_error or "Invalid product name")
    
    if affiliate_url and affiliate_url.strip():
        affiliate_url_valid, affiliate_url_error = validate_affiliate_url(affiliate_url)
        if not affiliate_url_valid:
            return format_error(affiliate_url_error or "Invalid affiliate URL")
    
    if product_description and product_description.strip():
        description_valid, description_error = validate_description(product_description, "Product description")
        if not description_valid:
            return format_error(description_error or "Invalid product description")
    
    if category and category.strip():
        category_valid, category_error = validate_category(category)
        if not category_valid:
            return format_error(category_error or "Invalid category")
    
    return generic_update_interface(
        affiliate_db_manager,
        "update_affiliate_link",
        link_id,
        {
            "product_name": "product_name",
            "affiliate_url": "affiliate_url",
            "product_description": "product_description",
            "category": "category",
        },
        product_name=product_name,
        affiliate_url=affiliate_url,
        product_description=product_description,
        category=category,
    )


def delete_affiliate_link_interface(link_id: str) -> str:
    """
    Delete an affiliate link from the database via the GUI interface.
    
    Permanently deletes the specified affiliate link record from the database.
    
    Args:
        link_id: String representation of the affiliate link record ID to delete.
            Must be a valid integer.
            
    Returns:
        Formatted success message with the deleted record's ID, or formatted
        error message if validation fails, record not found, or an error occurs.
    """
    # Validate ID
    id_valid, id_int, id_error = validate_id(link_id, "Link ID")
    if not id_valid:
        return format_error(id_error or "Invalid link ID")
    
    return generic_delete_interface(affiliate_db_manager, "delete_affiliate_link", link_id)

