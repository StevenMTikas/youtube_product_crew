"""
Export manager for YouTube Product Crew data.

This module provides functionality to export various types of data from the application,
including URLs, affiliate links, and research results in multiple formats (CSV, JSON).
"""

# Standard library imports
import csv
import json
import shutil
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

# Local application imports
from .affiliate_database import affiliate_db_manager
from .constants import OUTPUT_DIR
from .database import db_manager
from .logging_config import get_logger
from .utils import get_project_root

logger = get_logger(__name__)


def export_urls_to_json(output_path: Optional[str] = None, active_only: bool = False) -> str:
    """
    Export all URLs to a JSON file.
    
    Args:
        output_path: Optional path for the output file. If None, generates a timestamped filename.
        active_only: If True, only exports active URLs. If False, exports all URLs.
        
    Returns:
        Path to the exported JSON file.
        
    Raises:
        PermissionError: When the output file cannot be written.
        OSError: When there's an OS error writing the file.
    """
    try:
        urls = db_manager.get_all(active_only=active_only)
        
        # Prepare data for export
        data = []
        for url in urls:
            data.append({
                "id": url.id,
                "url": url.url,
                "title": url.title,
                "keywords": url.keywords or "",
                "content_type": url.content_type,
                "description": url.description or "",
                "is_active": url.is_active,
                "created_at": url.created_at.isoformat() if url.created_at else None,
                "updated_at": url.updated_at.isoformat() if url.updated_at else None,
            })
        
        # Generate output path if not provided
        if output_path is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_path = str(get_project_root() / f"urls_export_{timestamp}.json")
        
        output_file = Path(output_path)
        
        # Ensure parent directory exists
        output_file.parent.mkdir(parents=True, exist_ok=True)
        
        # Write JSON file
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Exported {len(data)} URLs to {output_file}")
        return str(output_file)
        
    except PermissionError as e:
        logger.error(f"Permission denied writing export file '{output_path}': {e}")
        raise PermissionError(f"Cannot write export file '{output_path}': permission denied") from e
    except OSError as e:
        logger.error(f"OS error writing export file '{output_path}': {e}")
        raise OSError(f"Error writing export file '{output_path}': {e}") from e
    except Exception as e:
        logger.error(f"Unexpected error exporting URLs to JSON: {e}")
        raise RuntimeError(f"Error exporting URLs: {e}") from e


def export_urls_to_csv(output_path: Optional[str] = None, active_only: bool = False) -> str:
    """
    Export all URLs to a CSV file.
    
    Args:
        output_path: Optional path for the output file. If None, generates a timestamped filename.
        active_only: If True, only exports active URLs. If False, exports all URLs.
        
    Returns:
        Path to the exported CSV file.
        
    Raises:
        PermissionError: When the output file cannot be written.
        OSError: When there's an OS error writing the file.
    """
    try:
        urls = db_manager.get_all(active_only=active_only)
        
        # Generate output path if not provided
        if output_path is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_path = str(get_project_root() / f"urls_export_{timestamp}.csv")
        
        output_file = Path(output_path)
        
        # Ensure parent directory exists
        output_file.parent.mkdir(parents=True, exist_ok=True)
        
        # Write CSV file
        with open(output_file, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(
                f,
                fieldnames=["id", "url", "title", "keywords", "content_type", "description", "is_active", "created_at", "updated_at"],
            )
            writer.writeheader()
            
            for url in urls:
                writer.writerow({
                    "id": url.id,
                    "url": url.url,
                    "title": url.title,
                    "keywords": url.keywords or "",
                    "content_type": url.content_type,
                    "description": url.description or "",
                    "is_active": "Active" if url.is_active else "Inactive",
                    "created_at": url.created_at.isoformat() if url.created_at else "",
                    "updated_at": url.updated_at.isoformat() if url.updated_at else "",
                })
        
        logger.info(f"Exported {len(urls)} URLs to {output_file}")
        return str(output_file)
        
    except PermissionError as e:
        logger.error(f"Permission denied writing export file '{output_path}': {e}")
        raise PermissionError(f"Cannot write export file '{output_path}': permission denied") from e
    except OSError as e:
        logger.error(f"OS error writing export file '{output_path}': {e}")
        raise OSError(f"Error writing export file '{output_path}': {e}") from e
    except Exception as e:
        logger.error(f"Unexpected error exporting URLs to CSV: {e}")
        raise RuntimeError(f"Error exporting URLs: {e}") from e


def export_affiliate_links_to_json(output_path: Optional[str] = None, active_only: bool = False) -> str:
    """
    Export all affiliate links to a JSON file.
    
    Args:
        output_path: Optional path for the output file. If None, generates a timestamped filename.
        active_only: If True, only exports active links. If False, exports all links.
        
    Returns:
        Path to the exported JSON file.
        
    Raises:
        PermissionError: When the output file cannot be written.
        OSError: When there's an OS error writing the file.
    """
    try:
        links = affiliate_db_manager.get_all(active_only=active_only)
        
        # Prepare data for export
        data = []
        for link in links:
            data.append({
                "id": link.id,
                "product_name": link.product_name,
                "affiliate_url": link.affiliate_url,
                "product_description": link.product_description or "",
                "category": link.category or "",
                "is_active": link.is_active,
                "created_at": link.created_at.isoformat() if link.created_at else None,
                "updated_at": link.updated_at.isoformat() if link.updated_at else None,
            })
        
        # Generate output path if not provided
        if output_path is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_path = str(get_project_root() / f"affiliate_links_export_{timestamp}.json")
        
        output_file = Path(output_path)
        
        # Ensure parent directory exists
        output_file.parent.mkdir(parents=True, exist_ok=True)
        
        # Write JSON file
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Exported {len(data)} affiliate links to {output_file}")
        return str(output_file)
        
    except PermissionError as e:
        logger.error(f"Permission denied writing export file '{output_path}': {e}")
        raise PermissionError(f"Cannot write export file '{output_path}': permission denied") from e
    except OSError as e:
        logger.error(f"OS error writing export file '{output_path}': {e}")
        raise OSError(f"Error writing export file '{output_path}': {e}") from e
    except Exception as e:
        logger.error(f"Unexpected error exporting affiliate links to JSON: {e}")
        raise RuntimeError(f"Error exporting affiliate links: {e}") from e


def export_affiliate_links_to_csv(output_path: Optional[str] = None, active_only: bool = False) -> str:
    """
    Export all affiliate links to a CSV file.
    
    Args:
        output_path: Optional path for the output file. If None, generates a timestamped filename.
        active_only: If True, only exports active links. If False, exports all links.
        
    Returns:
        Path to the exported CSV file.
        
    Raises:
        PermissionError: When the output file cannot be written.
        OSError: When there's an OS error writing the file.
    """
    try:
        links = affiliate_db_manager.get_all(active_only=active_only)
        
        # Generate output path if not provided
        if output_path is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_path = str(get_project_root() / f"affiliate_links_export_{timestamp}.csv")
        
        output_file = Path(output_path)
        
        # Ensure parent directory exists
        output_file.parent.mkdir(parents=True, exist_ok=True)
        
        # Write CSV file
        with open(output_file, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(
                f,
                fieldnames=["id", "product_name", "affiliate_url", "product_description", "category", "is_active", "created_at", "updated_at"],
            )
            writer.writeheader()
            
            for link in links:
                writer.writerow({
                    "id": link.id,
                    "product_name": link.product_name,
                    "affiliate_url": link.affiliate_url,
                    "product_description": link.product_description or "",
                    "category": link.category or "",
                    "is_active": "Active" if link.is_active else "Inactive",
                    "created_at": link.created_at.isoformat() if link.created_at else "",
                    "updated_at": link.updated_at.isoformat() if link.updated_at else "",
                })
        
        logger.info(f"Exported {len(links)} affiliate links to {output_file}")
        return str(output_file)
        
    except PermissionError as e:
        logger.error(f"Permission denied writing export file '{output_path}': {e}")
        raise PermissionError(f"Cannot write export file '{output_path}': permission denied") from e
    except OSError as e:
        logger.error(f"OS error writing export file '{output_path}': {e}")
        raise OSError(f"Error writing export file '{output_path}': {e}") from e
    except Exception as e:
        logger.error(f"Unexpected error exporting affiliate links to CSV: {e}")
        raise RuntimeError(f"Error exporting affiliate links: {e}") from e


def export_output_files(product_name: Optional[str] = None, output_path: Optional[str] = None) -> str:
    """
    Export research output files (markdown files and images) to a zip archive.
    
    Args:
        product_name: Optional product name to filter files. If None, exports all output files.
        output_path: Optional path for the output zip file. If None, generates a timestamped filename.
        
    Returns:
        Path to the exported zip file.
        
    Raises:
        FileNotFoundError: When the output directory doesn't exist.
        PermissionError: When the zip file cannot be created.
        OSError: When there's an OS error creating the zip file.
    """
    try:
        import zipfile
        
        output_dir = Path(get_project_root() / OUTPUT_DIR)
        
        if not output_dir.exists():
            error_msg = f"Output directory does not exist: {output_dir}"
            logger.error(error_msg)
            raise FileNotFoundError(error_msg)
        
        # Generate output path if not provided
        if output_path is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            if product_name:
                safe_name = "".join(c for c in product_name if c.isalnum() or c in (" ", "-", "_")).strip()[:50]
                safe_name = safe_name.replace(" ", "_")
                output_path = str(get_project_root() / f"output_export_{safe_name}_{timestamp}.zip")
            else:
                output_path = str(get_project_root() / f"output_export_{timestamp}.zip")
        
        zip_path = Path(output_path)
        
        # Ensure parent directory exists
        zip_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Create zip file
        files_added = 0
        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zipf:
            # Add markdown files
            for md_file in output_dir.glob("*.md"):
                if product_name is None or product_name.lower() in md_file.stem.lower():
                    zipf.write(md_file, md_file.name)
                    files_added += 1
            
            # Add images directory if it exists
            images_dir = output_dir / "images"
            if images_dir.exists():
                for img_file in images_dir.glob("*"):
                    if img_file.is_file():
                        if product_name is None or product_name.lower() in img_file.stem.lower():
                            zipf.write(img_file, f"images/{img_file.name}")
                            files_added += 1
        
        logger.info(f"Exported {files_added} files to {zip_path}")
        return str(zip_path)
        
    except FileNotFoundError:
        raise
    except PermissionError as e:
        logger.error(f"Permission denied creating zip file '{output_path}': {e}")
        raise PermissionError(f"Cannot create zip file '{output_path}': permission denied") from e
    except OSError as e:
        logger.error(f"OS error creating zip file '{output_path}': {e}")
        raise OSError(f"Error creating zip file '{output_path}': {e}") from e
    except Exception as e:
        logger.error(f"Unexpected error exporting output files: {e}")
        raise RuntimeError(f"Error exporting output files: {e}") from e

