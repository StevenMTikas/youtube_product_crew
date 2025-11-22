"""
Unit tests for url_tool module.

Tests URL search tool with comprehensive edge cases, performance metrics,
and validation tests. Mocks database and validation dependencies.
"""

# Standard library imports
import sys
import time
from pathlib import Path
from typing import Any, List
from unittest.mock import MagicMock, patch

import pytest

# Add src directory to path for imports
src_path = Path(__file__).parent.parent.parent.parent / "src"
sys.path.insert(0, str(src_path))

# Local application imports
from youtube_product_crew.tools import url_tool


class TestUrlSearchToolValidation:
    """Test cases for input validation in url_search_tool."""

    def test_valid_product_name(self, patch_config_loader: Any) -> None:
        """Test with valid product name."""
        mock_urls = []
        with patch("youtube_product_crew.tools.url_tool.db_manager") as mock_db:
            mock_db.get_relevant_urls_for_product.return_value = mock_urls
            result = url_tool.url_search_tool("Amazon Fire TV")
            assert "No relevant URLs found" in result

    def test_invalid_product_name_none(self, patch_config_loader: Any) -> None:
        """Test with None product name."""
        result = url_tool.url_search_tool(None)
        assert "Error" in result
        assert "Invalid product name" in result or "required" in result

    def test_invalid_product_name_empty(self, patch_config_loader: Any) -> None:
        """Test with empty product name."""
        result = url_tool.url_search_tool("")
        assert "Error" in result
        assert "Invalid product name" in result or "cannot be empty" in result

    def test_invalid_product_name_whitespace(self, patch_config_loader: Any) -> None:
        """Test with whitespace-only product name."""
        result = url_tool.url_search_tool("   ")
        assert "Error" in result
        assert "Invalid product name" in result or "cannot be empty" in result

    def test_invalid_max_urls_none(self, patch_config_loader: Any) -> None:
        """Test with None max_urls."""
        result = url_tool.url_search_tool("Product", max_urls=None)
        assert "Error" in result
        assert "max_urls must be a positive integer" in result

    def test_invalid_max_urls_zero(self, patch_config_loader: Any) -> None:
        """Test with zero max_urls."""
        result = url_tool.url_search_tool("Product", max_urls=0)
        assert "Error" in result
        assert "max_urls must be a positive integer" in result

    def test_invalid_max_urls_negative(self, patch_config_loader: Any) -> None:
        """Test with negative max_urls."""
        result = url_tool.url_search_tool("Product", max_urls=-1)
        assert "Error" in result
        assert "max_urls must be a positive integer" in result

    def test_max_urls_exceeds_limit(self, patch_config_loader: Any) -> None:
        """Test with max_urls exceeding config limit."""
        mock_urls = []
        with patch("youtube_product_crew.tools.url_tool.db_manager") as mock_db, patch(
            "youtube_product_crew.tools.url_tool.get_config_value"
        ) as mock_config:
            mock_config.return_value = 50
            mock_db.get_relevant_urls_for_product.return_value = mock_urls
            result = url_tool.url_search_tool("Product", max_urls=100)
            mock_config.assert_called()
            assert "No relevant URLs found" in result

    def test_product_name_with_whitespace_trimmed(self, patch_config_loader: Any) -> None:
        """Test that product name whitespace is trimmed."""
        mock_urls = []
        with patch("youtube_product_crew.tools.url_tool.db_manager") as mock_db:
            mock_db.get_relevant_urls_for_product.return_value = mock_urls
            url_tool.url_search_tool("  Product Name  ")
            mock_db.get_relevant_urls_for_product.assert_called_once_with("Product Name", limit=3)


class TestUrlSearchToolSuccess:
    """Test cases for successful URL retrieval."""

    def test_successful_search_single_url(self, patch_config_loader: Any) -> None:
        """Test successful search with single URL."""
        mock_url = MagicMock()
        mock_url.title = "Test Video"
        mock_url.url = "https://youtube.com/watch?v=test"
        mock_url.content_type = "youtube"
        mock_url.keywords = None
        mock_url.description = None

        with patch("youtube_product_crew.tools.url_tool.db_manager") as mock_db:
            mock_db.get_relevant_urls_for_product.return_value = [mock_url]
            result = url_tool.url_search_tool("Product")
            assert "Found 1 relevant URLs" in result
            assert "Test Video" in result
            assert "https://youtube.com/watch?v=test" in result
            assert "youtube" in result
            assert "Instructions for YouTube Description" in result

    def test_successful_search_multiple_urls(self, patch_config_loader: Any) -> None:
        """Test successful search with multiple URLs."""
        mock_urls = []
        for i in range(3):
            mock_url = MagicMock()
            mock_url.title = f"Video {i+1}"
            mock_url.url = f"https://youtube.com/watch?v=test{i+1}"
            mock_url.content_type = "youtube"
            mock_url.keywords = f"keyword{i+1}"
            mock_url.description = f"Description {i+1}"
            mock_urls.append(mock_url)

        with patch("youtube_product_crew.tools.url_tool.db_manager") as mock_db:
            mock_db.get_relevant_urls_for_product.return_value = mock_urls
            result = url_tool.url_search_tool("Product")
            assert "Found 3 relevant URLs" in result
            assert "Video 1" in result
            assert "Video 2" in result
            assert "Video 3" in result
            assert "keyword1" in result
            assert "Description 1" in result

    def test_successful_search_with_all_fields(self, patch_config_loader: Any) -> None:
        """Test successful search with all URL fields populated."""
        mock_url = MagicMock()
        mock_url.title = "Complete Video"
        mock_url.url = "https://youtube.com/watch?v=complete"
        mock_url.content_type = "youtube"
        mock_url.keywords = "product, review, unboxing"
        mock_url.description = "Full product review video"

        with patch("youtube_product_crew.tools.url_tool.db_manager") as mock_db:
            mock_db.get_relevant_urls_for_product.return_value = [mock_url]
            result = url_tool.url_search_tool("Product")
            assert "Complete Video" in result
            assert "product, review, unboxing" in result
            assert "Full product review video" in result

    def test_successful_search_without_optional_fields(self, patch_config_loader: Any) -> None:
        """Test successful search without optional fields."""
        mock_url = MagicMock()
        mock_url.title = "Minimal Video"
        mock_url.url = "https://youtube.com/watch?v=minimal"
        mock_url.content_type = "social"
        mock_url.keywords = None
        mock_url.description = None

        with patch("youtube_product_crew.tools.url_tool.db_manager") as mock_db:
            mock_db.get_relevant_urls_for_product.return_value = [mock_url]
            result = url_tool.url_search_tool("Product")
            assert "Minimal Video" in result
            # Check for URL field format specifically (with indentation and dash)
            # to avoid matching "Instructions for YouTube Description:" header
            assert "   - Keywords:" not in result
            assert "   - Description:" not in result

    def test_successful_search_with_custom_max_urls(self, patch_config_loader: Any) -> None:
        """Test successful search with custom max_urls parameter."""
        mock_urls = [MagicMock() for _ in range(5)]
        for i, url in enumerate(mock_urls):
            url.title = f"Video {i+1}"
            url.url = f"https://youtube.com/watch?v=test{i+1}"
            url.content_type = "youtube"
            url.keywords = None
            url.description = None

        with patch("youtube_product_crew.tools.url_tool.db_manager") as mock_db, patch(
            "youtube_product_crew.tools.url_tool.get_config_value"
        ) as mock_config:
            mock_config.return_value = 50
            mock_db.get_relevant_urls_for_product.return_value = mock_urls[:5]
            result = url_tool.url_search_tool("Product", max_urls=5)
            assert "Found 5 relevant URLs" in result
            mock_db.get_relevant_urls_for_product.assert_called_once_with("Product", limit=5)


class TestUrlSearchToolNotFound:
    """Test cases for when URLs are not found."""

    def test_no_urls_found(self, patch_config_loader: Any) -> None:
        """Test when no URLs are found in database."""
        with patch("youtube_product_crew.tools.url_tool.db_manager") as mock_db:
            mock_db.get_relevant_urls_for_product.return_value = []
            result = url_tool.url_search_tool("Non-existent Product")
            assert "No relevant URLs found" in result
            assert "Non-existent Product" in result

    def test_empty_list_returned(self, patch_config_loader: Any) -> None:
        """Test when empty list is returned from database."""
        with patch("youtube_product_crew.tools.url_tool.db_manager") as mock_db:
            mock_db.get_relevant_urls_for_product.return_value = []
            result = url_tool.url_search_tool("Product")
            assert "No relevant URLs found" in result


class TestUrlSearchToolErrorHandling:
    """Test cases for error handling."""

    def test_value_error_handling(self, patch_config_loader: Any) -> None:
        """Test handling of ValueError from validation."""
        with patch("youtube_product_crew.tools.url_tool.validate_product_name") as mock_validate:
            mock_validate.side_effect = ValueError("Invalid input")
            result = url_tool.url_search_tool("Product")
            assert "Error" in result
            assert "Invalid input" in result

    def test_attribute_error_handling(self, patch_config_loader: Any) -> None:
        """Test handling of AttributeError from database manager."""
        with patch("youtube_product_crew.tools.url_tool.db_manager") as mock_db:
            mock_db.get_relevant_urls_for_product.side_effect = AttributeError("Database error")
            result = url_tool.url_search_tool("Product")
            assert "Error" in result
            assert "Database error" in result

    def test_generic_exception_handling(self, patch_config_loader: Any) -> None:
        """Test handling of generic exceptions."""
        with patch("youtube_product_crew.tools.url_tool.db_manager") as mock_db:
            mock_db.get_relevant_urls_for_product.side_effect = Exception("Unexpected error")
            result = url_tool.url_search_tool("Product")
            assert "Error" in result
            assert "Unexpected error" in result


class TestUrlSearchToolEdgeCases:
    """Test cases for edge cases and boundary conditions."""

    def test_product_name_with_special_characters(self, patch_config_loader: Any) -> None:
        """Test product name with special characters."""
        mock_url = MagicMock()
        mock_url.title = "Test"
        mock_url.url = "https://youtube.com/watch?v=test"
        mock_url.content_type = "youtube"
        mock_url.keywords = None
        mock_url.description = None

        with patch("youtube_product_crew.tools.url_tool.db_manager") as mock_db:
            mock_db.get_relevant_urls_for_product.return_value = [mock_url]
            result = url_tool.url_search_tool("Product (2024) - Special Edition!")
            assert "Found 1 relevant URLs" in result

    def test_product_name_at_min_length(self, patch_config_loader: Any) -> None:
        """Test product name at minimum valid length."""
        mock_url = MagicMock()
        mock_url.title = "Test"
        mock_url.url = "https://youtube.com/watch?v=test"
        mock_url.content_type = "youtube"
        mock_url.keywords = None
        mock_url.description = None

        with patch("youtube_product_crew.tools.url_tool.db_manager") as mock_db:
            mock_db.get_relevant_urls_for_product.return_value = [mock_url]
            result = url_tool.url_search_tool("AB")
            assert "Found 1 relevant URLs" in result

    def test_product_name_at_max_length(self, patch_config_loader: Any) -> None:
        """Test product name at maximum valid length."""
        long_name = "A" * 200
        mock_url = MagicMock()
        mock_url.title = "Test"
        mock_url.url = "https://youtube.com/watch?v=test"
        mock_url.content_type = "youtube"
        mock_url.keywords = None
        mock_url.description = None

        with patch("youtube_product_crew.tools.url_tool.db_manager") as mock_db:
            mock_db.get_relevant_urls_for_product.return_value = [mock_url]
            result = url_tool.url_search_tool(long_name)
            assert "Found 1 relevant URLs" in result

    def test_max_urls_at_limit(self, patch_config_loader: Any) -> None:
        """Test max_urls at config limit."""
        mock_urls = [MagicMock() for _ in range(50)]
        for url in mock_urls:
            url.title = "Test"
            url.url = "https://youtube.com/watch?v=test"
            url.content_type = "youtube"
            url.keywords = None
            url.description = None

        with patch("youtube_product_crew.tools.url_tool.db_manager") as mock_db, patch(
            "youtube_product_crew.tools.url_tool.get_config_value"
        ) as mock_config:
            mock_config.return_value = 50
            mock_db.get_relevant_urls_for_product.return_value = mock_urls
            result = url_tool.url_search_tool("Product", max_urls=50)
            assert "Found 50 relevant URLs" in result

    def test_very_long_url_title(self, patch_config_loader: Any) -> None:
        """Test with very long URL title."""
        long_title = "A" * 200
        mock_url = MagicMock()
        mock_url.title = long_title
        mock_url.url = "https://youtube.com/watch?v=test"
        mock_url.content_type = "youtube"
        mock_url.keywords = None
        mock_url.description = None

        with patch("youtube_product_crew.tools.url_tool.db_manager") as mock_db:
            mock_db.get_relevant_urls_for_product.return_value = [mock_url]
            result = url_tool.url_search_tool("Product")
            assert long_title in result

    def test_very_long_keywords(self, patch_config_loader: Any) -> None:
        """Test with very long keywords string."""
        long_keywords = ", ".join([f"keyword{i}" for i in range(100)])
        mock_url = MagicMock()
        mock_url.title = "Test"
        mock_url.url = "https://youtube.com/watch?v=test"
        mock_url.content_type = "youtube"
        mock_url.keywords = long_keywords
        mock_url.description = None

        with patch("youtube_product_crew.tools.url_tool.db_manager") as mock_db:
            mock_db.get_relevant_urls_for_product.return_value = [mock_url]
            result = url_tool.url_search_tool("Product")
            assert "keyword0" in result

    def test_very_long_description(self, patch_config_loader: Any) -> None:
        """Test with very long description."""
        long_description = "A" * 1000
        mock_url = MagicMock()
        mock_url.title = "Test"
        mock_url.url = "https://youtube.com/watch?v=test"
        mock_url.content_type = "youtube"
        mock_url.keywords = None
        mock_url.description = long_description

        with patch("youtube_product_crew.tools.url_tool.db_manager") as mock_db:
            mock_db.get_relevant_urls_for_product.return_value = [mock_url]
            result = url_tool.url_search_tool("Product")
            assert long_description in result

    def test_different_content_types(self, patch_config_loader: Any) -> None:
        """Test with different content types."""
        content_types = ["youtube", "social", "other"]
        mock_urls = []
        for ct in content_types:
            mock_url = MagicMock()
            mock_url.title = f"{ct} content"
            mock_url.url = f"https://example.com/{ct}"
            mock_url.content_type = ct
            mock_url.keywords = None
            mock_url.description = None
            mock_urls.append(mock_url)

        with patch("youtube_product_crew.tools.url_tool.db_manager") as mock_db:
            mock_db.get_relevant_urls_for_product.return_value = mock_urls
            result = url_tool.url_search_tool("Product")
            assert "youtube" in result
            assert "social" in result
            assert "other" in result


class TestUrlSearchToolPerformance:
    """Test cases for performance metrics."""

    def test_search_performance(self, patch_config_loader: Any) -> None:
        """Test performance of URL search."""
        mock_urls = [MagicMock() for _ in range(3)]
        for url in mock_urls:
            url.title = "Test"
            url.url = "https://youtube.com/watch?v=test"
            url.content_type = "youtube"
            url.keywords = None
            url.description = None

        with patch("youtube_product_crew.tools.url_tool.db_manager") as mock_db:
            mock_db.get_relevant_urls_for_product.return_value = mock_urls
            start_time = time.time()
            for _ in range(100):
                url_tool.url_search_tool("Product")
            elapsed = time.time() - start_time
            assert elapsed < 1.0  # Should complete 100 searches in under 1 second

    def test_search_with_many_urls_performance(self, patch_config_loader: Any) -> None:
        """Test performance with many URLs."""
        mock_urls = [MagicMock() for _ in range(50)]
        for url in mock_urls:
            url.title = "Test Video"
            url.url = "https://youtube.com/watch?v=test"
            url.content_type = "youtube"
            url.keywords = "keyword1, keyword2"
            url.description = "Test description"

        with patch("youtube_product_crew.tools.url_tool.db_manager") as mock_db, patch(
            "youtube_product_crew.tools.url_tool.get_config_value"
        ) as mock_config:
            mock_config.return_value = 50
            mock_db.get_relevant_urls_for_product.return_value = mock_urls
            start_time = time.time()
            result = url_tool.url_search_tool("Product", max_urls=50)
            elapsed = time.time() - start_time
            assert elapsed < 0.1  # Should complete in under 100ms
            assert "Found 50 relevant URLs" in result

    def test_search_with_large_result_performance(self, patch_config_loader: Any) -> None:
        """Test performance with large result string."""
        long_description = "A" * 5000
        mock_url = MagicMock()
        mock_url.title = "Test"
        mock_url.url = "https://youtube.com/watch?v=test"
        mock_url.content_type = "youtube"
        mock_url.keywords = None
        mock_url.description = long_description

        with patch("youtube_product_crew.tools.url_tool.db_manager") as mock_db:
            mock_db.get_relevant_urls_for_product.return_value = [mock_url]
            start_time = time.time()
            result = url_tool.url_search_tool("Product")
            elapsed = time.time() - start_time
            assert elapsed < 0.1  # Should complete in under 100ms
            assert len(result) > 5000  # Result should include all content

