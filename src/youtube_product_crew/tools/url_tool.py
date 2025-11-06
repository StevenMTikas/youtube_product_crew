"""
Custom tool for YouTube description writer to access relevant URLs from the database.
"""
from typing import List, Dict, Any
from ..database import db_manager

def url_search_tool(product_name: str, max_urls: int = 3) -> str:
    """Search for relevant URLs for a product."""
    try:
        # Get relevant URLs from database
        urls = db_manager.get_relevant_urls_for_product(product_name, limit=max_urls)
        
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
        
    except Exception as e:
        return f"Error searching for URLs: {str(e)}"
