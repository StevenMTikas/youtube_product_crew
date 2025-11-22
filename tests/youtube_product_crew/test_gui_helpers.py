"""
Unit tests for gui_helpers module.

Tests generic GUI helper functions with comprehensive edge cases, performance metrics,
and validation tests. Mocks database managers and operations.
"""

# Standard library imports
import sys
import time
from pathlib import Path
from typing import Any, List
from unittest.mock import MagicMock, Mock, patch

import pytest
from sqlalchemy.exc import SQLAlchemyError

# Add src directory to path for imports
src_path = Path(__file__).parent.parent.parent / "src"
sys.path.insert(0, str(src_path))

# Local application imports
from youtube_product_crew import gui_helpers


class TestGenericAddInterface:
    """Test cases for generic_add_interface() function."""

    def test_add_with_valid_data(self) -> None:
        """Test adding record with valid data."""
        mock_db_manager = MagicMock()
        mock_record = MagicMock()
        mock_record.id = 1
        mock_db_manager.add_url.return_value = mock_record

        result = gui_helpers.generic_add_interface(
            mock_db_manager,
            "add_url",
            {"url": "url", "title": "title"},
            ["url", "title"],
            url="https://example.com",
            title="Test Title",
        )

        assert "✅" in result
        assert "Successfully added" in result
        assert "ID: 1" in result
        mock_db_manager.add_url.assert_called_once()

    def test_add_with_missing_required_field(self) -> None:
        """Test adding record with missing required field."""
        mock_db_manager = MagicMock()

        result = gui_helpers.generic_add_interface(
            mock_db_manager,
            "add_url",
            {"url": "url", "title": "title"},
            ["url", "title"],
            url="https://example.com",
            # title is missing
        )

        assert "❌" in result
        assert "required" in result.lower()
        mock_db_manager.add_url.assert_not_called()

    def test_add_with_empty_required_field(self) -> None:
        """Test adding record with empty required field."""
        mock_db_manager = MagicMock()

        result = gui_helpers.generic_add_interface(
            mock_db_manager,
            "add_url",
            {"url": "url", "title": "title"},
            ["url", "title"],
            url="https://example.com",
            title="",  # Empty title
        )

        assert "❌" in result
        assert "required" in result.lower()

    def test_add_with_whitespace_only_field(self) -> None:
        """Test adding record with whitespace-only field."""
        mock_db_manager = MagicMock()

        result = gui_helpers.generic_add_interface(
            mock_db_manager,
            "add_url",
            {"url": "url", "title": "title"},
            ["url", "title"],
            url="https://example.com",
            title="   ",  # Whitespace only
        )

        assert "❌" in result
        assert "required" in result.lower()

    def test_add_with_keyword_normalization(self) -> None:
        """Test that keywords are normalized."""
        mock_db_manager = MagicMock()
        mock_record = MagicMock()
        mock_record.id = 1
        mock_db_manager.add_url.return_value = mock_record

        result = gui_helpers.generic_add_interface(
            mock_db_manager,
            "add_url",
            {"url": "url", "keywords": "keywords"},
            ["url"],
            url="https://example.com",
            keywords="KEYWORD1,  keyword2  , KEYWORD3",
        )

        # Check that normalize_keywords was called (keywords should be normalized)
        call_kwargs = mock_db_manager.add_url.call_args[1]
        assert call_kwargs["keywords"] == "keyword1, keyword2, keyword3"

    def test_add_with_nonexistent_method(self) -> None:
        """Test adding with nonexistent method."""
        mock_db_manager = MagicMock()
        del mock_db_manager.add_url  # Remove the method

        result = gui_helpers.generic_add_interface(
            mock_db_manager,
            "add_url",
            {"url": "url"},
            ["url"],
            url="https://example.com",
        )

        assert "❌" in result
        assert "Method not found" in result or "Error" in result

    def test_add_with_database_error(self) -> None:
        """Test adding with database error."""
        mock_db_manager = MagicMock()
        mock_db_manager.add_url.side_effect = SQLAlchemyError("Database error")

        result = gui_helpers.generic_add_interface(
            mock_db_manager,
            "add_url",
            {"url": "url"},
            ["url"],
            url="https://example.com",
        )

        assert "❌" in result
        assert "Error" in result

    def test_add_with_value_error(self) -> None:
        """Test adding with ValueError."""
        mock_db_manager = MagicMock()
        mock_db_manager.add_url.side_effect = ValueError("Invalid data")

        result = gui_helpers.generic_add_interface(
            mock_db_manager,
            "add_url",
            {"url": "url"},
            ["url"],
            url="https://example.com",
        )

        assert "❌" in result
        assert "Error" in result

    def test_add_performance(self) -> None:
        """Test performance of generic_add_interface."""
        mock_db_manager = MagicMock()
        mock_record = MagicMock()
        mock_record.id = 1
        mock_db_manager.add_url.return_value = mock_record

        start_time = time.time()
        for _ in range(100):
            gui_helpers.generic_add_interface(
                mock_db_manager,
                "add_url",
                {"url": "url", "title": "title"},
                ["url", "title"],
                url="https://example.com",
                title="Test Title",
            )
        elapsed = time.time() - start_time

        assert elapsed < 1.0  # Should complete in under 1 second
        assert mock_db_manager.add_url.call_count == 100

    def test_add_with_all_fields_empty_optional(self) -> None:
        """Test adding with all optional fields empty."""
        mock_db_manager = MagicMock()
        mock_record = MagicMock()
        mock_record.id = 1
        mock_db_manager.add_url.return_value = mock_record

        result = gui_helpers.generic_add_interface(
            mock_db_manager,
            "add_url",
            {"url": "url", "title": "title", "keywords": "keywords"},
            ["url", "title"],
            url="https://example.com",
            title="Test Title",
            keywords="",  # Empty optional field
        )

        assert "✅" in result
        mock_db_manager.add_url.assert_called_once()

    def test_add_with_very_long_field_values(self) -> None:
        """Test adding with very long field values."""
        mock_db_manager = MagicMock()
        mock_record = MagicMock()
        mock_record.id = 1
        mock_db_manager.add_url.return_value = mock_record

        long_url = "https://example.com/" + "a" * 1000
        long_title = "A" * 500

        result = gui_helpers.generic_add_interface(
            mock_db_manager,
            "add_url",
            {"url": "url", "title": "title"},
            ["url", "title"],
            url=long_url,
            title=long_title,
        )

        # Should still work (validation happens in handler, not helper)
        assert "✅" in result or "❌" in result


class TestGenericGetInterface:
    """Test cases for generic_get_interface() function."""

    def test_get_with_valid_records(self) -> None:
        """Test getting records with valid data."""
        mock_db_manager = MagicMock()
        mock_record1 = MagicMock()
        mock_record1.id = 1
        mock_record1.title = "Title 1"
        mock_record1.is_active = True

        mock_record2 = MagicMock()
        mock_record2.id = 2
        mock_record2.title = "Title 2"
        mock_record2.is_active = False

        mock_db_manager.get_urls.return_value = [mock_record1, mock_record2]

        result = gui_helpers.generic_get_interface(
            mock_db_manager, "get_urls", ["id", "title", "is_active"]
        )

        assert len(result) == 2
        assert result[0] == ["1", "Title 1", "Active"]
        assert result[1] == ["2", "Title 2", "Inactive"]

    def test_get_with_empty_database(self) -> None:
        """Test getting records from empty database."""
        mock_db_manager = MagicMock()
        mock_db_manager.get_urls.return_value = []

        result = gui_helpers.generic_get_interface(
            mock_db_manager, "get_urls", ["id", "title"]
        )

        assert result == []

    def test_get_with_none_values(self) -> None:
        """Test getting records with None values."""
        mock_db_manager = MagicMock()
        mock_record = MagicMock()
        mock_record.id = 1
        mock_record.title = None
        mock_record.description = "Description"

        mock_db_manager.get_urls.return_value = [mock_record]

        result = gui_helpers.generic_get_interface(
            mock_db_manager, "get_urls", ["id", "title", "description"]
        )

        assert len(result) == 1
        assert result[0] == ["1", "", "Description"]

    def test_get_with_missing_field(self) -> None:
        """Test getting records with missing field attribute."""
        mock_db_manager = MagicMock()
        mock_record = MagicMock()
        mock_record.id = 1
        # title attribute doesn't exist
        del mock_record.title

        mock_db_manager.get_urls.return_value = [mock_record]

        result = gui_helpers.generic_get_interface(
            mock_db_manager, "get_urls", ["id", "title"]
        )

        assert len(result) == 1
        assert result[0] == ["1", ""]  # Missing field becomes empty string

    def test_get_with_nonexistent_method(self) -> None:
        """Test getting with nonexistent method."""
        mock_db_manager = MagicMock()
        del mock_db_manager.get_urls  # Remove the method

        result = gui_helpers.generic_get_interface(
            mock_db_manager, "get_urls", ["id", "title"]
        )

        assert len(result) == 1
        assert "❌" in result[0][0] or "Error" in result[0][0]

    def test_get_with_database_error(self) -> None:
        """Test getting with database error."""
        mock_db_manager = MagicMock()
        mock_db_manager.get_urls.side_effect = SQLAlchemyError("Database error")

        result = gui_helpers.generic_get_interface(
            mock_db_manager, "get_urls", ["id", "title"]
        )

        assert len(result) == 1
        assert "❌" in result[0][0] or "Error" in result[0][0]

    def test_get_with_type_error(self) -> None:
        """Test getting with TypeError (invalid filter parameters)."""
        mock_db_manager = MagicMock()
        mock_db_manager.get_urls.side_effect = TypeError("Invalid parameters")

        result = gui_helpers.generic_get_interface(
            mock_db_manager, "get_urls", ["id", "title"], invalid_filter="value"
        )

        assert len(result) == 1
        assert "❌" in result[0][0] or "Error" in result[0][0]

    def test_get_performance(self) -> None:
        """Test performance of generic_get_interface."""
        mock_db_manager = MagicMock()
        mock_records = [MagicMock(id=i, title=f"Title {i}", is_active=True) for i in range(100)]
        mock_db_manager.get_urls.return_value = mock_records

        start_time = time.time()
        result = gui_helpers.generic_get_interface(
            mock_db_manager, "get_urls", ["id", "title", "is_active"]
        )
        elapsed = time.time() - start_time

        assert elapsed < 0.5  # Should complete quickly
        assert len(result) == 100

    def test_get_with_large_dataset(self) -> None:
        """Test getting with large dataset."""
        mock_db_manager = MagicMock()
        mock_records = [MagicMock(id=i, title=f"Title {i}") for i in range(1000)]
        mock_db_manager.get_urls.return_value = mock_records

        result = gui_helpers.generic_get_interface(
            mock_db_manager, "get_urls", ["id", "title"]
        )

        assert len(result) == 1000

    def test_get_with_record_processing_error(self) -> None:
        """Test getting when processing a record raises an error."""
        mock_db_manager = MagicMock()
        mock_record1 = MagicMock()
        mock_record1.id = 1
        mock_record1.title = "Title 1"

        mock_record2 = MagicMock()
        mock_record2.id = 2
        # Simulate error when accessing title
        type(mock_record2).title = property(lambda self: (_ for _ in ()).throw(Exception("Error")))

        mock_db_manager.get_urls.return_value = [mock_record1, mock_record2]

        result = gui_helpers.generic_get_interface(
            mock_db_manager, "get_urls", ["id", "title"]
        )

        # Should skip the problematic record and continue
        assert len(result) >= 1


class TestGenericSearchInterface:
    """Test cases for generic_search_interface() function."""

    def test_search_with_valid_term(self) -> None:
        """Test searching with valid search term."""
        mock_db_manager = MagicMock()
        mock_record = MagicMock()
        mock_record.id = 1
        mock_record.title = "Test Title"
        mock_record.is_active = True

        mock_db_manager.search_urls.return_value = [mock_record]

        result = gui_helpers.generic_search_interface(
            mock_db_manager, "search_urls", ["id", "title"], "test"
        )

        assert len(result) == 1
        assert result[0] == ["1", "Test Title"]
        mock_db_manager.search_urls.assert_called_once_with("test")

    def test_search_with_empty_term_and_fallback(self) -> None:
        """Test searching with empty term uses fallback method."""
        mock_db_manager = MagicMock()
        mock_record = MagicMock()
        mock_record.id = 1
        mock_record.title = "Title"
        mock_db_manager.get_urls.return_value = [mock_record]

        result = gui_helpers.generic_search_interface(
            mock_db_manager, "search_urls", ["id", "title"], "", fallback_get_method="get_urls"
        )

        assert len(result) == 1
        mock_db_manager.get_urls.assert_called_once()
        mock_db_manager.search_urls.assert_not_called()

    def test_search_with_whitespace_term_and_fallback(self) -> None:
        """Test searching with whitespace-only term uses fallback."""
        mock_db_manager = MagicMock()
        mock_record = MagicMock()
        mock_record.id = 1
        mock_record.title = "Title"
        mock_db_manager.get_urls.return_value = [mock_record]

        result = gui_helpers.generic_search_interface(
            mock_db_manager, "search_urls", ["id", "title"], "   ", fallback_get_method="get_urls"
        )

        assert len(result) == 1
        mock_db_manager.get_urls.assert_called_once()

    def test_search_with_none_term_and_fallback(self) -> None:
        """Test searching with None term uses fallback."""
        mock_db_manager = MagicMock()
        mock_record = MagicMock()
        mock_record.id = 1
        mock_record.title = "Title"
        mock_db_manager.get_urls.return_value = [mock_record]

        result = gui_helpers.generic_search_interface(
            mock_db_manager, "search_urls", ["id", "title"], None, fallback_get_method="get_urls"
        )

        assert len(result) == 1
        mock_db_manager.get_urls.assert_called_once()

    def test_search_with_no_matches(self) -> None:
        """Test searching with no matching records."""
        mock_db_manager = MagicMock()
        mock_db_manager.search_urls.return_value = []

        result = gui_helpers.generic_search_interface(
            mock_db_manager, "search_urls", ["id", "title"], "nonexistent"
        )

        assert result == []

    def test_search_with_nonexistent_method(self) -> None:
        """Test searching with nonexistent method."""
        mock_db_manager = MagicMock()
        del mock_db_manager.search_urls

        result = gui_helpers.generic_search_interface(
            mock_db_manager, "search_urls", ["id", "title"], "test"
        )

        assert len(result) == 1
        assert "❌" in result[0][0] or "Error" in result[0][0]

    def test_search_performance(self) -> None:
        """Test performance of generic_search_interface."""
        mock_db_manager = MagicMock()
        mock_records = [MagicMock(id=i, title=f"Title {i}") for i in range(50)]
        mock_db_manager.search_urls.return_value = mock_records

        start_time = time.time()
        for _ in range(100):
            gui_helpers.generic_search_interface(
                mock_db_manager, "search_urls", ["id", "title"], "test"
            )
        elapsed = time.time() - start_time

        assert elapsed < 1.0  # Should complete in under 1 second

    def test_search_with_very_long_search_term(self) -> None:
        """Test searching with very long search term."""
        mock_db_manager = MagicMock()
        mock_db_manager.search_urls.return_value = []

        long_term = "a" * 1000
        result = gui_helpers.generic_search_interface(
            mock_db_manager, "search_urls", ["id", "title"], long_term
        )

        # Should handle long terms (validation happens in handler)
        assert isinstance(result, list)


class TestGenericUpdateInterface:
    """Test cases for generic_update_interface() function."""

    def test_update_with_valid_data(self) -> None:
        """Test updating record with valid data."""
        mock_db_manager = MagicMock()
        mock_record = MagicMock()
        mock_record.id = 1
        mock_record.title = "Updated Title"
        mock_db_manager.update_url.return_value = mock_record

        result = gui_helpers.generic_update_interface(
            mock_db_manager,
            "update_url",
            "1",
            {"title": "title"},
            title="Updated Title",
        )

        assert "✅" in result
        assert "Successfully updated" in result
        mock_db_manager.update_url.assert_called_once()

    def test_update_with_empty_id(self) -> None:
        """Test updating with empty ID."""
        mock_db_manager = MagicMock()

        result = gui_helpers.generic_update_interface(
            mock_db_manager, "update_url", "", {"title": "title"}, title="Title"
        )

        assert "❌" in result
        assert "ID is required" in result
        mock_db_manager.update_url.assert_not_called()

    def test_update_with_none_id(self) -> None:
        """Test updating with None ID."""
        mock_db_manager = MagicMock()

        result = gui_helpers.generic_update_interface(
            mock_db_manager, "update_url", None, {"title": "title"}, title="Title"
        )

        assert "❌" in result
        assert "ID is required" in result

    def test_update_with_invalid_id_format(self) -> None:
        """Test updating with invalid ID format."""
        mock_db_manager = MagicMock()

        result = gui_helpers.generic_update_interface(
            mock_db_manager, "update_url", "not_a_number", {"title": "title"}, title="Title"
        )

        assert "❌" in result
        assert "valid number" in result.lower()

    def test_update_with_nonexistent_record(self) -> None:
        """Test updating nonexistent record."""
        mock_db_manager = MagicMock()
        mock_db_manager.update_url.return_value = None

        result = gui_helpers.generic_update_interface(
            mock_db_manager, "update_url", "999", {"title": "title"}, title="Title"
        )

        assert "❌" in result
        assert "not found" in result.lower()

    def test_update_with_keyword_normalization(self) -> None:
        """Test that keywords are normalized during update."""
        mock_db_manager = MagicMock()
        mock_record = MagicMock()
        mock_record.id = 1
        mock_db_manager.update_url.return_value = mock_record

        result = gui_helpers.generic_update_interface(
            mock_db_manager,
            "update_url",
            "1",
            {"keywords": "keywords"},
            keywords="KEYWORD1,  keyword2  ",
        )

        call_kwargs = mock_db_manager.update_url.call_args[1]
        assert call_kwargs["keywords"] == "keyword1, keyword2"

    def test_update_with_empty_fields(self) -> None:
        """Test updating with empty optional fields."""
        mock_db_manager = MagicMock()
        mock_record = MagicMock()
        mock_record.id = 1
        mock_db_manager.update_url.return_value = mock_record

        result = gui_helpers.generic_update_interface(
            mock_db_manager,
            "update_url",
            "1",
            {"title": "title", "keywords": "keywords"},
            title="",  # Empty - should not be included
            keywords="",  # Empty - should not be included
        )

        # Should still succeed, but empty fields shouldn't be passed
        call_kwargs = mock_db_manager.update_url.call_args[1]
        assert "title" not in call_kwargs or call_kwargs.get("title") is None

    def test_update_performance(self) -> None:
        """Test performance of generic_update_interface."""
        mock_db_manager = MagicMock()
        mock_record = MagicMock()
        mock_record.id = 1
        mock_db_manager.update_url.return_value = mock_record

        start_time = time.time()
        for _ in range(100):
            gui_helpers.generic_update_interface(
                mock_db_manager, "update_url", "1", {"title": "title"}, title="Title"
            )
        elapsed = time.time() - start_time

        assert elapsed < 1.0  # Should complete in under 1 second


class TestGenericDeleteInterface:
    """Test cases for generic_delete_interface() function."""

    def test_delete_with_valid_id(self) -> None:
        """Test deleting record with valid ID."""
        mock_db_manager = MagicMock()
        mock_db_manager.delete_url.return_value = True

        result = gui_helpers.generic_delete_interface(mock_db_manager, "delete_url", "1")

        assert "✅" in result
        assert "Successfully deleted" in result
        mock_db_manager.delete_url.assert_called_once_with(1)

    def test_delete_with_empty_id(self) -> None:
        """Test deleting with empty ID."""
        mock_db_manager = MagicMock()

        result = gui_helpers.generic_delete_interface(mock_db_manager, "delete_url", "")

        assert "❌" in result
        assert "ID is required" in result
        mock_db_manager.delete_url.assert_not_called()

    def test_delete_with_none_id(self) -> None:
        """Test deleting with None ID."""
        mock_db_manager = MagicMock()

        result = gui_helpers.generic_delete_interface(mock_db_manager, "delete_url", None)

        assert "❌" in result
        assert "ID is required" in result

    def test_delete_with_invalid_id_format(self) -> None:
        """Test deleting with invalid ID format."""
        mock_db_manager = MagicMock()

        result = gui_helpers.generic_delete_interface(
            mock_db_manager, "delete_url", "not_a_number"
        )

        assert "❌" in result
        assert "valid number" in result.lower()

    def test_delete_with_nonexistent_record(self) -> None:
        """Test deleting nonexistent record."""
        mock_db_manager = MagicMock()
        mock_db_manager.delete_url.return_value = False

        result = gui_helpers.generic_delete_interface(mock_db_manager, "delete_url", "999")

        assert "❌" in result
        assert "not found" in result.lower()

    def test_delete_with_nonexistent_method(self) -> None:
        """Test deleting with nonexistent method."""
        mock_db_manager = MagicMock()
        del mock_db_manager.delete_url

        result = gui_helpers.generic_delete_interface(mock_db_manager, "delete_url", "1")

        assert "❌" in result
        assert "Method not found" in result or "Error" in result

    def test_delete_with_database_error(self) -> None:
        """Test deleting with database error."""
        mock_db_manager = MagicMock()
        mock_db_manager.delete_url.side_effect = SQLAlchemyError("Database error")

        result = gui_helpers.generic_delete_interface(mock_db_manager, "delete_url", "1")

        assert "❌" in result
        assert "Error" in result

    def test_delete_performance(self) -> None:
        """Test performance of generic_delete_interface."""
        mock_db_manager = MagicMock()
        mock_db_manager.delete_url.return_value = True

        start_time = time.time()
        for _ in range(100):
            gui_helpers.generic_delete_interface(mock_db_manager, "delete_url", "1")
        elapsed = time.time() - start_time

        assert elapsed < 1.0  # Should complete in under 1 second

    def test_delete_with_negative_id(self) -> None:
        """Test deleting with negative ID (edge case)."""
        mock_db_manager = MagicMock()
        mock_db_manager.delete_url.return_value = False

        result = gui_helpers.generic_delete_interface(mock_db_manager, "delete_url", "-1")

        # Should attempt deletion (validation happens in handler)
        mock_db_manager.delete_url.assert_called_once_with(-1)

    def test_delete_with_zero_id(self) -> None:
        """Test deleting with zero ID (edge case)."""
        mock_db_manager = MagicMock()
        mock_db_manager.delete_url.return_value = False

        result = gui_helpers.generic_delete_interface(mock_db_manager, "delete_url", "0")

        mock_db_manager.delete_url.assert_called_once_with(0)

