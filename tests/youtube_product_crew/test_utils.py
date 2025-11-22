"""
Unit tests for utils module.

Tests utility functions with comprehensive edge cases, performance metrics,
and validation tests.
"""

# Standard library imports
import os
import sys
import tempfile
import time
from pathlib import Path
from typing import Any, Dict, List
from unittest.mock import patch

import pytest

# Add src directory to path for imports
src_path = Path(__file__).parent.parent.parent / "src"
sys.path.insert(0, str(src_path))

# Local application imports
from youtube_product_crew import utils


class TestGetProjectRoot:
    """Test cases for get_project_root() function."""

    def test_get_project_root_returns_path(self) -> None:
        """Test that get_project_root returns a Path object."""
        result = utils.get_project_root()
        assert isinstance(result, Path)
        assert result.is_absolute()

    def test_get_project_root_exists(self) -> None:
        """Test that project root directory exists."""
        result = utils.get_project_root()
        assert result.exists()
        assert result.is_dir()

    def test_get_project_root_contains_pyproject_toml(self) -> None:
        """Test that project root contains pyproject.toml."""
        result = utils.get_project_root()
        pyproject = result / "pyproject.toml"
        assert pyproject.exists()

    def test_get_project_root_performance(self) -> None:
        """Test performance of get_project_root."""
        start_time = time.time()
        for _ in range(1000):
            _ = utils.get_project_root()
        elapsed = time.time() - start_time
        assert elapsed < 1.0  # Should complete in under 1 second

    def test_get_project_root_consistency(self) -> None:
        """Test that get_project_root returns consistent results."""
        result1 = utils.get_project_root()
        result2 = utils.get_project_root()
        assert result1 == result2


class TestGetOutputDir:
    """Test cases for get_output_dir() function."""

    def test_get_output_dir_returns_string(self) -> None:
        """Test that get_output_dir returns a string."""
        result = utils.get_output_dir()
        assert isinstance(result, str)
        assert len(result) > 0

    def test_get_output_dir_creates_directory(self) -> None:
        """Test that get_output_dir creates the directory if it doesn't exist."""
        with tempfile.TemporaryDirectory() as tmpdir:
            with patch("youtube_product_crew.utils.get_project_root") as mock_root:
                mock_root.return_value = Path(tmpdir)
                result = utils.get_output_dir()
                assert Path(result).exists()
                assert Path(result).is_dir()

    def test_get_output_dir_with_subdir(self) -> None:
        """Test get_output_dir with subdirectory."""
        result = utils.get_output_dir("images")
        assert isinstance(result, str)
        assert "images" in result
        assert Path(result).exists()

    def test_get_output_dir_with_empty_subdir(self) -> None:
        """Test get_output_dir with empty subdirectory string."""
        result = utils.get_output_dir("")
        assert isinstance(result, str)
        assert Path(result).exists()

    def test_get_output_dir_with_nested_subdir(self) -> None:
        """Test get_output_dir with nested subdirectory."""
        result = utils.get_output_dir("images/subdir")
        assert isinstance(result, str)
        assert Path(result).exists()

    def test_get_output_dir_performance(self) -> None:
        """Test performance of get_output_dir."""
        start_time = time.time()
        for _ in range(100):
            _ = utils.get_output_dir()
        elapsed = time.time() - start_time
        assert elapsed < 1.0  # Should complete in under 1 second

    def test_get_output_dir_permission_error(self) -> None:
        """Test get_output_dir handles permission errors."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Make directory read-only (Unix only)
            if os.name != "nt":  # Not Windows
                os.chmod(tmpdir, 0o444)
                with patch("youtube_product_crew.utils.get_project_root") as mock_root:
                    mock_root.return_value = Path(tmpdir) / "nonexistent"
                    with pytest.raises(PermissionError):
                        utils.get_output_dir()


class TestNormalizeKeywords:
    """Test cases for normalize_keywords() function."""

    def test_normalize_keywords_valid_input(self) -> None:
        """Test normalize_keywords with valid input."""
        result = utils.normalize_keywords("keyword1, keyword2, keyword3")
        assert result == "keyword1, keyword2, keyword3"

    def test_normalize_keywords_with_spaces(self) -> None:
        """Test normalize_keywords removes extra spaces."""
        result = utils.normalize_keywords("keyword1 , keyword2 , keyword3")
        assert result == "keyword1, keyword2, keyword3"

    def test_normalize_keywords_lowercase(self) -> None:
        """Test normalize_keywords converts to lowercase."""
        result = utils.normalize_keywords("KEYWORD1, KEYWORD2")
        assert result == "keyword1, keyword2"

    def test_normalize_keywords_empty_string(self) -> None:
        """Test normalize_keywords with empty string."""
        result = utils.normalize_keywords("")
        assert result is None

    def test_normalize_keywords_whitespace_only(self) -> None:
        """Test normalize_keywords with whitespace-only string."""
        result = utils.normalize_keywords("   ")
        assert result is None

    def test_normalize_keywords_none_input(self) -> None:
        """Test normalize_keywords with None input."""
        result = utils.normalize_keywords(None)
        assert result is None

    def test_normalize_keywords_single_keyword(self) -> None:
        """Test normalize_keywords with single keyword."""
        result = utils.normalize_keywords("keyword")
        assert result == "keyword"

    def test_normalize_keywords_empty_items(self) -> None:
        """Test normalize_keywords filters out empty items."""
        result = utils.normalize_keywords("keyword1, , keyword2,  ")
        assert result == "keyword1, keyword2"

    def test_normalize_keywords_mixed_case(self) -> None:
        """Test normalize_keywords with mixed case."""
        result = utils.normalize_keywords("KeyWord1, KEYWORD2, keyword3")
        assert result == "keyword1, keyword2, keyword3"

    def test_normalize_keywords_performance(self) -> None:
        """Test performance of normalize_keywords."""
        keywords = "keyword, " * 100  # 100 keywords
        start_time = time.time()
        for _ in range(1000):
            _ = utils.normalize_keywords(keywords)
        elapsed = time.time() - start_time
        assert elapsed < 1.0  # Should complete in under 1 second

    def test_normalize_keywords_very_long_string(self) -> None:
        """Test normalize_keywords with very long string."""
        long_keywords = "keyword, " * 1000  # 1000 keywords
        result = utils.normalize_keywords(long_keywords)
        assert result is not None
        assert len(result) > 0


class TestValidateRequiredFields:
    """Test cases for validate_required_fields() function."""

    def test_validate_required_fields_all_present(self) -> None:
        """Test validate_required_fields with all required fields present."""
        fields = {"field1": "value1", "field2": "value2", "field3": "value3"}
        required = ["field1", "field2"]
        is_valid, error = utils.validate_required_fields(fields, required)
        assert is_valid is True
        assert error == ""

    def test_validate_required_fields_missing_field(self) -> None:
        """Test validate_required_fields with missing field."""
        fields = {"field1": "value1"}
        required = ["field1", "field2"]
        is_valid, error = utils.validate_required_fields(fields, required)
        assert is_valid is False
        assert "field2" in error.lower() or "Field2" in error

    def test_validate_required_fields_empty_value(self) -> None:
        """Test validate_required_fields with empty value."""
        fields = {"field1": "", "field2": "value2"}
        required = ["field1", "field2"]
        is_valid, error = utils.validate_required_fields(fields, required)
        assert is_valid is False
        assert "field1" in error.lower() or "Field1" in error

    def test_validate_required_fields_whitespace_only(self) -> None:
        """Test validate_required_fields with whitespace-only value."""
        fields = {"field1": "   ", "field2": "value2"}
        required = ["field1", "field2"]
        is_valid, error = utils.validate_required_fields(fields, required)
        assert is_valid is False

    def test_validate_required_fields_none_value(self) -> None:
        """Test validate_required_fields with None value."""
        fields = {"field1": None, "field2": "value2"}
        required = ["field1", "field2"]
        is_valid, error = utils.validate_required_fields(fields, required)
        assert is_valid is False

    def test_validate_required_fields_empty_required_list(self) -> None:
        """Test validate_required_fields with empty required list."""
        fields = {"field1": "value1"}
        required: List[str] = []
        is_valid, error = utils.validate_required_fields(fields, required)
        assert is_valid is True
        assert error == ""

    def test_validate_required_fields_numeric_value(self) -> None:
        """Test validate_required_fields with numeric value."""
        fields = {"field1": 123, "field2": "value2"}
        required = ["field1", "field2"]
        is_valid, error = utils.validate_required_fields(fields, required)
        assert is_valid is True

    def test_validate_required_fields_zero_value(self) -> None:
        """Test validate_required_fields with zero value."""
        fields = {"field1": 0, "field2": "value2"}
        required = ["field1", "field2"]
        is_valid, error = utils.validate_required_fields(fields, required)
        assert is_valid is True  # Zero is a valid value

    def test_validate_required_fields_performance(self) -> None:
        """Test performance of validate_required_fields."""
        fields = {f"field{i}": f"value{i}" for i in range(100)}
        required = [f"field{i}" for i in range(50)]
        start_time = time.time()
        for _ in range(1000):
            _ = utils.validate_required_fields(fields, required)
        elapsed = time.time() - start_time
        assert elapsed < 1.0  # Should complete in under 1 second


class TestFormatError:
    """Test cases for format_error() function."""

    def test_format_error_adds_prefix(self) -> None:
        """Test that format_error adds error prefix."""
        result = utils.format_error("Test error")
        assert "❌" in result
        assert "Error" in result
        assert "Test error" in result

    def test_format_error_empty_message(self) -> None:
        """Test format_error with empty message."""
        result = utils.format_error("")
        assert "❌" in result
        assert "Error" in result

    def test_format_error_special_characters(self) -> None:
        """Test format_error with special characters."""
        result = utils.format_error("Error: @#$%^&*()")
        assert "❌" in result
        assert "@#$%^&*()" in result

    def test_format_error_performance(self) -> None:
        """Test performance of format_error."""
        start_time = time.time()
        for _ in range(10000):
            _ = utils.format_error("Test error")
        elapsed = time.time() - start_time
        assert elapsed < 1.0  # Should complete in under 1 second


class TestFormatSuccess:
    """Test cases for format_success() function."""

    def test_format_success_adds_prefix(self) -> None:
        """Test that format_success adds success prefix."""
        result = utils.format_success("Test success")
        assert "✅" in result
        assert "Test success" in result

    def test_format_success_empty_message(self) -> None:
        """Test format_success with empty message."""
        result = utils.format_success("")
        assert "✅" in result

    def test_format_success_performance(self) -> None:
        """Test performance of format_success."""
        start_time = time.time()
        for _ in range(10000):
            _ = utils.format_success("Test success")
        elapsed = time.time() - start_time
        assert elapsed < 1.0  # Should complete in under 1 second


class TestFormatWarning:
    """Test cases for format_warning() function."""

    def test_format_warning_adds_prefix(self) -> None:
        """Test that format_warning adds warning prefix."""
        result = utils.format_warning("Test warning")
        assert "⚠️" in result
        assert "Test warning" in result

    def test_format_warning_empty_message(self) -> None:
        """Test format_warning with empty message."""
        result = utils.format_warning("")
        assert "⚠️" in result

    def test_format_warning_performance(self) -> None:
        """Test performance of format_warning."""
        start_time = time.time()
        for _ in range(10000):
            _ = utils.format_warning("Test warning")
        elapsed = time.time() - start_time
        assert elapsed < 1.0  # Should complete in under 1 second

