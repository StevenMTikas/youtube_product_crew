"""
Cache manager for research results to reduce API costs.

This module provides caching functionality for research results, allowing
the application to reuse previously generated research reports for the
same product instead of making expensive API calls.
"""

# Standard library imports
import hashlib
import json
import re
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, Optional

# Local application imports
from .config_loader import get_config_value
from .constants import OUTPUT_DIR
from .logging_config import get_logger
from .utils import get_project_root

logger = get_logger(__name__)

# Cache directory name
CACHE_DIR = "cache"


def _normalize_product_name(product_name: str) -> str:
    """
    Normalize product name for consistent cache key generation.
    
    Normalizes whitespace by collapsing multiple whitespace characters into
    a single space, then converts to lowercase and replaces spaces/hyphens
    with underscores. This ensures that "Product Name" and "  Product  Name  "
    generate the same cache key.
    
    Args:
        product_name: Product name to normalize.
        
    Returns:
        Normalized product name (lowercase, stripped, whitespace normalized,
        spaces and hyphens replaced with underscores).
    """
    # Strip leading/trailing whitespace
    normalized = product_name.strip()
    # Collapse multiple whitespace characters into a single space
    normalized = re.sub(r"\s+", " ", normalized)
    # Convert to lowercase and replace spaces/hyphens with underscores
    return normalized.lower().replace(" ", "_").replace("-", "_")


def _get_cache_key(product_name: str) -> str:
    """
    Generate a cache key from product name.
    
    Uses MD5 hash to create a consistent, filesystem-safe cache key.
    
    Args:
        product_name: Product name to generate cache key for.
        
    Returns:
        MD5 hash of normalized product name.
    """
    normalized = _normalize_product_name(product_name)
    return hashlib.md5(normalized.encode("utf-8")).hexdigest()


def _get_cache_dir() -> Path:
    """
    Get the cache directory path.
    
    Returns:
        Path object pointing to the cache directory.
        
    Raises:
        PermissionError: When the cache directory cannot be created.
        OSError: When there's an OS error creating the cache directory.
    """
    cache_dir = get_project_root() / CACHE_DIR
    
    try:
        cache_dir.mkdir(parents=True, exist_ok=True)
        logger.debug(f"Cache directory: {cache_dir}")
        return cache_dir
    except PermissionError as e:
        logger.error(f"Permission denied creating cache directory '{cache_dir}': {e}")
        raise PermissionError(f"Cannot create cache directory '{cache_dir}': permission denied") from e
    except OSError as e:
        logger.error(f"OS error creating cache directory '{cache_dir}': {e}")
        raise OSError(f"Error creating cache directory '{cache_dir}': {e}") from e


def _get_cache_file_path(product_name: str) -> Path:
    """
    Get the cache file path for a product.
    
    Args:
        product_name: Product name to get cache path for.
        
    Returns:
        Path object pointing to the cache file.
    """
    cache_dir = _get_cache_dir()
    cache_key = _get_cache_key(product_name)
    return cache_dir / f"{cache_key}.json"


def _is_cache_expired(cache_data: Dict[str, Any]) -> bool:
    """
    Check if cache entry has expired.
    
    Args:
        cache_data: Cache data dictionary containing timestamp.
        
    Returns:
        True if cache is expired, False otherwise.
    """
    if "timestamp" not in cache_data:
        return True
    
    try:
        cache_timestamp = datetime.fromisoformat(cache_data["timestamp"])
        cache_duration_hours = get_config_value("cache", "duration_hours", 24 * 7)  # Default: 7 days
        expiration_time = cache_timestamp + timedelta(hours=cache_duration_hours)
        
        return datetime.now() > expiration_time
    except (ValueError, TypeError) as e:
        logger.warning(f"Error parsing cache timestamp: {e}")
        return True


def get_cached_research(product_name: str) -> Optional[Dict[str, Any]]:
    """
    Retrieve cached research results for a product.
    
    Checks if cached research exists and is still valid (not expired).
    Returns None if no cache exists or cache is expired.
    
    Args:
        product_name: Product name to retrieve cache for.
        
    Returns:
        Dictionary containing cached research results, or None if not found/expired.
        Dictionary structure:
        {
            "product_name": str,
            "timestamp": str (ISO format),
            "openai_research": str (file content),
            "deepseek_research": str (file content),
            "gemini_research": str (file content),
            "final_report": str (file content)
        }
    """
    try:
        cache_file = _get_cache_file_path(product_name)
        
        if not cache_file.exists():
            logger.debug(f"No cache found for product: {product_name}")
            return None
        
        # Read cache file
        try:
            with open(cache_file, "r", encoding="utf-8") as f:
                cache_data = json.load(f)
        except json.JSONDecodeError as e:
            logger.warning(f"Invalid JSON in cache file '{cache_file}': {e}")
            return None
        except PermissionError as e:
            logger.warning(f"Permission denied reading cache file '{cache_file}': {e}")
            return None
        except OSError as e:
            logger.warning(f"OS error reading cache file '{cache_file}': {e}")
            return None
        
        # Validate cache structure
        if not isinstance(cache_data, dict):
            logger.warning(f"Invalid cache data structure in '{cache_file}'")
            return None
        
        # Check if cache is expired
        if _is_cache_expired(cache_data):
            logger.info(f"Cache expired for product: {product_name}")
            return None
        
        # Verify product name matches (safety check)
        cached_product = cache_data.get("product_name", "")
        if cached_product.lower() != product_name.strip().lower():
            logger.warning(
                f"Cache product name mismatch: expected '{product_name}', got '{cached_product}'"
            )
            return None
        
        logger.info(f"✅ Cache hit for product: {product_name}")
        return cache_data
        
    except Exception as e:
        logger.warning(f"Error retrieving cache for product '{product_name}': {e}")
        return None


def save_research_cache(product_name: str, research_results: Dict[str, str]) -> bool:
    """
    Save research results to cache.
    
    Args:
        product_name: Product name to cache results for.
        research_results: Dictionary containing research file contents.
            Expected keys: "openai_research", "deepseek_research", "gemini_research", "final_report"
            Values should be file content strings.
        
    Returns:
        True if cache was saved successfully, False otherwise.
    """
    try:
        cache_file = _get_cache_file_path(product_name)
        
        # Prepare cache data
        cache_data = {
            "product_name": product_name.strip(),
            "timestamp": datetime.now().isoformat(),
            **research_results,
        }
        
        # Write cache file
        try:
            with open(cache_file, "w", encoding="utf-8") as f:
                json.dump(cache_data, f, indent=2, ensure_ascii=False)
            logger.info(f"✅ Cached research results for product: {product_name}")
            return True
        except PermissionError as e:
            logger.error(f"Permission denied writing cache file '{cache_file}': {e}")
            return False
        except OSError as e:
            logger.error(f"OS error writing cache file '{cache_file}': {e}")
            return False
            
    except Exception as e:
        logger.error(f"Error saving cache for product '{product_name}': {e}")
        return False


def clear_cache(product_name: Optional[str] = None) -> int:
    """
    Clear cache entries.
    
    Args:
        product_name: Optional product name to clear cache for.
            If None, clears all cache entries.
        
    Returns:
        Number of cache files deleted.
    """
    try:
        cache_dir = _get_cache_dir()
        
        if product_name:
            # Clear specific product cache
            cache_file = _get_cache_file_path(product_name)
            if cache_file.exists():
                try:
                    cache_file.unlink()
                    logger.info(f"Cleared cache for product: {product_name}")
                    return 1
                except PermissionError as e:
                    logger.error(f"Permission denied deleting cache file '{cache_file}': {e}")
                    return 0
                except OSError as e:
                    logger.error(f"OS error deleting cache file '{cache_file}': {e}")
                    return 0
            return 0
        else:
            # Clear all cache files
            deleted_count = 0
            for cache_file in cache_dir.glob("*.json"):
                try:
                    cache_file.unlink()
                    deleted_count += 1
                except PermissionError as e:
                    logger.warning(f"Permission denied deleting cache file '{cache_file}': {e}")
                except OSError as e:
                    logger.warning(f"OS error deleting cache file '{cache_file}': {e}")
            
            logger.info(f"Cleared {deleted_count} cache files")
            return deleted_count
            
    except Exception as e:
        logger.error(f"Error clearing cache: {e}")
        return 0


def get_cache_info() -> Dict[str, Any]:
    """
    Get information about the cache.
    
    Returns:
        Dictionary containing cache statistics:
        {
            "cache_dir": str,
            "total_files": int,
            "total_size_bytes": int,
            "oldest_entry": Optional[str],
            "newest_entry": Optional[str]
        }
    """
    try:
        cache_dir = _get_cache_dir()
        cache_files = list(cache_dir.glob("*.json"))
        
        total_size = 0
        oldest_timestamp = None
        newest_timestamp = None
        
        for cache_file in cache_files:
            try:
                # Get file size
                total_size += cache_file.stat().st_size
                
                # Read timestamp
                with open(cache_file, "r", encoding="utf-8") as f:
                    cache_data = json.load(f)
                    timestamp_str = cache_data.get("timestamp")
                    if timestamp_str:
                        timestamp = datetime.fromisoformat(timestamp_str)
                        if oldest_timestamp is None or timestamp < oldest_timestamp:
                            oldest_timestamp = timestamp
                        if newest_timestamp is None or timestamp > newest_timestamp:
                            newest_timestamp = timestamp
            except Exception:
                # Skip files that can't be read
                continue
        
        return {
            "cache_dir": str(cache_dir),
            "total_files": len(cache_files),
            "total_size_bytes": total_size,
            "oldest_entry": oldest_timestamp.isoformat() if oldest_timestamp else None,
            "newest_entry": newest_timestamp.isoformat() if newest_timestamp else None,
        }
    except Exception as e:
        logger.error(f"Error getting cache info: {e}")
        return {
            "cache_dir": str(_get_cache_dir()),
            "total_files": 0,
            "total_size_bytes": 0,
            "oldest_entry": None,
            "newest_entry": None,
        }

