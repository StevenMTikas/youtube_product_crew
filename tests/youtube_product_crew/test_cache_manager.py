"""
Unit tests for cache_manager module.

Tests cache management functions with comprehensive edge cases, performance metrics,
and validation tests. Mocks file system operations and configuration.
"""

# Standard library imports
import json
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any
from unittest.mock import MagicMock, mock_open, patch

import pytest

# Add src directory to path for imports
src_path = Path(__file__).parent.parent.parent / "src"
sys.path.insert(0, str(src_path))

# Local application imports
from youtube_product_crew import cache_manager


class TestNormalizeProductName:
    """Test cases for _normalize_product_name function."""

    def test_normalize_product_name_basic(self) -> None:
        """Test normalizing basic product name."""
        result = cache_manager._normalize_product_name("Amazon Fire TV")
        assert result == "amazon_fire_tv"

    def test_normalize_product_name_with_spaces(self) -> None:
        """Test normalizing product name with multiple spaces."""
        result = cache_manager._normalize_product_name("Product   Name")
        assert result == "product_name"

    def test_normalize_product_name_with_dashes(self) -> None:
        """Test normalizing product name with dashes."""
        result = cache_manager._normalize_product_name("Product-Name")
        assert result == "product_name"

    def test_normalize_product_name_with_leading_trailing_spaces(self) -> None:
        """Test normalizing product name with leading/trailing spaces."""
        result = cache_manager._normalize_product_name("  Product Name  ")
        assert result == "product_name"

    def test_normalize_product_name_lowercase(self) -> None:
        """Test that product name is converted to lowercase."""
        result = cache_manager._normalize_product_name("PRODUCT NAME")
        assert result == "product_name"

    def test_normalize_product_name_empty(self) -> None:
        """Test normalizing empty product name."""
        result = cache_manager._normalize_product_name("")
        assert result == ""

    def test_normalize_product_name_whitespace_only(self) -> None:
        """Test normalizing whitespace-only product name."""
        result = cache_manager._normalize_product_name("   ")
        assert result == ""


class TestGetCacheKey:
    """Test cases for _get_cache_key function."""

    def test_get_cache_key_consistent(self) -> None:
        """Test that cache key is consistent for same input."""
        key1 = cache_manager._get_cache_key("Product Name")
        key2 = cache_manager._get_cache_key("Product Name")
        assert key1 == key2

    def test_get_cache_key_case_insensitive(self) -> None:
        """Test that cache key is case insensitive."""
        key1 = cache_manager._get_cache_key("Product Name")
        key2 = cache_manager._get_cache_key("product name")
        assert key1 == key2

    def test_get_cache_key_whitespace_insensitive(self) -> None:
        """Test that cache key ignores whitespace differences."""
        key1 = cache_manager._get_cache_key("Product Name")
        key2 = cache_manager._get_cache_key("  Product  Name  ")
        assert key1 == key2

    def test_get_cache_key_format(self) -> None:
        """Test that cache key is valid MD5 hash format."""
        key = cache_manager._get_cache_key("Test Product")
        assert len(key) == 32  # MD5 hash is 32 hex characters
        assert all(c in "0123456789abcdef" for c in key)


class TestGetCacheDir:
    """Test cases for _get_cache_dir function."""

    def test_get_cache_dir_creates_directory(self, tmp_path: Path) -> None:
        """Test that cache directory is created if it doesn't exist."""
        with patch("youtube_product_crew.cache_manager.get_project_root") as mock_root:
            mock_root.return_value = tmp_path
            cache_dir = cache_manager._get_cache_dir()
            assert cache_dir.exists()
            assert cache_dir.name == "cache"

    def test_get_cache_dir_existing_directory(self, tmp_path: Path) -> None:
        """Test that existing cache directory is used."""
        cache_path = tmp_path / "cache"
        cache_path.mkdir()

        with patch("youtube_product_crew.cache_manager.get_project_root") as mock_root:
            mock_root.return_value = tmp_path
            cache_dir = cache_manager._get_cache_dir()
            assert cache_dir == cache_path

    def test_get_cache_dir_permission_error(self) -> None:
        """Test handling of permission error."""
        with patch("youtube_product_crew.cache_manager.get_project_root") as mock_root, patch(
            "pathlib.Path.mkdir", side_effect=PermissionError("Permission denied")
        ):
            mock_root.return_value = Path("/test")
            with pytest.raises(PermissionError):
                cache_manager._get_cache_dir()

    def test_get_cache_dir_os_error(self) -> None:
        """Test handling of OS error."""
        with patch("youtube_product_crew.cache_manager.get_project_root") as mock_root, patch(
            "pathlib.Path.mkdir", side_effect=OSError("OS error")
        ):
            mock_root.return_value = Path("/test")
            with pytest.raises(OSError):
                cache_manager._get_cache_dir()


class TestGetCacheFilePath:
    """Test cases for _get_cache_file_path function."""

    def test_get_cache_file_path_format(self, tmp_path: Path) -> None:
        """Test that cache file path has correct format."""
        with patch("youtube_product_crew.cache_manager.get_project_root") as mock_root:
            mock_root.return_value = tmp_path
            cache_file = cache_manager._get_cache_file_path("Test Product")
            assert cache_file.suffix == ".json"
            assert cache_file.parent.name == "cache"


class TestIsCacheExpired:
    """Test cases for _is_cache_expired function."""

    def test_is_cache_expired_no_timestamp(self, patch_config_loader: Any) -> None:
        """Test that cache without timestamp is expired."""
        cache_data = {"product_name": "Test"}
        assert cache_manager._is_cache_expired(cache_data) is True

    def test_is_cache_expired_valid_cache(self, patch_config_loader: Any) -> None:
        """Test that valid cache is not expired."""
        timestamp = datetime.now().isoformat()
        cache_data = {"timestamp": timestamp, "product_name": "Test"}

        with patch("youtube_product_crew.cache_manager.get_config_value") as mock_config:
            mock_config.return_value = 24 * 7  # 7 days
            assert cache_manager._is_cache_expired(cache_data) is False

    def test_is_cache_expired_old_cache(self, patch_config_loader: Any) -> None:
        """Test that old cache is expired."""
        old_timestamp = (datetime.now() - timedelta(days=8)).isoformat()
        cache_data = {"timestamp": old_timestamp, "product_name": "Test"}

        with patch("youtube_product_crew.cache_manager.get_config_value") as mock_config:
            mock_config.return_value = 24 * 7  # 7 days
            assert cache_manager._is_cache_expired(cache_data) is True

    def test_is_cache_expired_invalid_timestamp(self, patch_config_loader: Any) -> None:
        """Test that cache with invalid timestamp is expired."""
        cache_data = {"timestamp": "invalid", "product_name": "Test"}
        assert cache_manager._is_cache_expired(cache_data) is True

    def test_is_cache_expired_custom_duration(self, patch_config_loader: Any) -> None:
        """Test cache expiration with custom duration."""
        timestamp = (datetime.now() - timedelta(hours=25)).isoformat()
        cache_data = {"timestamp": timestamp, "product_name": "Test"}

        with patch("youtube_product_crew.cache_manager.get_config_value") as mock_config:
            mock_config.return_value = 24  # 1 day
            assert cache_manager._is_cache_expired(cache_data) is True


class TestGetCachedResearch:
    """Test cases for get_cached_research function."""

    def test_get_cached_research_not_found(self, tmp_path: Path) -> None:
        """Test retrieving non-existent cache."""
        with patch("youtube_product_crew.cache_manager.get_project_root") as mock_root:
            mock_root.return_value = tmp_path
            result = cache_manager.get_cached_research("Non-existent Product")
            assert result is None

    def test_get_cached_research_success(self, tmp_path: Path) -> None:
        """Test successfully retrieving cached research."""
        cache_dir = tmp_path / "cache"
        cache_dir.mkdir()
        cache_file = cache_dir / "test_hash.json"

        cache_data = {
            "product_name": "Test Product",
            "timestamp": datetime.now().isoformat(),
            "openai_research": "Research content",
        }

        with patch("youtube_product_crew.cache_manager.get_project_root") as mock_root, patch(
            "youtube_product_crew.cache_manager._get_cache_key"
        ) as mock_key, patch(
            "youtube_product_crew.cache_manager.get_config_value"
        ) as mock_config:
            mock_root.return_value = tmp_path
            mock_key.return_value = "test_hash"
            mock_config.return_value = 24 * 7

            cache_file.write_text(json.dumps(cache_data), encoding="utf-8")
            result = cache_manager.get_cached_research("Test Product")

            assert result is not None
            assert result["product_name"] == "Test Product"
            assert result["openai_research"] == "Research content"

    def test_get_cached_research_expired(self, tmp_path: Path) -> None:
        """Test retrieving expired cache."""
        cache_dir = tmp_path / "cache"
        cache_dir.mkdir()
        cache_file = cache_dir / "test_hash.json"

        old_timestamp = (datetime.now() - timedelta(days=8)).isoformat()
        cache_data = {
            "product_name": "Test Product",
            "timestamp": old_timestamp,
            "openai_research": "Research content",
        }

        with patch("youtube_product_crew.cache_manager.get_project_root") as mock_root, patch(
            "youtube_product_crew.cache_manager._get_cache_key"
        ) as mock_key, patch(
            "youtube_product_crew.cache_manager.get_config_value"
        ) as mock_config:
            mock_root.return_value = tmp_path
            mock_key.return_value = "test_hash"
            mock_config.return_value = 24 * 7  # 7 days

            cache_file.write_text(json.dumps(cache_data), encoding="utf-8")
            result = cache_manager.get_cached_research("Test Product")

            assert result is None

    def test_get_cached_research_invalid_json(self, tmp_path: Path) -> None:
        """Test handling of invalid JSON in cache file."""
        cache_dir = tmp_path / "cache"
        cache_dir.mkdir()
        cache_file = cache_dir / "test_hash.json"

        with patch("youtube_product_crew.cache_manager.get_project_root") as mock_root, patch(
            "youtube_product_crew.cache_manager._get_cache_key"
        ) as mock_key:
            mock_root.return_value = tmp_path
            mock_key.return_value = "test_hash"

            cache_file.write_text("invalid json", encoding="utf-8")
            result = cache_manager.get_cached_research("Test Product")

            assert result is None

    def test_get_cached_research_product_name_mismatch(self, tmp_path: Path) -> None:
        """Test handling of product name mismatch."""
        cache_dir = tmp_path / "cache"
        cache_dir.mkdir()
        cache_file = cache_dir / "test_hash.json"

        cache_data = {
            "product_name": "Different Product",
            "timestamp": datetime.now().isoformat(),
            "openai_research": "Research content",
        }

        with patch("youtube_product_crew.cache_manager.get_project_root") as mock_root, patch(
            "youtube_product_crew.cache_manager._get_cache_key"
        ) as mock_key, patch(
            "youtube_product_crew.cache_manager.get_config_value"
        ) as mock_config:
            mock_root.return_value = tmp_path
            mock_key.return_value = "test_hash"
            mock_config.return_value = 24 * 7

            cache_file.write_text(json.dumps(cache_data), encoding="utf-8")
            result = cache_manager.get_cached_research("Test Product")

            assert result is None

    def test_get_cached_research_permission_error(self, tmp_path: Path) -> None:
        """Test handling of permission error reading cache."""
        cache_dir = tmp_path / "cache"
        cache_dir.mkdir()

        with patch("youtube_product_crew.cache_manager.get_project_root") as mock_root, patch(
            "youtube_product_crew.cache_manager._get_cache_key"
        ) as mock_key, patch("builtins.open", side_effect=PermissionError("Permission denied")):
            mock_root.return_value = tmp_path
            mock_key.return_value = "test_hash"

            result = cache_manager.get_cached_research("Test Product")
            assert result is None


class TestSaveResearchCache:
    """Test cases for save_research_cache function."""

    def test_save_research_cache_success(self, tmp_path: Path) -> None:
        """Test successfully saving research cache."""
        cache_dir = tmp_path / "cache"

        research_results = {
            "openai_research": "Research content",
            "deepseek_research": "DeepSeek content",
        }

        with patch("youtube_product_crew.cache_manager.get_project_root") as mock_root, patch(
            "youtube_product_crew.cache_manager._get_cache_key"
        ) as mock_key:
            mock_root.return_value = tmp_path
            mock_key.return_value = "test_hash"

            result = cache_manager.save_research_cache("Test Product", research_results)
            assert result is True

            cache_file = cache_dir / "test_hash.json"
            assert cache_file.exists()
            saved_data = json.loads(cache_file.read_text(encoding="utf-8"))
            assert saved_data["product_name"] == "Test Product"
            assert saved_data["openai_research"] == "Research content"

    def test_save_research_cache_permission_error(self, tmp_path: Path) -> None:
        """Test handling of permission error saving cache."""
        research_results = {"openai_research": "Research content"}

        with patch("youtube_product_crew.cache_manager.get_project_root") as mock_root, patch(
            "youtube_product_crew.cache_manager._get_cache_key"
        ) as mock_key, patch("builtins.open", side_effect=PermissionError("Permission denied")):
            mock_root.return_value = tmp_path
            mock_key.return_value = "test_hash"

            result = cache_manager.save_research_cache("Test Product", research_results)
            assert result is False

    def test_save_research_cache_os_error(self, tmp_path: Path) -> None:
        """Test handling of OS error saving cache."""
        research_results = {"openai_research": "Research content"}

        with patch("youtube_product_crew.cache_manager.get_project_root") as mock_root, patch(
            "youtube_product_crew.cache_manager._get_cache_key"
        ) as mock_key, patch("builtins.open", side_effect=OSError("OS error")):
            mock_root.return_value = tmp_path
            mock_key.return_value = "test_hash"

            result = cache_manager.save_research_cache("Test Product", research_results)
            assert result is False

    def test_save_research_cache_strips_product_name(self, tmp_path: Path) -> None:
        """Test that product name is stripped when saving."""
        cache_dir = tmp_path / "cache"
        research_results = {"openai_research": "Research content"}

        with patch("youtube_product_crew.cache_manager.get_project_root") as mock_root, patch(
            "youtube_product_crew.cache_manager._get_cache_key"
        ) as mock_key:
            mock_root.return_value = tmp_path
            mock_key.return_value = "test_hash"

            cache_manager.save_research_cache("  Test Product  ", research_results)
            cache_file = cache_dir / "test_hash.json"
            saved_data = json.loads(cache_file.read_text(encoding="utf-8"))
            assert saved_data["product_name"] == "Test Product"


class TestClearCache:
    """Test cases for clear_cache function."""

    def test_clear_cache_specific_product(self, tmp_path: Path) -> None:
        """Test clearing cache for specific product."""
        cache_dir = tmp_path / "cache"
        cache_dir.mkdir()
        cache_file = cache_dir / "test_hash.json"
        cache_file.write_text('{"test": "data"}')

        with patch("youtube_product_crew.cache_manager.get_project_root") as mock_root, patch(
            "youtube_product_crew.cache_manager._get_cache_key"
        ) as mock_key:
            mock_root.return_value = tmp_path
            mock_key.return_value = "test_hash"

            result = cache_manager.clear_cache("Test Product")
            assert result == 1
            assert not cache_file.exists()

    def test_clear_cache_all_products(self, tmp_path: Path) -> None:
        """Test clearing all cache files."""
        cache_dir = tmp_path / "cache"
        cache_dir.mkdir()
        for i in range(3):
            (cache_dir / f"file{i}.json").write_text('{"test": "data"}')

        with patch("youtube_product_crew.cache_manager.get_project_root") as mock_root:
            mock_root.return_value = tmp_path

            result = cache_manager.clear_cache()
            assert result == 3
            assert len(list(cache_dir.glob("*.json"))) == 0

    def test_clear_cache_nonexistent_product(self, tmp_path: Path) -> None:
        """Test clearing cache for non-existent product."""
        with patch("youtube_product_crew.cache_manager.get_project_root") as mock_root, patch(
            "youtube_product_crew.cache_manager._get_cache_key"
        ) as mock_key:
            mock_root.return_value = tmp_path
            mock_key.return_value = "nonexistent"

            result = cache_manager.clear_cache("Non-existent Product")
            assert result == 0

    def test_clear_cache_permission_error(self, tmp_path: Path) -> None:
        """Test handling of permission error clearing cache."""
        cache_dir = tmp_path / "cache"
        cache_dir.mkdir()
        cache_file = cache_dir / "test_hash.json"
        cache_file.write_text('{"test": "data"}')

        with patch("youtube_product_crew.cache_manager.get_project_root") as mock_root, patch(
            "youtube_product_crew.cache_manager._get_cache_key"
        ) as mock_key, patch("pathlib.Path.unlink", side_effect=PermissionError("Permission denied")):
            mock_root.return_value = tmp_path
            mock_key.return_value = "test_hash"

            result = cache_manager.clear_cache("Test Product")
            assert result == 0


class TestGetCacheInfo:
    """Test cases for get_cache_info function."""

    def test_get_cache_info_empty_cache(self, tmp_path: Path) -> None:
        """Test getting info for empty cache."""
        cache_dir = tmp_path / "cache"
        cache_dir.mkdir()

        with patch("youtube_product_crew.cache_manager.get_project_root") as mock_root:
            mock_root.return_value = tmp_path

            info = cache_manager.get_cache_info()
            assert info["total_files"] == 0
            assert info["total_size_bytes"] == 0
            assert info["oldest_entry"] is None
            assert info["newest_entry"] is None

    def test_get_cache_info_with_files(self, tmp_path: Path) -> None:
        """Test getting info for cache with files."""
        cache_dir = tmp_path / "cache"
        cache_dir.mkdir()

        timestamp1 = (datetime.now() - timedelta(days=1)).isoformat()
        timestamp2 = datetime.now().isoformat()

        cache_data1 = {"timestamp": timestamp1, "product_name": "Product 1"}
        cache_data2 = {"timestamp": timestamp2, "product_name": "Product 2"}

        file1 = cache_dir / "file1.json"
        file2 = cache_dir / "file2.json"
        file1.write_text(json.dumps(cache_data1), encoding="utf-8")
        file2.write_text(json.dumps(cache_data2), encoding="utf-8")

        with patch("youtube_product_crew.cache_manager.get_project_root") as mock_root:
            mock_root.return_value = tmp_path

            info = cache_manager.get_cache_info()
            assert info["total_files"] == 2
            assert info["total_size_bytes"] > 0
            assert info["oldest_entry"] == timestamp1
            assert info["newest_entry"] == timestamp2

    def test_get_cache_info_with_invalid_files(self, tmp_path: Path) -> None:
        """Test getting info with invalid cache files."""
        cache_dir = tmp_path / "cache"
        cache_dir.mkdir()

        valid_file = cache_dir / "valid.json"
        invalid_file = cache_dir / "invalid.json"

        valid_file.write_text(json.dumps({"timestamp": datetime.now().isoformat()}), encoding="utf-8")
        invalid_file.write_text("invalid json", encoding="utf-8")

        with patch("youtube_product_crew.cache_manager.get_project_root") as mock_root:
            mock_root.return_value = tmp_path

            info = cache_manager.get_cache_info()
            assert info["total_files"] == 2
            assert info["oldest_entry"] is not None or info["newest_entry"] is not None


class TestCacheManagerEdgeCases:
    """Test cases for edge cases and boundary conditions."""

    def test_normalize_product_name_very_long(self) -> None:
        """Test normalizing very long product name."""
        long_name = "A" * 1000
        result = cache_manager._normalize_product_name(long_name)
        assert len(result) == 1000
        assert result == long_name.lower().replace(" ", "_").replace("-", "_")

    def test_get_cached_research_with_all_fields(self, tmp_path: Path) -> None:
        """Test retrieving cache with all research fields."""
        cache_dir = tmp_path / "cache"
        cache_dir.mkdir()
        cache_file = cache_dir / "test_hash.json"

        cache_data = {
            "product_name": "Test Product",
            "timestamp": datetime.now().isoformat(),
            "openai_research": "OpenAI content",
            "deepseek_research": "DeepSeek content",
            "gemini_research": "Gemini content",
            "final_report": "Final report content",
        }

        with patch("youtube_product_crew.cache_manager.get_project_root") as mock_root, patch(
            "youtube_product_crew.cache_manager._get_cache_key"
        ) as mock_key, patch(
            "youtube_product_crew.cache_manager.get_config_value"
        ) as mock_config:
            mock_root.return_value = tmp_path
            mock_key.return_value = "test_hash"
            mock_config.return_value = 24 * 7

            cache_file.write_text(json.dumps(cache_data), encoding="utf-8")
            result = cache_manager.get_cached_research("Test Product")

            assert result is not None
            assert result["openai_research"] == "OpenAI content"
            assert result["deepseek_research"] == "DeepSeek content"
            assert result["gemini_research"] == "Gemini content"
            assert result["final_report"] == "Final report content"

    def test_save_research_cache_empty_results(self, tmp_path: Path) -> None:
        """Test saving cache with empty research results."""
        cache_dir = tmp_path / "cache"
        research_results = {}

        with patch("youtube_product_crew.cache_manager.get_project_root") as mock_root, patch(
            "youtube_product_crew.cache_manager._get_cache_key"
        ) as mock_key:
            mock_root.return_value = tmp_path
            mock_key.return_value = "test_hash"

            result = cache_manager.save_research_cache("Test Product", research_results)
            assert result is True

            cache_file = cache_dir / "test_hash.json"
            assert cache_file.exists()


class TestCacheManagerPerformance:
    """Test cases for performance metrics."""

    def test_normalize_product_name_performance(self) -> None:
        """Test performance of normalize_product_name."""
        start_time = time.time()
        for _ in range(1000):
            cache_manager._normalize_product_name("Test Product Name")
        elapsed = time.time() - start_time
        assert elapsed < 0.1  # Should complete 1000 operations in under 100ms

    def test_get_cache_key_performance(self) -> None:
        """Test performance of get_cache_key."""
        start_time = time.time()
        for _ in range(1000):
            cache_manager._get_cache_key("Test Product Name")
        elapsed = time.time() - start_time
        assert elapsed < 0.5  # Should complete 1000 operations in under 500ms

    def test_get_cached_research_performance(self, tmp_path: Path) -> None:
        """Test performance of get_cached_research."""
        cache_dir = tmp_path / "cache"
        cache_dir.mkdir()
        cache_file = cache_dir / "test_hash.json"

        cache_data = {
            "product_name": "Test Product",
            "timestamp": datetime.now().isoformat(),
            "openai_research": "Research content",
        }

        with patch("youtube_product_crew.cache_manager.get_project_root") as mock_root, patch(
            "youtube_product_crew.cache_manager._get_cache_key"
        ) as mock_key, patch(
            "youtube_product_crew.cache_manager.get_config_value"
        ) as mock_config:
            mock_root.return_value = tmp_path
            mock_key.return_value = "test_hash"
            mock_config.return_value = 24 * 7

            cache_file.write_text(json.dumps(cache_data), encoding="utf-8")

            start_time = time.time()
            for _ in range(100):
                cache_manager.get_cached_research("Test Product")
            elapsed = time.time() - start_time
            assert elapsed < 1.0  # Should complete 100 operations in under 1 second

