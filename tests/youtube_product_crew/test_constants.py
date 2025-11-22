"""
Unit tests for constants module.

Tests that all constants are defined and have expected values.
Includes validation tests to ensure constants are properly configured.
"""

# Standard library imports
import sys
from pathlib import Path

# Add src directory to path for imports
src_path = Path(__file__).parent.parent.parent / "src"
sys.path.insert(0, str(src_path))

# Local application imports
import pytest

from youtube_product_crew import constants


class TestImageConstants:
    """Test cases for image generation constants."""

    def test_default_image_model_exists(self) -> None:
        """Test that DEFAULT_IMAGE_MODEL constant exists."""
        assert hasattr(constants, "DEFAULT_IMAGE_MODEL")
        assert isinstance(constants.DEFAULT_IMAGE_MODEL, str)
        assert constants.DEFAULT_IMAGE_MODEL in ["dall-e-2", "dall-e-3"]

    def test_default_image_size_exists(self) -> None:
        """Test that DEFAULT_IMAGE_SIZE constant exists."""
        assert hasattr(constants, "DEFAULT_IMAGE_SIZE")
        assert isinstance(constants.DEFAULT_IMAGE_SIZE, str)
        assert constants.DEFAULT_IMAGE_SIZE in constants.IMAGE_SIZE_OPTIONS_DALLE3

    def test_default_image_quality_exists(self) -> None:
        """Test that DEFAULT_IMAGE_QUALITY constant exists."""
        assert hasattr(constants, "DEFAULT_IMAGE_QUALITY")
        assert isinstance(constants.DEFAULT_IMAGE_QUALITY, str)
        assert constants.DEFAULT_IMAGE_QUALITY in constants.IMAGE_QUALITY_OPTIONS

    def test_max_image_prompts_exists(self) -> None:
        """Test that MAX_IMAGE_PROMPTS constant exists."""
        assert hasattr(constants, "MAX_IMAGE_PROMPTS")
        assert isinstance(constants.MAX_IMAGE_PROMPTS, int)
        assert constants.MAX_IMAGE_PROMPTS > 0
        assert constants.MAX_IMAGE_PROMPTS <= 10  # Reasonable upper limit

    def test_image_size_options_dalle3(self) -> None:
        """Test that DALL-E 3 image size options are valid."""
        assert hasattr(constants, "IMAGE_SIZE_OPTIONS_DALLE3")
        assert isinstance(constants.IMAGE_SIZE_OPTIONS_DALLE3, list)
        assert len(constants.IMAGE_SIZE_OPTIONS_DALLE3) > 0
        for size in constants.IMAGE_SIZE_OPTIONS_DALLE3:
            assert isinstance(size, str)
            assert "x" in size  # Format: "1024x1024"

    def test_image_size_options_dalle2(self) -> None:
        """Test that DALL-E 2 image size options are valid."""
        assert hasattr(constants, "IMAGE_SIZE_OPTIONS_DALLE2")
        assert isinstance(constants.IMAGE_SIZE_OPTIONS_DALLE2, list)
        assert len(constants.IMAGE_SIZE_OPTIONS_DALLE2) > 0
        for size in constants.IMAGE_SIZE_OPTIONS_DALLE2:
            assert isinstance(size, str)
            assert "x" in size

    def test_image_quality_options(self) -> None:
        """Test that image quality options are valid."""
        assert hasattr(constants, "IMAGE_QUALITY_OPTIONS")
        assert isinstance(constants.IMAGE_QUALITY_OPTIONS, list)
        assert len(constants.IMAGE_QUALITY_OPTIONS) > 0
        assert "standard" in constants.IMAGE_QUALITY_OPTIONS
        assert "hd" in constants.IMAGE_QUALITY_OPTIONS


class TestDatabaseConstants:
    """Test cases for database constants."""

    def test_default_db_name_exists(self) -> None:
        """Test that DEFAULT_DB_NAME constant exists."""
        assert hasattr(constants, "DEFAULT_DB_NAME")
        assert isinstance(constants.DEFAULT_DB_NAME, str)
        assert constants.DEFAULT_DB_NAME.endswith(".db")

    def test_affiliate_db_name_exists(self) -> None:
        """Test that AFFILIATE_DB_NAME constant exists."""
        assert hasattr(constants, "AFFILIATE_DB_NAME")
        assert isinstance(constants.AFFILIATE_DB_NAME, str)
        assert constants.AFFILIATE_DB_NAME.endswith(".db")

    def test_db_names_are_different(self) -> None:
        """Test that database names are unique."""
        assert constants.DEFAULT_DB_NAME != constants.AFFILIATE_DB_NAME


class TestServerConstants:
    """Test cases for server configuration constants."""

    def test_default_port_exists(self) -> None:
        """Test that DEFAULT_PORT constant exists."""
        assert hasattr(constants, "DEFAULT_PORT")
        assert isinstance(constants.DEFAULT_PORT, int)
        assert 1 <= constants.DEFAULT_PORT <= 65535

    def test_default_host_exists(self) -> None:
        """Test that DEFAULT_HOST constant exists."""
        assert hasattr(constants, "DEFAULT_HOST")
        assert isinstance(constants.DEFAULT_HOST, str)
        assert constants.DEFAULT_HOST in ["127.0.0.1", "localhost"]

    def test_external_host_exists(self) -> None:
        """Test that EXTERNAL_HOST constant exists."""
        assert hasattr(constants, "EXTERNAL_HOST")
        assert isinstance(constants.EXTERNAL_HOST, str)
        assert constants.EXTERNAL_HOST == "0.0.0.0"


class TestContentTypeConstants:
    """Test cases for content type constants."""

    def test_content_type_constants_exist(self) -> None:
        """Test that all content type constants exist."""
        assert hasattr(constants, "CONTENT_TYPE_YOUTUBE")
        assert hasattr(constants, "CONTENT_TYPE_SOCIAL")
        assert hasattr(constants, "CONTENT_TYPE_OTHER")

    def test_content_types_list(self) -> None:
        """Test that CONTENT_TYPES list contains all types."""
        assert hasattr(constants, "CONTENT_TYPES")
        assert isinstance(constants.CONTENT_TYPES, list)
        assert constants.CONTENT_TYPE_YOUTUBE in constants.CONTENT_TYPES
        assert constants.CONTENT_TYPE_SOCIAL in constants.CONTENT_TYPES
        assert constants.CONTENT_TYPE_OTHER in constants.CONTENT_TYPES


class TestLengthConstants:
    """Test cases for length limit constants."""

    def test_max_length_constants_exist(self) -> None:
        """Test that all max length constants exist."""
        assert hasattr(constants, "MAX_URL_LENGTH")
        assert hasattr(constants, "MAX_TITLE_LENGTH")
        assert hasattr(constants, "MAX_DESCRIPTION_LENGTH")
        assert hasattr(constants, "MAX_CATEGORY_LENGTH")
        assert hasattr(constants, "MAX_SEARCH_TERM_LENGTH")
        assert hasattr(constants, "MAX_KEYWORD_LENGTH")

    def test_max_length_constants_are_positive(self) -> None:
        """Test that all max length constants are positive integers."""
        assert constants.MAX_URL_LENGTH > 0
        assert constants.MAX_TITLE_LENGTH > 0
        assert constants.MAX_DESCRIPTION_LENGTH > 0
        assert constants.MAX_CATEGORY_LENGTH > 0
        assert constants.MAX_SEARCH_TERM_LENGTH > 0
        assert constants.MAX_KEYWORD_LENGTH > 0

    def test_min_length_constants_exist(self) -> None:
        """Test that all min length constants exist."""
        assert hasattr(constants, "MIN_PRODUCT_NAME_LENGTH")
        assert hasattr(constants, "MIN_TITLE_LENGTH")
        assert hasattr(constants, "MIN_CATEGORY_LENGTH")

    def test_min_length_constants_are_positive(self) -> None:
        """Test that all min length constants are positive integers."""
        assert constants.MIN_PRODUCT_NAME_LENGTH > 0
        assert constants.MIN_TITLE_LENGTH > 0
        assert constants.MIN_CATEGORY_LENGTH > 0

    def test_min_max_length_consistency(self) -> None:
        """Test that min length is less than max length for same field."""
        assert constants.MIN_TITLE_LENGTH < constants.MAX_TITLE_LENGTH
        assert constants.MIN_CATEGORY_LENGTH < constants.MAX_CATEGORY_LENGTH


class TestEnvironmentConstants:
    """Test cases for environment variable name constants."""

    def test_env_constants_exist(self) -> None:
        """Test that environment variable constants exist."""
        assert hasattr(constants, "ENV_OPENAI_API_KEY")
        assert hasattr(constants, "ENV_PORT")
        assert hasattr(constants, "ENV_DEBUG")

    def test_env_constants_are_strings(self) -> None:
        """Test that environment variable constants are strings."""
        assert isinstance(constants.ENV_OPENAI_API_KEY, str)
        assert isinstance(constants.ENV_PORT, str)
        assert isinstance(constants.ENV_DEBUG, str)

    def test_env_constants_not_empty(self) -> None:
        """Test that environment variable constants are not empty."""
        assert len(constants.ENV_OPENAI_API_KEY) > 0
        assert len(constants.ENV_PORT) > 0
        assert len(constants.ENV_DEBUG) > 0


class TestOutputFileConstants:
    """Test cases for output file name constants."""

    def test_output_file_constants_exist(self) -> None:
        """Test that all output file constants exist."""
        assert hasattr(constants, "OUTPUT_FILE_OPENAI_RESEARCH")
        assert hasattr(constants, "OUTPUT_FILE_DEEPSEEK_RESEARCH")
        assert hasattr(constants, "OUTPUT_FILE_GEMINI_RESEARCH")
        assert hasattr(constants, "OUTPUT_FILE_FINAL_REPORT")
        assert hasattr(constants, "OUTPUT_FILE_SCRIPT")
        assert hasattr(constants, "OUTPUT_FILE_KEYWORDS")
        assert hasattr(constants, "OUTPUT_FILE_TITLE")
        assert hasattr(constants, "OUTPUT_FILE_DESCRIPTION")
        assert hasattr(constants, "OUTPUT_FILE_IMAGE_PROMPTS")
        assert hasattr(constants, "OUTPUT_FILE_IMAGE_GENERATION_REPORT")

    def test_output_file_constants_end_with_md(self) -> None:
        """Test that output file constants end with .md."""
        assert constants.OUTPUT_FILE_OPENAI_RESEARCH.endswith(".md")
        assert constants.OUTPUT_FILE_DEEPSEEK_RESEARCH.endswith(".md")
        assert constants.OUTPUT_FILE_GEMINI_RESEARCH.endswith(".md")
        assert constants.OUTPUT_FILE_FINAL_REPORT.endswith(".md")
        assert constants.OUTPUT_FILE_SCRIPT.endswith(".md")
        assert constants.OUTPUT_FILE_KEYWORDS.endswith(".md")
        assert constants.OUTPUT_FILE_TITLE.endswith(".md")
        assert constants.OUTPUT_FILE_DESCRIPTION.endswith(".md")
        assert constants.OUTPUT_FILE_IMAGE_PROMPTS.endswith(".md")
        assert constants.OUTPUT_FILE_IMAGE_GENERATION_REPORT.endswith(".md")


class TestConstantsPerformance:
    """Performance tests for constants module."""

    def test_constant_access_performance(self) -> None:
        """Test that constant access is fast."""
        import time

        start_time = time.time()
        for _ in range(10000):
            _ = constants.DEFAULT_IMAGE_MODEL
            _ = constants.DEFAULT_PORT
            _ = constants.MAX_URL_LENGTH
        elapsed = time.time() - start_time
        assert elapsed < 0.1  # Should be very fast (constant access)

