"""
Pytest configuration and fixtures for YouTube Product Crew tests.
"""

# Standard library imports
import sys
from pathlib import Path
from typing import Any, Dict
from unittest.mock import patch

import pytest

# Add src directory to path for imports
src_path = Path(__file__).parent.parent / "src"
if str(src_path) not in sys.path:
    sys.path.insert(0, str(src_path))


@pytest.fixture
def mock_config_values() -> Dict[str, Any]:
    """
    Mock configuration values for testing.
    
    Returns:
        Dictionary of mock config values.
    """
    return {
        "validation": {
            "max_url_length": 500,
            "max_title_length": 200,
            "min_title_length": 2,
            "min_product_name_length": 2,
            "max_keyword_length": 200,
            "max_individual_keyword_length": 50,
            "max_description_length": 5000,
            "max_category_length": 100,
            "min_category_length": 2,
            "max_search_term_length": 200,
        }
    }


@pytest.fixture
def patch_config_loader(mock_config_values: Dict[str, Any]) -> Any:
    """
    Patch config_loader.get_config_value to return mock values.
    
    Args:
        mock_config_values: Dictionary of mock config values.
        
    Yields:
        Mock object for get_config_value.
    """
    with patch("youtube_product_crew.validation.get_config_value") as mock_get_config:
        def get_config_side_effect(section: str, key: str, default: Any = None) -> Any:
            return mock_config_values.get(section, {}).get(key, default)
        
        mock_get_config.side_effect = get_config_side_effect
        yield mock_get_config

