"""
Custom tool for YouTube description writer to access affiliate links from the database.
"""
from typing import Optional
from ..affiliate_database import affiliate_db_manager

def affiliate_link_search_tool(product_name: str) -> str:
    """Search for affiliate link for a product."""
    try:
        # Get affiliate link from database
        affiliate_link = affiliate_db_manager.get_affiliate_link_by_product(product_name)
        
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
        
    except Exception as e:
        return f"Error searching for affiliate link: {str(e)}"

