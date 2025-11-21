"""
Custom tool for YouTube description writer to access affiliate links from the database.
"""

# Standard library imports
from typing import Optional

# Local application imports
from ..affiliate_database import affiliate_db_manager
from ..logging_config import get_logger
from ..validation import validate_product_name

logger = get_logger(__name__)


def affiliate_link_search_tool(product_name: str) -> str:
    """
    Search for affiliate link for a product in the database.
    
    Retrieves affiliate link information for a given product and formats it
    as instructions for the YouTube description writer agent. Includes the
    affiliate URL, product details, and usage instructions.
    
    Args:
        product_name: Name of the product to search for. Can be a partial match.
        
    Returns:
        Formatted string containing affiliate link information and instructions.
        If no affiliate link is found, returns a message indicating no link was found.
        If an error occurs, returns an error message string.
        
    Example:
        >>> result = affiliate_link_search_tool("Amazon Fire TV")
        >>> print(result)
        Found affiliate link for 'Amazon Fire TV':
        
        **Product:** Amazon Fire TV 65" Omni Mini-LED Series
        **Affiliate Link:** https://example.com/affiliate-link
        ...
    """
    try:
        # Validate product name
        product_name_valid, product_name_error = validate_product_name(product_name)
        if not product_name_valid:
            logger.error(f"Invalid product name in affiliate_link_search_tool: {product_name_error}")
            return f"Error: {product_name_error or 'Invalid product name'}"
        
        # Get affiliate link from database
        affiliate_link = affiliate_db_manager.get_affiliate_link_by_product(product_name.strip())

        if not affiliate_link:
            return f"No affiliate link found for product: {product_name}"

        # Format the affiliate link information for the description writer
        result = f"Found affiliate link for '{product_name}':\n\n"
        result += f"**Product:** {affiliate_link.product_name}\n"
        result += f"**Affiliate Link:** {affiliate_link.affiliate_url}\n"

        if affiliate_link.product_description:
            result += f"**Product Description:** {affiliate_link.product_description}\n"

        if affiliate_link.category:
            result += f"**Category:** {affiliate_link.category}\n"

        result += "\n**Instructions for YouTube Description:**\n"
        result += f"- You MUST use this exact affiliate link URL: {affiliate_link.affiliate_url}\n"
        result += "- Include it prominently in the description with a compelling call-to-action\n"
        result += "- Example CTAs: 'Get Yours Today!', 'Shop Now!', 'Buy Here!', 'Order Today!'\n"
        result += f"- Format: **[CTA Text]** [Buy Here]({affiliate_link.affiliate_url})\n"
        result += "- Do NOT use placeholder text - use the actual URL provided above\n"

        return result

    except ValueError as e:
        logger.error(f"Invalid input for affiliate link search: {e}")
        return f"Error searching for affiliate link: Invalid input - {str(e)}"
    except AttributeError as e:
        logger.error(f"Database manager error during affiliate link search: {e}")
        return f"Error searching for affiliate link: Database error - {str(e)}"
    except Exception as e:
        logger.error(f"Unexpected error searching for affiliate link: {e}")
        return f"Error searching for affiliate link: {str(e)}"
