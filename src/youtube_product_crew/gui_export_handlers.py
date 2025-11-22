"""
Export functionality handlers for the Gradio GUI.

This module provides functions for exporting data from the GUI interface,
including URLs, affiliate links, and research output files.
"""

# Standard library imports
from typing import Tuple

# Local application imports
from .export_manager import (
    export_affiliate_links_to_csv,
    export_affiliate_links_to_json,
    export_output_files,
    export_urls_to_csv,
    export_urls_to_json,
)
from .logging_config import get_logger
from .utils import format_error, format_success

logger = get_logger(__name__)


def export_urls_json_interface(active_only: bool = True) -> str:
    """
    Export URLs to JSON format via GUI.
    
    Args:
        active_only: If True, only exports active URLs.
        
    Returns:
        Success or error message string for GUI display.
    """
    try:
        file_path = export_urls_to_json(active_only=active_only)
        return format_success(f"✅ URLs exported to: {file_path}")
    except Exception as e:
        logger.error(f"Error exporting URLs to JSON: {e}")
        return format_error(f"Failed to export URLs: {str(e)}")


def export_urls_csv_interface(active_only: bool = True) -> str:
    """
    Export URLs to CSV format via GUI.
    
    Args:
        active_only: If True, only exports active URLs.
        
    Returns:
        Success or error message string for GUI display.
    """
    try:
        file_path = export_urls_to_csv(active_only=active_only)
        return format_success(f"✅ URLs exported to: {file_path}")
    except Exception as e:
        logger.error(f"Error exporting URLs to CSV: {e}")
        return format_error(f"Failed to export URLs: {str(e)}")


def export_affiliate_links_json_interface(active_only: bool = True) -> str:
    """
    Export affiliate links to JSON format via GUI.
    
    Args:
        active_only: If True, only exports active links.
        
    Returns:
        Success or error message string for GUI display.
    """
    try:
        file_path = export_affiliate_links_to_json(active_only=active_only)
        return format_success(f"✅ Affiliate links exported to: {file_path}")
    except Exception as e:
        logger.error(f"Error exporting affiliate links to JSON: {e}")
        return format_error(f"Failed to export affiliate links: {str(e)}")


def export_affiliate_links_csv_interface(active_only: bool = True) -> str:
    """
    Export affiliate links to CSV format via GUI.
    
    Args:
        active_only: If True, only exports active links.
        
    Returns:
        Success or error message string for GUI display.
    """
    try:
        file_path = export_affiliate_links_to_csv(active_only=active_only)
        return format_success(f"✅ Affiliate links exported to: {file_path}")
    except Exception as e:
        logger.error(f"Error exporting affiliate links to CSV: {e}")
        return format_error(f"Failed to export affiliate links: {str(e)}")


def export_output_files_interface(product_name: str = "") -> str:
    """
    Export research output files to zip archive via GUI.
    
    Args:
        product_name: Optional product name to filter files. Empty string exports all.
        
    Returns:
        Success or error message string for GUI display.
    """
    try:
        product_filter = product_name.strip() if product_name and product_name.strip() else None
        file_path = export_output_files(product_name=product_filter)
        return format_success(f"✅ Output files exported to: {file_path}")
    except Exception as e:
        logger.error(f"Error exporting output files: {e}")
        return format_error(f"Failed to export output files: {str(e)}")

