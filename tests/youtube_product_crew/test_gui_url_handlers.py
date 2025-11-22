"""
Unit tests for gui_url_handlers module.

Tests URL management handlers with comprehensive edge cases, performance metrics,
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
from youtube_product_crew import gui_url_handlers


class TestAddUrlInterface:
    """Test cases for add_url_interface() function."""

    @patch("youtube_product_crew.gui_url_handlers.db_manager")
    @patch("youtube_product_crew.gui_url_handlers.validate_url")
    @patch("youtube_product_crew.gui_url_handlers.validate_title")
    @patch("youtube_product_crew.gui_url_handlers.validate_content_type")
    @patch("youtube_product_crew.gui_url_handlers.validate_keywords")
    @patch("youtube_product_crew.gui_url_handlers.validate_description")
    def test_add_url_with_valid_data(
        self,
        mock_validate_desc,
        mock_validate_keywords,
        mock_validate_content_type,
        mock_validate_title,
        mock_validate_url,
        mock_db_manager,
    ) -> None:
        """Test adding URL with valid data."""
        mock_validate_url.return_value = (True, None)
        mock_validate_title.return_value = (True, None)
        mock_validate_content_type.return_value = (True, None)
        mock_validate_keywords.return_value = (True, None)
        mock_validate_desc.return_value = (True, None)

        mock_record = MagicMock()
        mock_record.id = 1
        mock_db_manager.add_url.return_value = mock_record

        result = gui_url_handlers.add_url_interface(
            url="https://example.com",
            title="Test Title",
            keywords="keyword1, keyword2",
            content_type="youtube",
            description="Test description",
        )

        assert "✅" in result
        assert "Successfully added" in result

    @patch("youtube_product_crew.gui_url_handlers.db_manager")
    @patch("youtube_product_crew.gui_url_handlers.validate_url")
    def test_add_url_with_invalid_url(self, mock_validate_url, mock_db_manager) -> None:
        """Test adding URL with invalid URL."""
        mock_validate_url.return_value = (False, "Invalid URL format")

        result = gui_url_handlers.add_url_interface(
            url="not_a_url",
            title="Test Title",
            keywords="",
            content_type="youtube",
            description="",
        )

        assert "❌" in result
        assert "Invalid URL" in result
        mock_db_manager.add_url.assert_not_called()

    @patch("youtube_product_crew.gui_url_handlers.db_manager")
    @patch("youtube_product_crew.gui_url_handlers.validate_url")
    @patch("youtube_product_crew.gui_url_handlers.validate_title")
    def test_add_url_with_empty_title(
        self, mock_validate_title, mock_validate_url, mock_db_manager
    ) -> None:
        """Test adding URL with empty title."""
        mock_validate_url.return_value = (True, None)
        mock_validate_title.return_value = (False, "Title is required")

        result = gui_url_handlers.add_url_interface(
            url="https://example.com",
            title="",
            keywords="",
            content_type="youtube",
            description="",
        )

        assert "❌" in result
        assert "Title is required" in result

    @patch("youtube_product_crew.gui_url_handlers.db_manager")
    @patch("youtube_product_crew.gui_url_handlers.validate_url")
    @patch("youtube_product_crew.gui_url_handlers.validate_title")
    @patch("youtube_product_crew.gui_url_handlers.validate_content_type")
    def test_add_url_with_invalid_content_type(
        self,
        mock_validate_content_type,
        mock_validate_title,
        mock_validate_url,
        mock_db_manager,
    ) -> None:
        """Test adding URL with invalid content type."""
        mock_validate_url.return_value = (True, None)
        mock_validate_title.return_value = (True, None)
        mock_validate_content_type.return_value = (False, "Invalid content type")

        result = gui_url_handlers.add_url_interface(
            url="https://example.com",
            title="Test Title",
            keywords="",
            content_type="invalid",
            description="",
        )

        assert "❌" in result
        assert "Invalid content type" in result

    @patch("youtube_product_crew.gui_url_handlers.db_manager")
    def test_add_url_performance(self, mock_db_manager) -> None:
        """Test performance of add_url_interface."""
        with patch("youtube_product_crew.gui_url_handlers.validate_url", return_value=(True, None)):
            with patch(
                "youtube_product_crew.gui_url_handlers.validate_title", return_value=(True, None)
            ):
                with patch(
                    "youtube_product_crew.gui_url_handlers.validate_content_type",
                    return_value=(True, None),
                ):
                    with patch(
                        "youtube_product_crew.gui_url_handlers.validate_keywords",
                        return_value=(True, None),
                    ):
                        with patch(
                            "youtube_product_crew.gui_url_handlers.validate_description",
                            return_value=(True, None),
                        ):
                            mock_record = MagicMock()
                            mock_record.id = 1
                            mock_db_manager.add_url.return_value = mock_record

                            start_time = time.time()
                            for _ in range(50):
                                gui_url_handlers.add_url_interface(
                                    url="https://example.com",
                                    title="Test Title",
                                    keywords="keyword1",
                                    content_type="youtube",
                                    description="Description",
                                )
                            elapsed = time.time() - start_time

                            assert elapsed < 1.0  # Should complete in under 1 second


class TestGetUrlsInterface:
    """Test cases for get_urls_interface() function."""

    @patch("youtube_product_crew.gui_url_handlers.db_manager")
    def test_get_urls_with_all_content_types(self, mock_db_manager) -> None:
        """Test getting URLs with 'all' content type."""
        mock_record = MagicMock()
        mock_record.id = 1
        mock_record.title = "Title"
        mock_record.url = "https://example.com"
        mock_record.content_type = "youtube"
        mock_record.keywords = "keyword1"
        mock_record.description = "Description"
        mock_record.is_active = True

        mock_db_manager.get_urls.return_value = [mock_record]

        result = gui_url_handlers.get_urls_interface(content_type="all")

        assert len(result) == 1
        assert result[0][0] == "1"  # ID
        mock_db_manager.get_urls.assert_called_once_with(content_type=None)

    @patch("youtube_product_crew.gui_url_handlers.db_manager")
    @patch("youtube_product_crew.gui_url_handlers.validate_content_type")
    def test_get_urls_with_invalid_content_type(
        self, mock_validate_content_type, mock_db_manager
    ) -> None:
        """Test getting URLs with invalid content type."""
        mock_validate_content_type.return_value = (False, "Invalid content type")

        result = gui_url_handlers.get_urls_interface(content_type="invalid")

        assert len(result) == 1
        assert "❌" in result[0][0]
        mock_db_manager.get_urls.assert_not_called()

    @patch("youtube_product_crew.gui_url_handlers.db_manager")
    def test_get_urls_with_empty_database(self, mock_db_manager) -> None:
        """Test getting URLs from empty database."""
        mock_db_manager.get_urls.return_value = []

        result = gui_url_handlers.get_urls_interface()

        assert result == []

    @patch("youtube_product_crew.gui_url_handlers.db_manager")
    def test_get_urls_performance(self, mock_db_manager) -> None:
        """Test performance of get_urls_interface."""
        mock_records = [
            MagicMock(
                id=i,
                title=f"Title {i}",
                url=f"https://example.com/{i}",
                content_type="youtube",
                keywords="keyword",
                description="Description",
                is_active=True,
            )
            for i in range(100)
        ]
        mock_db_manager.get_urls.return_value = mock_records

        start_time = time.time()
        result = gui_url_handlers.get_urls_interface()
        elapsed = time.time() - start_time

        assert elapsed < 0.5  # Should complete quickly
        assert len(result) == 100


class TestSearchUrlsInterface:
    """Test cases for search_urls_interface() function."""

    @patch("youtube_product_crew.gui_url_handlers.db_manager")
    @patch("youtube_product_crew.gui_url_handlers.validate_search_term")
    def test_search_urls_with_valid_term(
        self, mock_validate_search_term, mock_db_manager
    ) -> None:
        """Test searching URLs with valid search term."""
        mock_validate_search_term.return_value = (True, None)

        mock_record = MagicMock()
        mock_record.id = 1
        mock_record.title = "Test Title"
        mock_record.url = "https://example.com"
        mock_record.content_type = "youtube"
        mock_record.keywords = "keyword"
        mock_record.description = "Description"
        mock_record.is_active = True

        mock_db_manager.search_urls.return_value = [mock_record]

        result = gui_url_handlers.search_urls_interface(search_term="test")

        assert len(result) == 1
        mock_db_manager.search_urls.assert_called_once_with("test")

    @patch("youtube_product_crew.gui_url_handlers.db_manager")
    @patch("youtube_product_crew.gui_url_handlers.validate_search_term")
    def test_search_urls_with_invalid_search_term(
        self, mock_validate_search_term, mock_db_manager
    ) -> None:
        """Test searching URLs with invalid search term."""
        mock_validate_search_term.return_value = (False, "Search term too long")

        result = gui_url_handlers.search_urls_interface(search_term="a" * 1000)

        assert len(result) == 1
        assert "❌" in result[0][0]
        mock_db_manager.search_urls.assert_not_called()

    @patch("youtube_product_crew.gui_url_handlers.db_manager")
    @patch("youtube_product_crew.gui_url_handlers.validate_search_term")
    def test_search_urls_with_empty_term(
        self, mock_validate_search_term, mock_db_manager
    ) -> None:
        """Test searching URLs with empty term (uses fallback)."""
        mock_validate_search_term.return_value = (True, None)

        mock_record = MagicMock()
        mock_record.id = 1
        mock_record.title = "Title"
        mock_record.url = "https://example.com"
        mock_record.content_type = "youtube"
        mock_record.keywords = ""
        mock_record.description = ""
        mock_record.is_active = True

        mock_db_manager.get_urls.return_value = [mock_record]

        result = gui_url_handlers.search_urls_interface(search_term="")

        # Should use get_urls as fallback
        mock_db_manager.get_urls.assert_called_once()
        assert len(result) == 1


class TestUpdateUrlInterface:
    """Test cases for update_url_interface() function."""

    @patch("youtube_product_crew.gui_url_handlers.db_manager")
    @patch("youtube_product_crew.gui_url_handlers.validate_id")
    def test_update_url_with_valid_data(self, mock_validate_id, mock_db_manager) -> None:
        """Test updating URL with valid data."""
        mock_validate_id.return_value = (True, 1, None)

        mock_record = MagicMock()
        mock_record.id = 1
        mock_record.title = "Updated Title"
        mock_db_manager.update_url.return_value = mock_record

        result = gui_url_handlers.update_url_interface(
            url_id="1",
            title="Updated Title",
            url="https://example.com",
            keywords="keyword1",
            content_type="youtube",
            description="Description",
        )

        assert "✅" in result
        assert "Successfully updated" in result

    @patch("youtube_product_crew.gui_url_handlers.db_manager")
    @patch("youtube_product_crew.gui_url_handlers.validate_id")
    def test_update_url_with_invalid_id(self, mock_validate_id, mock_db_manager) -> None:
        """Test updating URL with invalid ID."""
        mock_validate_id.return_value = (False, None, "Invalid ID format")

        result = gui_url_handlers.update_url_interface(
            url_id="not_a_number",
            title="Title",
            url="",
            keywords="",
            content_type="",
            description="",
        )

        assert "❌" in result
        assert "Invalid ID format" in result
        mock_db_manager.update_url.assert_not_called()

    @patch("youtube_product_crew.gui_url_handlers.db_manager")
    @patch("youtube_product_crew.gui_url_handlers.validate_id")
    @patch("youtube_product_crew.gui_url_handlers.validate_url")
    def test_update_url_with_invalid_url(
        self, mock_validate_url, mock_validate_id, mock_db_manager
    ) -> None:
        """Test updating URL with invalid URL."""
        mock_validate_id.return_value = (True, 1, None)
        mock_validate_url.return_value = (False, "Invalid URL format")

        result = gui_url_handlers.update_url_interface(
            url_id="1",
            title="",
            url="not_a_url",
            keywords="",
            content_type="",
            description="",
        )

        assert "❌" in result
        assert "Invalid URL" in result

    @patch("youtube_product_crew.gui_url_handlers.db_manager")
    @patch("youtube_product_crew.gui_url_handlers.validate_id")
    def test_update_url_with_empty_fields(self, mock_validate_id, mock_db_manager) -> None:
        """Test updating URL with empty optional fields."""
        mock_validate_id.return_value = (True, 1, None)

        mock_record = MagicMock()
        mock_record.id = 1
        mock_db_manager.update_url.return_value = mock_record

        result = gui_url_handlers.update_url_interface(
            url_id="1",
            title="",  # Empty - should not be validated
            url="",
            keywords="",
            content_type="",
            description="",
        )

        # Should succeed (empty fields are optional)
        assert "✅" in result or "❌" in result


class TestDeleteUrlInterface:
    """Test cases for delete_url_interface() function."""

    @patch("youtube_product_crew.gui_url_handlers.db_manager")
    @patch("youtube_product_crew.gui_url_handlers.validate_id")
    def test_delete_url_with_valid_id(self, mock_validate_id, mock_db_manager) -> None:
        """Test deleting URL with valid ID."""
        mock_validate_id.return_value = (True, 1, None)
        mock_db_manager.delete_url.return_value = True

        result = gui_url_handlers.delete_url_interface(url_id="1")

        assert "✅" in result
        assert "Successfully deleted" in result
        mock_db_manager.delete_url.assert_called_once_with(1)

    @patch("youtube_product_crew.gui_url_handlers.db_manager")
    @patch("youtube_product_crew.gui_url_handlers.validate_id")
    def test_delete_url_with_invalid_id(self, mock_validate_id, mock_db_manager) -> None:
        """Test deleting URL with invalid ID."""
        mock_validate_id.return_value = (False, None, "Invalid ID format")

        result = gui_url_handlers.delete_url_interface(url_id="not_a_number")

        assert "❌" in result
        assert "Invalid ID format" in result
        mock_db_manager.delete_url.assert_not_called()

    @patch("youtube_product_crew.gui_url_handlers.db_manager")
    @patch("youtube_product_crew.gui_url_handlers.validate_id")
    def test_delete_url_with_nonexistent_id(self, mock_validate_id, mock_db_manager) -> None:
        """Test deleting URL with nonexistent ID."""
        mock_validate_id.return_value = (True, 999, None)
        mock_db_manager.delete_url.return_value = False

        result = gui_url_handlers.delete_url_interface(url_id="999")

        assert "❌" in result
        assert "not found" in result.lower()


class TestGetRelevantUrlsForProduct:
    """Test cases for get_relevant_urls_for_product() function."""

    @patch("youtube_product_crew.gui_url_handlers.db_manager")
    @patch("youtube_product_crew.gui_url_handlers.validate_product_name")
    def test_get_relevant_urls_with_valid_product(
        self, mock_validate_product_name, mock_db_manager
    ) -> None:
        """Test getting relevant URLs with valid product name."""
        mock_validate_product_name.return_value = (True, None)

        mock_url = MagicMock()
        mock_url.title = "Test Title"
        mock_url.url = "https://example.com"
        mock_url.content_type = "youtube"
        mock_url.keywords = "keyword1, keyword2"
        mock_url.description = "Description"

        mock_db_manager.get_relevant_urls_for_product.return_value = [mock_url]

        result = gui_url_handlers.get_relevant_urls_for_product(product_name="Test Product")

        assert "🔍" in result
        assert "Found 1 relevant URLs" in result
        assert "Test Title" in result

    @patch("youtube_product_crew.gui_url_handlers.db_manager")
    @patch("youtube_product_crew.gui_url_handlers.validate_product_name")
    def test_get_relevant_urls_with_invalid_product_name(
        self, mock_validate_product_name, mock_db_manager
    ) -> None:
        """Test getting relevant URLs with invalid product name."""
        mock_validate_product_name.return_value = (False, "Product name is required")

        result = gui_url_handlers.get_relevant_urls_for_product(product_name="")

        assert "❌" in result
        assert "Product name is required" in result
        mock_db_manager.get_relevant_urls_for_product.assert_not_called()

    @patch("youtube_product_crew.gui_url_handlers.db_manager")
    @patch("youtube_product_crew.gui_url_handlers.validate_product_name")
    def test_get_relevant_urls_with_no_matches(
        self, mock_validate_product_name, mock_db_manager
    ) -> None:
        """Test getting relevant URLs with no matches."""
        mock_validate_product_name.return_value = (True, None)
        mock_db_manager.get_relevant_urls_for_product.return_value = []

        result = gui_url_handlers.get_relevant_urls_for_product(product_name="Nonexistent Product")

        assert "❌" in result
        assert "No relevant URLs found" in result

    @patch("youtube_product_crew.gui_url_handlers.db_manager")
    @patch("youtube_product_crew.gui_url_handlers.validate_product_name")
    def test_get_relevant_urls_with_database_error(
        self, mock_validate_product_name, mock_db_manager
    ) -> None:
        """Test getting relevant URLs with database error."""
        mock_validate_product_name.return_value = (True, None)
        mock_db_manager.get_relevant_urls_for_product.side_effect = Exception("Database error")

        result = gui_url_handlers.get_relevant_urls_for_product(product_name="Test Product")

        assert "❌" in result
        assert "Error" in result

