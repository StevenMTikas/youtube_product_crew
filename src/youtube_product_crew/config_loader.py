"""
Configuration loader for YouTube Product Crew.

This module loads configuration values from YAML files, providing a centralized
way to manage configurable application settings without modifying code.
"""

# Standard library imports
from pathlib import Path
from typing import Any, Dict, Optional

# Third-party imports
import yaml

# Local application imports
from .constants import CONFIG_DIR
from .logging_config import get_logger

logger = get_logger(__name__)

# Global config cache
_config_cache: Optional[Dict[str, Any]] = None


def load_config(config_file: str = "app_config.yaml") -> Dict[str, Any]:
    """
    Load configuration from YAML file.
    
    Loads configuration values from the specified YAML file in the config directory.
    Uses caching to avoid reloading the file on every access. The config file is
    loaded once and cached for subsequent access.
    
    Args:
        config_file: Name of the configuration file (default: "app_config.yaml").
            File should be located in the config/ directory.
            
    Returns:
        Dictionary containing configuration values organized by section.
        
    Raises:
        FileNotFoundError: When the configuration file doesn't exist.
        yaml.YAMLError: When the YAML file is malformed.
        PermissionError: When the file cannot be read due to permissions.
        OSError: When there's an operating system error accessing the file.
    """
    global _config_cache
    
    # Return cached config if available
    if _config_cache is not None:
        return _config_cache
    
    # Resolve config file path
    config_path = Path(__file__).parent.parent.parent / CONFIG_DIR / config_file
    
    try:
        with open(config_path, "r", encoding="utf-8") as file:
            try:
                config_data = yaml.safe_load(file)
                if config_data is None:
                    logger.warning(f"Configuration file '{config_file}' is empty or contains no data")
                    _config_cache = {}
                    return {}
                
                # Cache the config
                _config_cache = config_data
                logger.debug(f"Successfully loaded configuration from '{config_file}'")
                return config_data
            except yaml.YAMLError as e:
                logger.error(f"Failed to parse YAML configuration file '{config_file}': {e}")
                raise yaml.YAMLError(f"Malformed YAML in configuration file '{config_file}': {e}") from e
    except FileNotFoundError:
        logger.warning(f"Configuration file not found: {config_path}, using defaults")
        _config_cache = {}
        return {}
    except PermissionError as e:
        logger.error(f"Permission denied reading configuration file '{config_file}': {e}")
        raise PermissionError(f"Cannot read configuration file '{config_file}': permission denied") from e
    except OSError as e:
        logger.error(f"OS error accessing configuration file '{config_file}': {e}")
        raise OSError(f"Error accessing configuration file '{config_file}': {e}") from e


def get_config_value(section: str, key: str, default: Any = None) -> Any:
    """
    Get a configuration value from a specific section.
    
    Retrieves a configuration value from the loaded config dictionary. If the
    section or key doesn't exist, returns the default value.
    
    Args:
        section: Configuration section name (e.g., "api", "database", "server").
        key: Configuration key name within the section.
        default: Default value to return if section or key doesn't exist.
            
    Returns:
        Configuration value, or default if not found.
    """
    try:
        config = load_config()
        if section in config and key in config[section]:
            return config[section][key]
        logger.debug(f"Config value '{section}.{key}' not found, using default: {default}")
        return default
    except Exception as e:
        logger.warning(f"Error loading config value '{section}.{key}': {e}, using default: {default}")
        return default


def reload_config() -> None:
    """
    Reload configuration from file, clearing the cache.
    
    Forces the configuration to be reloaded from the file on the next access.
    Useful when configuration file has been updated and changes need to be
    picked up without restarting the application.
    """
    global _config_cache
    _config_cache = None
    logger.debug("Configuration cache cleared, will reload on next access")

