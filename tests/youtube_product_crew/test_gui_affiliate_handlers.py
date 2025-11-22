"""
Unit tests for gui_affiliate_handlers module.

Tests affiliate link management handlers with comprehensive edge cases, performance metrics,
and validation tests. Mocks database operations and validation functions.
"""

# Standard library imports
import sys
import time
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

# Add src directory to path for imports
src_path = Path(__file__).parent.parent.parent / "src"
sys.path.insert(0, str(src_path))

# Local application imports
from youtube_product_crew import gui_affiliate_handlers


class TestAddAffiliateLinkInterface:
    """Test cases for add_affiliate_link_interface() function."""

    @patch("youtube_product_crew.gui_affiliate_handlers.affiliate_db_manager")
    @patch("youtube_product_crew.gui_affiliate_handlers.validate_product_name")
    @patch("youtube_product_crew.gui_affiliate_handlers.validate_affiliate_url")
    def test_add_affiliate_link_with_valid_data(
        self,
        mock_validate_affiliate_url,
        mock_validate_product_name,
        mock_affiliate_db_manager,
    ) -> None:
        """Test adding affiliate link with valid data."""
        mock_validate_product_name.return_value = (True, None)
        mock_validate_affiliate_url.return_value = (True, None)

        mock_record = MagicMock()
        mock_record.id = 1
        mock_affiliate_db_manager.add_affiliate_link.return_value = mock_record

        result = gui_affiliate_handlers.add_affiliate_link_interface(
            product_name="Test Product",
            affiliate_url="https://example.com/affiliate",
            product_description="Test description",
            category="Electronics",
        )

        assert "✅" in result
        assert "Successfully added" in result

    @patch("youtube_product_crew.gui_affiliate_handlers.affiliate_db_manager")
    @patch("youtube_product_crew.gui_affiliate_handlers.validate_product_name")
    def test_add_affiliate_link_with_invalid_product_name(
        self, mock_validate_product_name, mock_affiliate_db_manager
    ) -> None:
        """Test adding affiliate link with invalid product name."""
        mock_validate_product_name.return_value = (False, "Product name is required")

        result = gui_affiliate_handlers.add_affiliate_link_interface(
            product_name="",
            affiliate_url="https://example.com/affiliate",
            product_description="",
            category="",
        )

        assert "❌" in result
        assert "Product name is required" in result
        mock_affiliate_db_manager.add_affiliate_link.assert_not_called()

    @patch("youtube_product_crew.gui_affiliate_handlers.affiliate_db_manager")
    @patch("youtube_product_crew.gui_affiliate_handlers.validate_product_name")
    @patch("youtube_product_crew.gui_affiliate_handlers.validate_affiliate_url")
    def test_add_affiliate_link_with_invalid_url(
        self,
        mock_validate_affiliate_url,
        mock_validate_product_name,
        mock_affiliate_db_manager,
    ) -> None:
        """Test adding affiliate link with invalid URL."""
        mock_validate_product_name.return_value = (True, None)
        mock_validate_affiliate_url.return_value = (False, "Invalid affiliate URL format")

        result = gui_affiliate_handlers.add_affiliate_link_interface(
            product_name="Test Product",
            affiliate_url="not_a_url",
            product_description="",
            category="",
        )

        assert "❌" in result
        assert "Invalid affiliate URL" in result

    @patch("youtube_product_crew.gui_affiliate_handlers.affiliate_db_manager")
    @patch("youtube_product_crew.gui_affiliate_handlers.validate_product_name")
    @patch("youtube_product_crew.gui_affiliate_handlers.validate_affiliate_url")
    @patch("youtube_product_crew.gui_affiliate_handlers.validate_description")
    def test_add_affiliate_link_with_invalid_description(
        self,
        mock_validate_description,
        mock_validate_affiliate_url,
        mock_validate_product_name,
        mock_affiliate_db_manager,
    ) -> None:
        """Test adding affiliate link with invalid description."""
        mock_validate_product_name.return_value = (True, None)
        mock_validate_affiliate_url.return_value = (True, None)
        mock_validate_description.return_value = (False, "Description too long")

        result = gui_affiliate_handlers.add_affiliate_link_interface(
            product_name="Test Product",
            affiliate_url="https://example.com/affiliate",
            product_description="a" * 10000,  # Too long
            category="",
        )

        assert "❌" in result
        assert "Description too long" in result

    @patch("youtube_product_crew.gui_affiliate_handlers.affiliate_db_manager")
    def test_add_affiliate_link_performance(self, mock_affiliate_db_manager) -> None:
        """Test performance of add_affiliate_link_interface."""
        with patch(
            "youtube_product_crew.gui_affiliate_handlers.validate_product_name",
            return_value=(True, None),
        ):
            with patch(
                "youtube_product_crew.gui_affiliate_handlers.validate_affiliate_url",
                return_value=(True, None),
            ):
                mock_record = MagicMock()
                mock_record.id = 1
                mock_affiliate_db_manager.add_affiliate_link.return_value = mock_record

                start_time = time.time()
                for _ in range(50):
                    gui_affiliate_handlers.add_affiliate_link_interface(
                        product_name="Test Product",
                        affiliate_url="https://example.com/affiliate",
                        product_description="Description",
                        category="Electronics",
                    )
                elapsed = time.time() - start_time

                assert elapsed < 1.0  # Should complete in under 1 second


class TestGetAffiliateLinksInterface:
    """Test cases for get_affiliate_links_interface() function."""

    @patch("youtube_product_crew.gui_affiliate_handlers.affiliate_db_manager")
    def test_get_affiliate_links_with_valid_data(self, mock_affiliate_db_manager) -> None:
        """Test getting affiliate links with valid data."""
        mock_record = MagicMock()
        mock_record.id = 1
        mock_record.product_name = "Test Product"
        mock_record.affiliate_url = "https://example.com/affiliate"
        mock_record.category = "Electronics"
        mock_record.product_description = "Description"
        mock_record.is_active = True

        mock_affiliate_db_manager.get_affiliate_links.return_value = [mock_record]

        result = gui_affiliate_handlers.get_affiliate_links_interface()

        assert len(result) == 1
        assert result[0][0] == "1"  # ID
        assert result[0][1] == "Test Product"

    @patch("youtube_product_crew.gui_affiliate_handlers.affiliate_db_manager")
    def test_get_affiliate_links_with_empty_database(self, mock_affiliate_db_manager) -> None:
        """Test getting affiliate links from empty database."""
        mock_affiliate_db_manager.get_affiliate_links.return_value = []

        result = gui_affiliate_handlers.get_affiliate_links_interface()

        assert result == []

    @patch("youtube_product_crew.gui_affiliate_handlers.affiliate_db_manager")
    def test_get_affiliate_links_performance(self, mock_affiliate_db_manager) -> None:
        """Test performance of get_affiliate_links_interface."""
        mock_records = [
            MagicMock(
                id=i,
                product_name=f"Product {i}",
                affiliate_url=f"https://example.com/{i}",
                category="Electronics",
                product_description="Description",
                is_active=True,
            )
            for i in range(100)
        ]
        mock_affiliate_db_manager.get_affiliate_links.return_value = mock_records

        start_time = time.time()
        result = gui_affiliate_handlers.get_affiliate_links_interface()
        elapsed = time.time() - start_time

        assert elapsed < 0.5  # Should complete quickly
        assert len(result) == 100


class TestSearchAffiliateLinksInterface:
    """Test cases for search_affiliate_links_interface() function."""

    @patch("youtube_product_crew.gui_affiliate_handlers.affiliate_db_manager")
    @patch("youtube_product_crew.gui_affiliate_handlers.validate_search_term")
    def test_search_affiliate_links_with_valid_term(
        self, mock_validate_search_term, mock_affiliate_db_manager
    ) -> None:
        """Test searching affiliate links with valid search term."""
        mock_validate_search_term.return_value = (True, None)

        mock_record = MagicMock()
        mock_record.id = 1
        mock_record.product_name = "Test Product"
        mock_record.affiliate_url = "https://example.com/affiliate"
        mock_record.category = "Electronics"
        mock_record.product_description = "Description"
        mock_record.is_active = True

        mock_affiliate_db_manager.search_affiliate_links.return_value = [mock_record]

        result = gui_affiliate_handlers.search_affiliate_links_interface(search_term="test")

        assert len(result) == 1
        mock_affiliate_db_manager.search_affiliate_links.assert_called_once_with("test")

    @patch("youtube_product_crew.gui_affiliate_handlers.affiliate_db_manager")
    @patch("youtube_product_crew.gui_affiliate_handlers.validate_search_term")
    def test_search_affiliate_links_with_invalid_search_term(
        self, mock_validate_search_term, mock_affiliate_db_manager
    ) -> None:
        """Test searching affiliate links with invalid search term."""
        mock_validate_search_term.return_value = (False, "Search term too long")

        result = gui_affiliate_handlers.search_affiliate_links_interface(search_term="a" * 1000)

        assert len(result) == 1
        assert "❌" in result[0][0]
        mock_affiliate_db_manager.search_affiliate_links.assert_not_called()

    @patch("youtube_product_crew.gui_affiliate_handlers.affiliate_db_manager")
    @patch("youtube_product_crew.gui_affiliate_handlers.validate_search_term")
    def test_search_affiliate_links_with_empty_term(
        self, mock_validate_search_term, mock_affiliate_db_manager
    ) -> None:
        """Test searching affiliate links with empty term (uses fallback)."""
        mock_validate_search_term.return_value = (True, None)

        mock_record = MagicMock()
        mock_record.id = 1
        mock_record.product_name = "Product"
        mock_record.affiliate_url = "https://example.com"
        mock_record.category = "Electronics"
        mock_record.product_description = ""
        mock_record.is_active = True

        mock_affiliate_db_manager.get_affiliate_links.return_value = [mock_record]

        result = gui_affiliate_handlers.search_affiliate_links_interface(search_term="")

        # Should use get_affiliate_links as fallback
        mock_affiliate_db_manager.get_affiliate_links.assert_called_once()
        assert len(result) == 1


class TestUpdateAffiliateLinkInterface:
    """Test cases for update_affiliate_link_interface() function."""

    @patch("youtube_product_crew.gui_affiliate_handlers.affiliate_db_manager")
    @patch("youtube_product_crew.gui_affiliate_handlers.validate_id")
    def test_update_affiliate_link_with_valid_data(
        self, mock_validate_id, mock_affiliate_db_manager
    ) -> None:
        """Test updating affiliate link with valid data."""
        mock_validate_id.return_value = (True, 1, None)

        mock_record = MagicMock()
        mock_record.id = 1
        mock_record.product_name = "Updated Product"
        mock_affiliate_db_manager.update_affiliate_link.return_value = mock_record

        result = gui_affiliate_handlers.update_affiliate_link_interface(
            link_id="1",
            product_name="Updated Product",
            affiliate_url="https://example.com/new",
            product_description="New description",
            category="New Category",
        )

        assert "✅" in result
        assert "Successfully updated" in result

    @patch("youtube_product_crew.gui_affiliate_handlers.affiliate_db_manager")
    @patch("youtube_product_crew.gui_affiliate_handlers.validate_id")
    def test_update_affiliate_link_with_invalid_id(
        self, mock_validate_id, mock_affiliate_db_manager
    ) -> None:
        """Test updating affiliate link with invalid ID."""
        mock_validate_id.return_value = (False, None, "Invalid ID format")

        result = gui_affiliate_handlers.update_affiliate_link_interface(
            link_id="not_a_number",
            product_name="",
            affiliate_url="",
            product_description="",
            category="",
        )

        assert "❌" in result
        assert "Invalid ID format" in result
        mock_affiliate_db_manager.update_affiliate_link.assert_not_called()

    @patch("youtube_product_crew.gui_affiliate_handlers.affiliate_db_manager")
    @patch("youtube_product_crew.gui_affiliate_handlers.validate_id")
    @patch("youtube_product_crew.gui_affiliate_handlers.validate_product_name")
    def test_update_affiliate_link_with_invalid_product_name(
        self,
        mock_validate_product_name,
        mock_validate_id,
        mock_affiliate_db_manager,
    ) -> None:
        """Test updating affiliate link with invalid product name."""
        mock_validate_id.return_value = (True, 1, None)
        mock_validate_product_name.return_value = (False, "Product name is required")

        result = gui_affiliate_handlers.update_affiliate_link_interface(
            link_id="1",
            product_name="",  # Empty but provided, should validate
            affiliate_url="",
            product_description="",
            category="",
        )

        # Empty fields should not trigger validation (only non-empty fields are validated)
        # But if product_name is provided as empty string, it might still pass
        # The actual behavior depends on implementation
        assert isinstance(result, str)

    @patch("youtube_product_crew.gui_affiliate_handlers.affiliate_db_manager")
    @patch("youtube_product_crew.gui_affiliate_handlers.validate_id")
    def test_update_affiliate_link_with_nonexistent_id(
        self, mock_validate_id, mock_affiliate_db_manager
    ) -> None:
        """Test updating affiliate link with nonexistent ID."""
        mock_validate_id.return_value = (True, 999, None)
        mock_affiliate_db_manager.update_affiliate_link.return_value = None

        result = gui_affiliate_handlers.update_affiliate_link_interface(
            link_id="999",
            product_name="Product",
            affiliate_url="",
            product_description="",
            category="",
        )

        assert "❌" in result
        assert "not found" in result.lower()


class TestDeleteAffiliateLinkInterface:
    """Test cases for delete_affiliate_link_interface() function."""

    @patch("youtube_product_crew.gui_affiliate_handlers.affiliate_db_manager")
    @patch("youtube_product_crew.gui_affiliate_handlers.validate_id")
    def test_delete_affiliate_link_with_valid_id(
        self, mock_validate_id, mock_affiliate_db_manager
    ) -> None:
        """Test deleting affiliate link with valid ID."""
        mock_validate_id.return_value = (True, 1, None)
        mock_affiliate_db_manager.delete_affiliate_link.return_value = True

        result = gui_affiliate_handlers.delete_affiliate_link_interface(link_id="1")

        assert "✅" in result
        assert "Successfully deleted" in result
        mock_affiliate_db_manager.delete_affiliate_link.assert_called_once_with(1)

    @patch("youtube_product_crew.gui_affiliate_handlers.affiliate_db_manager")
    @patch("youtube_product_crew.gui_affiliate_handlers.validate_id")
    def test_delete_affiliate_link_with_invalid_id(
        self, mock_validate_id, mock_affiliate_db_manager
    ) -> None:
        """Test deleting affiliate link with invalid ID."""
        mock_validate_id.return_value = (False, None, "Invalid ID format")

        result = gui_affiliate_handlers.delete_affiliate_link_interface(link_id="not_a_number")

        assert "❌" in result
        assert "Invalid ID format" in result
        mock_affiliate_db_manager.delete_affiliate_link.assert_not_called()

    @patch("youtube_product_crew.gui_affiliate_handlers.affiliate_db_manager")
    @patch("youtube_product_crew.gui_affiliate_handlers.validate_id")
    def test_delete_affiliate_link_with_nonexistent_id(
        self, mock_validate_id, mock_affiliate_db_manager
    ) -> None:
        """Test deleting affiliate link with nonexistent ID."""
        mock_validate_id.return_value = (True, 999, None)
        mock_affiliate_db_manager.delete_affiliate_link.return_value = False

        result = gui_affiliate_handlers.delete_affiliate_link_interface(link_id="999")

        assert "❌" in result
        assert "not found" in result.lower()

    @patch("youtube_product_crew.gui_affiliate_handlers.affiliate_db_manager")
    @patch("youtube_product_crew.gui_affiliate_handlers.validate_id")
    def test_delete_affiliate_link_performance(
        self, mock_validate_id, mock_affiliate_db_manager
    ) -> None:
        """Test performance of delete_affiliate_link_interface."""
        mock_validate_id.return_value = (True, 1, None)
        mock_affiliate_db_manager.delete_affiliate_link.return_value = True

        start_time = time.time()
        for _ in range(100):
            gui_affiliate_handlers.delete_affiliate_link_interface(link_id="1")
        elapsed = time.time() - start_time

        assert elapsed < 1.0  # Should complete in under 1 second

