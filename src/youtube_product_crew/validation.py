"""
Input validation utilities for YouTube Product Crew.

This module provides centralized validation functions for all user inputs
to ensure data integrity and prevent security issues.
"""

# Standard library imports
import re
from typing import Optional, Tuple
from urllib.parse import urlparse

# Local application imports
from .config_loader import get_config_value
from .constants import (
    CONTENT_TYPES,
    MAX_KEYWORD_LENGTH,
    MAX_TITLE_LENGTH,
    MAX_URL_LENGTH,
)
from .logging_config import get_logger

logger = get_logger(__name__)

# Validation patterns
URL_PATTERN = re.compile(
    r"^https?://"  # http:// or https://
    r"(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|"  # domain...
    r"localhost|"  # localhost...
    r"\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})"  # ...or ip
    r"(?::\d+)?"  # optional port
    r"(?:/?|[/?]\S+)$",
    re.IGNORECASE,
)

PRODUCT_NAME_PATTERN = re.compile(r"^[a-zA-Z0-9\s\-_.,!?()&]+$")
SAFE_STRING_PATTERN = re.compile(r"^[a-zA-Z0-9\s\-_.,!?()&:;'\"\/]+$")


def validate_url(url: Optional[str], field_name: str = "URL") -> Tuple[bool, Optional[str]]:
    """
    Validate a URL string.
    
    Args:
        url: URL string to validate.
        field_name: Name of the field for error messages.
        
    Returns:
        Tuple of (is_valid, error_message). If valid, error_message is None.
    """
    if url is None:
        return False, f"{field_name} is required"
    
    url_str = url.strip()
    
    if not url_str:
        return False, f"{field_name} cannot be empty"
    
    # Get max length from config, fallback to constant
    max_length = get_config_value("validation", "max_url_length", MAX_URL_LENGTH)
    if len(url_str) > max_length:
        return False, f"{field_name} exceeds maximum length of {max_length} characters"
    
    # Check basic URL format
    if not url_str.startswith(("http://", "https://")):
        return False, f"{field_name} must start with http:// or https://"
    
    # Parse URL to validate structure
    # Note: urlparse rarely raises exceptions, but we validate the result structure
    try:
        parsed = urlparse(url_str)
        
        # Validate that URL has a network location (domain)
        if not parsed.netloc:
            # Check if it might be a malformed URL (e.g., missing domain)
            if "/" in url_str[8:] and not url_str[8:].startswith("//"):
                return False, f"{field_name} must contain a valid domain (e.g., example.com)"
            return False, f"{field_name} must contain a valid domain"
        
        # Validate domain format (basic check)
        # Domain should not be empty and should contain at least one dot or be localhost
        domain = parsed.netloc.split(":")[0]  # Remove port if present
        if not domain:
            return False, f"{field_name} must contain a valid domain"
        
        # Check for invalid characters in domain (basic validation)
        if domain != "localhost" and "." not in domain and not domain.startswith("["):
            # Allow IPv6 addresses in brackets
            if not (domain.startswith("[") and domain.endswith("]")):
                return False, f"{field_name} contains an invalid domain format"
        
        # Validate scheme is http or https
        if parsed.scheme not in ("http", "https"):
            return False, f"{field_name} must use http:// or https:// protocol"
            
    except ValueError as e:
        # urlparse can raise ValueError in edge cases with malformed URLs
        logger.debug(f"URL parsing ValueError for '{url_str[:50]}...': {e}")
        return False, f"{field_name} contains invalid characters or format: {str(e)}"
    except Exception as e:
        # Catch any other unexpected parsing errors
        logger.warning(f"Unexpected error parsing URL '{url_str[:50]}...': {e}")
        return False, f"{field_name} is not a valid URL format"
    
    return True, None


def validate_product_name(product_name: Optional[str]) -> Tuple[bool, Optional[str]]:
    """
    Validate a product name string.
    
    Args:
        product_name: Product name to validate.
        
    Returns:
        Tuple of (is_valid, error_message). If valid, error_message is None.
    """
    if product_name is None:
        return False, "Product name is required"
    
    product_name_str = product_name.strip()
    
    if not product_name_str:
        return False, "Product name cannot be empty"
    
    # Get max length from config, fallback to constant
    max_length = get_config_value("validation", "max_title_length", MAX_TITLE_LENGTH)
    if len(product_name_str) > max_length:
        return False, f"Product name exceeds maximum length of {max_length} characters"
    
    # Get min length from config, fallback to default
    min_length = get_config_value("validation", "min_product_name_length", 2)
    if len(product_name_str) < min_length:
        return False, f"Product name must be at least {min_length} characters long"
    
    # Check for potentially dangerous characters (basic sanitization)
    if not PRODUCT_NAME_PATTERN.match(product_name_str):
        return False, "Product name contains invalid characters. Only letters, numbers, spaces, and basic punctuation are allowed"
    
    return True, None


def validate_title(title: Optional[str], field_name: str = "Title") -> Tuple[bool, Optional[str]]:
    """
    Validate a title string.
    
    Args:
        title: Title to validate.
        field_name: Name of the field for error messages.
        
    Returns:
        Tuple of (is_valid, error_message). If valid, error_message is None.
    """
    if title is None:
        return False, f"{field_name} is required"
    
    title_str = title.strip()
    
    if not title_str:
        return False, f"{field_name} cannot be empty"
    
    # Get max length from config, fallback to constant
    max_length = get_config_value("validation", "max_title_length", MAX_TITLE_LENGTH)
    if len(title_str) > max_length:
        return False, f"{field_name} exceeds maximum length of {max_length} characters"
    
    # Get min length from config, fallback to default
    min_length = get_config_value("validation", "min_title_length", 2)
    if len(title_str) < min_length:
        return False, f"{field_name} must be at least {min_length} characters long"
    
    return True, None


def validate_content_type(content_type: Optional[str]) -> Tuple[bool, Optional[str]]:
    """
    Validate a content type string.
    
    Args:
        content_type: Content type to validate.
        
    Returns:
        Tuple of (is_valid, error_message). If valid, error_message is None.
    """
    if content_type is None:
        return False, "Content type is required"
    
    content_type_str = content_type.strip().lower()
    
    if not content_type_str:
        return False, "Content type cannot be empty"
    
    if content_type_str not in CONTENT_TYPES:
        valid_types = ", ".join(CONTENT_TYPES)
        return False, f"Content type must be one of: {valid_types}"
    
    return True, None


def validate_keywords(keywords: Optional[str]) -> Tuple[bool, Optional[str]]:
    """
    Validate a keywords string.
    
    Args:
        keywords: Keywords string to validate (comma-separated).
        
    Returns:
        Tuple of (is_valid, error_message). If valid, error_message is None.
        Empty keywords are considered valid (optional field).
    """
    if keywords is None:
        return True, None  # Keywords are optional
    
    keywords_str = keywords.strip()
    
    if not keywords_str:
        return True, None  # Empty keywords are valid
    
    # Check total length - get from config, fallback to constant
    max_keyword_length = get_config_value("validation", "max_keyword_length", MAX_KEYWORD_LENGTH)
    if len(keywords_str) > max_keyword_length:
        return False, f"Keywords exceed maximum length of {max_keyword_length} characters"
    
    # Validate individual keywords - get from config, fallback to default
    max_individual_length = get_config_value("validation", "max_individual_keyword_length", 50)
    keyword_list = [k.strip() for k in keywords_str.split(",") if k.strip()]
    for keyword in keyword_list:
        if len(keyword) > max_individual_length:
            return False, f"Individual keyword '{keyword[:20]}...' exceeds {max_individual_length} characters"
        
        if not SAFE_STRING_PATTERN.match(keyword):
            return False, f"Keyword '{keyword}' contains invalid characters"
    
    return True, None


def validate_description(description: Optional[str], field_name: str = "Description") -> Tuple[bool, Optional[str]]:
    """
    Validate a description string.
    
    Args:
        description: Description to validate.
        field_name: Name of the field for error messages.
        
    Returns:
        Tuple of (is_valid, error_message). If valid, error_message is None.
        Empty descriptions are considered valid (optional field).
    """
    if description is None:
        return True, None  # Descriptions are optional
    
    description_str = description.strip()
    
    if not description_str:
        return True, None  # Empty descriptions are valid
    
    # Check for potentially dangerous content (basic sanitization)
    # Get max length from config, fallback to default
    max_length = get_config_value("validation", "max_description_length", 5000)
    if len(description_str) > max_length:
        return False, f"{field_name} exceeds maximum length of {max_length} characters"
    
    return True, None


def validate_category(category: Optional[str]) -> Tuple[bool, Optional[str]]:
    """
    Validate a category string.
    
    Args:
        category: Category to validate.
        
    Returns:
        Tuple of (is_valid, error_message). If valid, error_message is None.
        Empty categories are considered valid (optional field).
    """
    if category is None:
        return True, None  # Categories are optional
    
    category_str = category.strip()
    
    if not category_str:
        return True, None  # Empty categories are valid
    
    # Get limits from config, fallback to defaults
    max_length = get_config_value("validation", "max_category_length", 100)
    min_length = get_config_value("validation", "min_category_length", 2)
    
    if len(category_str) > max_length:
        return False, f"Category exceeds maximum length of {max_length} characters"
    
    if len(category_str) < min_length:
        return False, f"Category must be at least {min_length} characters long"
    
    if not SAFE_STRING_PATTERN.match(category_str):
        return False, "Category contains invalid characters"
    
    return True, None


def validate_id(id_value: Optional[str], field_name: str = "ID") -> Tuple[bool, Optional[int], Optional[str]]:
    """
    Validate an ID string and convert to integer.
    
    Args:
        id_value: ID string to validate.
        field_name: Name of the field for error messages.
        
    Returns:
        Tuple of (is_valid, id_int, error_message).
        If valid, id_int is the integer value and error_message is None.
        If invalid, id_int is None and error_message contains the error.
    """
    if id_value is None:
        return False, None, f"{field_name} is required"
    
    id_str = id_value.strip()
    
    if not id_str:
        return False, None, f"{field_name} cannot be empty"
    
    try:
        id_int = int(id_str)
        if id_int <= 0:
            return False, None, f"{field_name} must be a positive integer"
        return True, id_int, None
    except ValueError:
        return False, None, f"{field_name} must be a valid integer"


def validate_search_term(search_term: Optional[str]) -> Tuple[bool, Optional[str]]:
    """
    Validate a search term string.
    
    Args:
        search_term: Search term to validate.
        
    Returns:
        Tuple of (is_valid, error_message). If valid, error_message is None.
        Empty search terms are considered valid (will return all results).
    """
    if search_term is None:
        return True, None  # Empty search is valid
    
    search_str = search_term.strip()
    
    if not search_str:
        return True, None  # Empty search is valid
    
    # Get max length from config, fallback to default
    max_length = get_config_value("validation", "max_search_term_length", 200)
    if len(search_str) > max_length:
        return False, f"Search term exceeds maximum length of {max_length} characters"
    
    # Basic sanitization check
    if len(search_str) < 1:
        return True, None  # Single character searches are allowed
    
    return True, None


def validate_affiliate_url(affiliate_url: Optional[str]) -> Tuple[bool, Optional[str]]:
    """
    Validate an affiliate URL string.
    
    Args:
        affiliate_url: Affiliate URL to validate.
        
    Returns:
        Tuple of (is_valid, error_message). If valid, error_message is None.
    """
    return validate_url(affiliate_url, "Affiliate URL")

