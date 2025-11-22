"""
Unit tests for affiliate_link_tool module.

Tests affiliate link search tool with comprehensive edge cases, performance metrics,
and validation tests. Mocks database and validation dependencies.
"""

# Standard library imports
import sys
import time
from pathlib import Path
from typing import Any
from unittest.mock import MagicMock, patch

import pytest

# Add src directory to path for imports
src_path = Path(__file__).parent.parent.parent.parent / "src"
sys.path.insert(0, str(src_path))

# Local application imports
from youtube_product_crew.tools import affiliate_link_tool


class TestAffiliateLinkSearchToolValidation:
    """Test cases for input validation in affiliate_link_search_tool."""

    def test_valid_product_name(self, patch_config_loader: Any) -> None:
        """Test with valid product name."""
        mock_affiliate_link = MagicMock()
        mock_affiliate_link.product_name = "Amazon Fire TV"
        mock_affiliate_link.affiliate_url = "https://amzn.to/abc123"
        mock_affiliate_link.product_description = "Great TV"
        mock_affiliate_link.category = "Electronics"

        with patch("youtube_product_crew.tools.affiliate_link_tool.affiliate_db_manager") as mock_db:
            mock_db.get_affiliate_link_by_product.return_value = mock_affiliate_link
            result = affiliate_link_tool.affiliate_link_search_tool("Amazon Fire TV")
            assert "Found affiliate link" in result
            assert "Amazon Fire TV" in result
            assert "https://amzn.to/abc123" in result

    def test_invalid_product_name_none(self, patch_config_loader: Any) -> None:
        """Test with None product name."""
        result = affiliate_link_tool.affiliate_link_search_tool(None)
        assert "Error" in result
        assert "Invalid product name" in result or "required" in result

    def test_invalid_product_name_empty(self, patch_config_loader: Any) -> None:
        """Test with empty product name."""
        result = affiliate_link_tool.affiliate_link_search_tool("")
        assert "Error" in result
        assert "Invalid product name" in result or "cannot be empty" in result

    def test_invalid_product_name_whitespace(self, patch_config_loader: Any) -> None:
        """Test with whitespace-only product name."""
        result = affiliate_link_tool.affiliate_link_search_tool("   ")
        assert "Error" in result
        assert "Invalid product name" in result or "cannot be empty" in result

    def test_invalid_product_name_too_short(self, patch_config_loader: Any) -> None:
        """Test with product name too short."""
        result = affiliate_link_tool.affiliate_link_search_tool("A")
        assert "Error" in result
        assert "Invalid product name" in result or "at least" in result

    def test_invalid_product_name_too_long(self, patch_config_loader: Any) -> None:
        """Test with product name too long."""
        long_name = "A" * 201
        result = affiliate_link_tool.affiliate_link_search_tool(long_name)
        assert "Error" in result
        assert "Invalid product name" in result or "exceeds" in result

    def test_product_name_with_whitespace_trimmed(self, patch_config_loader: Any) -> None:
        """Test that product name whitespace is trimmed."""
        mock_affiliate_link = MagicMock()
        mock_affiliate_link.product_name = "Amazon Fire TV"
        mock_affiliate_link.affiliate_url = "https://amzn.to/abc123"
        mock_affiliate_link.product_description = None
        mock_affiliate_link.category = None

        with patch("youtube_product_crew.tools.affiliate_link_tool.affiliate_db_manager") as mock_db:
            mock_db.get_affiliate_link_by_product.return_value = mock_affiliate_link
            result = affiliate_link_tool.affiliate_link_search_tool("  Amazon Fire TV  ")
            mock_db.get_affiliate_link_by_product.assert_called_once_with("Amazon Fire TV")
            assert "Found affiliate link" in result


class TestAffiliateLinkSearchToolSuccess:
    """Test cases for successful affiliate link retrieval."""

    def test_successful_search_with_all_fields(self, patch_config_loader: Any) -> None:
        """Test successful search with all optional fields."""
        mock_affiliate_link = MagicMock()
        mock_affiliate_link.product_name = "Amazon Fire TV 65\""
        mock_affiliate_link.affiliate_url = "https://amzn.to/abc123"
        mock_affiliate_link.product_description = "4K Smart TV with Alexa"
        mock_affiliate_link.category = "Electronics"

        with patch("youtube_product_crew.tools.affiliate_link_tool.affiliate_db_manager") as mock_db:
            mock_db.get_affiliate_link_by_product.return_value = mock_affiliate_link
            result = affiliate_link_tool.affiliate_link_search_tool("Amazon Fire TV")
            assert "Found affiliate link" in result
            assert "Amazon Fire TV 65\"" in result
            assert "https://amzn.to/abc123" in result
            assert "4K Smart TV with Alexa" in result
            assert "Electronics" in result
            assert "Instructions for YouTube Description" in result
            assert "MUST use this exact affiliate link URL" in result

    def test_successful_search_without_optional_fields(self, patch_config_loader: Any) -> None:
        """Test successful search without optional fields."""
        mock_affiliate_link = MagicMock()
        mock_affiliate_link.product_name = "Product Name"
        mock_affiliate_link.affiliate_url = "https://amzn.to/xyz789"
        mock_affiliate_link.product_description = None
        mock_affiliate_link.category = None

        with patch("youtube_product_crew.tools.affiliate_link_tool.affiliate_db_manager") as mock_db:
            mock_db.get_affiliate_link_by_product.return_value = mock_affiliate_link
            result = affiliate_link_tool.affiliate_link_search_tool("Product Name")
            assert "Found affiliate link" in result
            assert "Product Name" in result
            assert "https://amzn.to/xyz789" in result
            assert "Product Description:" not in result
            assert "Category:" not in result

    def test_successful_search_with_description_only(self, patch_config_loader: Any) -> None:
        """Test successful search with description but no category."""
        mock_affiliate_link = MagicMock()
        mock_affiliate_link.product_name = "Product"
        mock_affiliate_link.affiliate_url = "https://amzn.to/test"
        mock_affiliate_link.product_description = "Test description"
        mock_affiliate_link.category = None

        with patch("youtube_product_crew.tools.affiliate_link_tool.affiliate_db_manager") as mock_db:
            mock_db.get_affiliate_link_by_product.return_value = mock_affiliate_link
            result = affiliate_link_tool.affiliate_link_search_tool("Product")
            assert "Product Description:" in result
            assert "Category:" not in result

    def test_successful_search_with_category_only(self, patch_config_loader: Any) -> None:
        """Test successful search with category but no description."""
        mock_affiliate_link = MagicMock()
        mock_affiliate_link.product_name = "Product"
        mock_affiliate_link.affiliate_url = "https://amzn.to/test"
        mock_affiliate_link.product_description = None
        mock_affiliate_link.category = "Home & Garden"

        with patch("youtube_product_crew.tools.affiliate_link_tool.affiliate_db_manager") as mock_db:
            mock_db.get_affiliate_link_by_product.return_value = mock_affiliate_link
            result = affiliate_link_tool.affiliate_link_search_tool("Product")
            assert "Category:" in result
            assert "Product Description:" not in result


class TestAffiliateLinkSearchToolNotFound:
    """Test cases for when affiliate link is not found."""

    def test_no_affiliate_link_found(self, patch_config_loader: Any) -> None:
        """Test when no affiliate link is found in database."""
        with patch("youtube_product_crew.tools.affiliate_link_tool.affiliate_db_manager") as mock_db:
            mock_db.get_affiliate_link_by_product.return_value = None
            result = affiliate_link_tool.affiliate_link_search_tool("Non-existent Product")
            assert "No affiliate link found" in result
            assert "Non-existent Product" in result

    def test_empty_string_product_name_not_found(self, patch_config_loader: Any) -> None:
        """Test with empty string product name (should fail validation first)."""
        result = affiliate_link_tool.affiliate_link_search_tool("")
        assert "Error" in result


class TestAffiliateLinkSearchToolErrorHandling:
    """Test cases for error handling."""

    def test_value_error_handling(self, patch_config_loader: Any) -> None:
        """Test handling of ValueError from validation."""
        with patch("youtube_product_crew.tools.affiliate_link_tool.validate_product_name") as mock_validate:
            mock_validate.side_effect = ValueError("Invalid input")
            result = affiliate_link_tool.affiliate_link_search_tool("Product")
            assert "Error" in result
            assert "Invalid input" in result

    def test_attribute_error_handling(self, patch_config_loader: Any) -> None:
        """Test handling of AttributeError from database manager."""
        with patch("youtube_product_crew.tools.affiliate_link_tool.affiliate_db_manager") as mock_db:
            mock_db.get_affiliate_link_by_product.side_effect = AttributeError("Database error")
            result = affiliate_link_tool.affiliate_link_search_tool("Product")
            assert "Error" in result
            assert "Database error" in result

    def test_generic_exception_handling(self, patch_config_loader: Any) -> None:
        """Test handling of generic exceptions."""
        with patch("youtube_product_crew.tools.affiliate_link_tool.affiliate_db_manager") as mock_db:
            mock_db.get_affiliate_link_by_product.side_effect = Exception("Unexpected error")
            result = affiliate_link_tool.affiliate_link_search_tool("Product")
            assert "Error" in result
            assert "Unexpected error" in result


class TestAffiliateLinkSearchToolEdgeCases:
    """Test cases for edge cases and boundary conditions."""

    def test_product_name_with_special_characters(self, patch_config_loader: Any) -> None:
        """Test product name with special characters."""
        mock_affiliate_link = MagicMock()
        mock_affiliate_link.product_name = "Product (2024) - Special Edition!"
        mock_affiliate_link.affiliate_url = "https://amzn.to/test"
        mock_affiliate_link.product_description = None
        mock_affiliate_link.category = None

        with patch("youtube_product_crew.tools.affiliate_link_tool.affiliate_db_manager") as mock_db:
            mock_db.get_affiliate_link_by_product.return_value = mock_affiliate_link
            result = affiliate_link_tool.affiliate_link_search_tool("Product (2024) - Special Edition!")
            assert "Found affiliate link" in result

    def test_product_name_at_min_length(self, patch_config_loader: Any) -> None:
        """Test product name at minimum valid length."""
        mock_affiliate_link = MagicMock()
        mock_affiliate_link.product_name = "AB"
        mock_affiliate_link.affiliate_url = "https://amzn.to/test"
        mock_affiliate_link.product_description = None
        mock_affiliate_link.category = None

        with patch("youtube_product_crew.tools.affiliate_link_tool.affiliate_db_manager") as mock_db:
            mock_db.get_affiliate_link_by_product.return_value = mock_affiliate_link
            result = affiliate_link_tool.affiliate_link_search_tool("AB")
            assert "Found affiliate link" in result

    def test_product_name_at_max_length(self, patch_config_loader: Any) -> None:
        """Test product name at maximum valid length."""
        long_name = "A" * 200
        mock_affiliate_link = MagicMock()
        mock_affiliate_link.product_name = long_name
        mock_affiliate_link.affiliate_url = "https://amzn.to/test"
        mock_affiliate_link.product_description = None
        mock_affiliate_link.category = None

        with patch("youtube_product_crew.tools.affiliate_link_tool.affiliate_db_manager") as mock_db:
            mock_db.get_affiliate_link_by_product.return_value = mock_affiliate_link
            result = affiliate_link_tool.affiliate_link_search_tool(long_name)
            assert "Found affiliate link" in result

    def test_very_long_affiliate_url(self, patch_config_loader: Any) -> None:
        """Test with very long affiliate URL."""
        long_url = "https://amzn.to/" + "a" * 450
        mock_affiliate_link = MagicMock()
        mock_affiliate_link.product_name = "Product"
        mock_affiliate_link.affiliate_url = long_url
        mock_affiliate_link.product_description = None
        mock_affiliate_link.category = None

        with patch("youtube_product_crew.tools.affiliate_link_tool.affiliate_db_manager") as mock_db:
            mock_db.get_affiliate_link_by_product.return_value = mock_affiliate_link
            result = affiliate_link_tool.affiliate_link_search_tool("Product")
            assert long_url in result

    def test_very_long_description(self, patch_config_loader: Any) -> None:
        """Test with very long product description."""
        long_description = "A" * 1000
        mock_affiliate_link = MagicMock()
        mock_affiliate_link.product_name = "Product"
        mock_affiliate_link.affiliate_url = "https://amzn.to/test"
        mock_affiliate_link.product_description = long_description
        mock_affiliate_link.category = None

        with patch("youtube_product_crew.tools.affiliate_link_tool.affiliate_db_manager") as mock_db:
            mock_db.get_affiliate_link_by_product.return_value = mock_affiliate_link
            result = affiliate_link_tool.affiliate_link_search_tool("Product")
            assert long_description in result


class TestAffiliateLinkSearchToolPerformance:
    """Test cases for performance metrics."""

    def test_search_performance(self, patch_config_loader: Any) -> None:
        """Test performance of affiliate link search."""
        mock_affiliate_link = MagicMock()
        mock_affiliate_link.product_name = "Product"
        mock_affiliate_link.affiliate_url = "https://amzn.to/test"
        mock_affiliate_link.product_description = None
        mock_affiliate_link.category = None

        with patch("youtube_product_crew.tools.affiliate_link_tool.affiliate_db_manager") as mock_db:
            mock_db.get_affiliate_link_by_product.return_value = mock_affiliate_link
            start_time = time.time()
            for _ in range(100):
                affiliate_link_tool.affiliate_link_search_tool("Product")
            elapsed = time.time() - start_time
            assert elapsed < 1.0  # Should complete 100 searches in under 1 second

    def test_search_with_large_result_performance(self, patch_config_loader: Any) -> None:
        """Test performance with large result string."""
        long_description = "A" * 5000
        mock_affiliate_link = MagicMock()
        mock_affiliate_link.product_name = "Product"
        mock_affiliate_link.affiliate_url = "https://amzn.to/test"
        mock_affiliate_link.product_description = long_description
        mock_affiliate_link.category = "Category" * 10

        with patch("youtube_product_crew.tools.affiliate_link_tool.affiliate_db_manager") as mock_db:
            mock_db.get_affiliate_link_by_product.return_value = mock_affiliate_link
            start_time = time.time()
            result = affiliate_link_tool.affiliate_link_search_tool("Product")
            elapsed = time.time() - start_time
            assert elapsed < 0.1  # Should complete in under 100ms
            assert len(result) > 5000  # Result should include all content

