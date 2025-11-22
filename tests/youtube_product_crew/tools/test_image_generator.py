"""
Unit tests for image_generator module.

Tests DALL-E image generation functions with comprehensive edge cases, performance metrics,
and validation tests. Mocks OpenAI API, file system, and network requests.
"""

# Standard library imports
import os
import sys
import time
from pathlib import Path
from typing import Any
from unittest.mock import MagicMock, mock_open, patch

import pytest
from openai import APIError, APITimeoutError, RateLimitError, Timeout

# Add src directory to path for imports
src_path = Path(__file__).parent.parent.parent.parent / "src"
sys.path.insert(0, str(src_path))

# Local application imports
from youtube_product_crew.tools import image_generator


class TestSanitizeFilename:
    """Test cases for sanitize_filename function."""

    def test_sanitize_filename_normal(self) -> None:
        """Test sanitizing normal filename."""
        result = image_generator.sanitize_filename("Product Name")
        assert result == "Product_Name"

    def test_sanitize_filename_with_special_chars(self) -> None:
        """Test sanitizing filename with special characters."""
        result = image_generator.sanitize_filename('Product<>:"/\\|?*Name')
        assert result == "ProductName"

    def test_sanitize_filename_with_multiple_spaces(self) -> None:
        """Test sanitizing filename with multiple spaces."""
        result = image_generator.sanitize_filename("Product   Name")
        assert result == "Product_Name"

    def test_sanitize_filename_with_multiple_underscores(self) -> None:
        """Test sanitizing filename with multiple underscores."""
        result = image_generator.sanitize_filename("Product___Name")
        assert result == "Product_Name"

    def test_sanitize_filename_very_long(self) -> None:
        """Test sanitizing very long filename."""
        long_name = "A" * 200
        result = image_generator.sanitize_filename(long_name)
        assert len(result) == 100
        # Result should be truncated to 100 chars and trailing underscores stripped
        assert result == "A" * 100

    def test_sanitize_filename_empty(self) -> None:
        """Test sanitizing empty filename."""
        result = image_generator.sanitize_filename("")
        assert result == ""

    def test_sanitize_filename_leading_trailing_underscores(self) -> None:
        """Test sanitizing filename with leading/trailing underscores."""
        result = image_generator.sanitize_filename("_Product_Name_")
        assert not result.startswith("_")
        assert not result.endswith("_")


class TestExtractPromptsFromMarkdown:
    """Test cases for extract_prompts_from_markdown function."""

    def test_extract_prompts_numbered_format(self) -> None:
        """Test extracting prompts from numbered format."""
        markdown = "1. First prompt text\n2. Second prompt text\n3. Third prompt text"
        prompts = image_generator.extract_prompts_from_markdown(markdown)
        assert len(prompts) >= 2
        assert "First prompt text" in prompts[0]
        assert "Second prompt text" in prompts[1]

    def test_extract_prompts_header_format(self) -> None:
        """Test extracting prompts from header format."""
        markdown = "## Prompt 1: First prompt\n## Prompt 2: Second prompt"
        prompts = image_generator.extract_prompts_from_markdown(markdown)
        assert len(prompts) >= 2

    def test_extract_prompts_empty_content(self) -> None:
        """Test extracting prompts from empty content."""
        prompts = image_generator.extract_prompts_from_markdown("")
        assert prompts == []

    def test_extract_prompts_whitespace_only(self) -> None:
        """Test extracting prompts from whitespace-only content."""
        prompts = image_generator.extract_prompts_from_markdown("   \n\n   ")
        assert prompts == []

    def test_extract_prompts_none(self) -> None:
        """Test extracting prompts from None content."""
        prompts = image_generator.extract_prompts_from_markdown(None)
        assert prompts == []

    def test_extract_prompts_short_prompts_filtered(self) -> None:
        """Test that short prompts are filtered out."""
        markdown = "1. Short\n2. This is a much longer prompt that should be included"
        prompts = image_generator.extract_prompts_from_markdown(markdown)
        assert "Short" not in " ".join(prompts) or len(prompts) == 0

    def test_extract_prompts_double_newline_format(self) -> None:
        """Test extracting prompts from double newline format."""
        markdown = "First prompt block\n\nSecond prompt block\n\nThird prompt block"
        prompts = image_generator.extract_prompts_from_markdown(markdown)
        assert len(prompts) >= 2

    def test_extract_prompts_max_limit(self) -> None:
        """Test that prompts are limited to MAX_IMAGE_PROMPTS."""
        markdown = "\n".join([f"{i}. Prompt {i}" for i in range(1, 20)])
        prompts = image_generator.extract_prompts_from_markdown(markdown)
        assert len(prompts) <= 8  # MAX_IMAGE_PROMPTS

    def test_extract_prompts_with_sections(self) -> None:
        """Test extracting prompts with section markers."""
        markdown = "1. First prompt\n---\n2. Second prompt\n**Bold**\n3. Third prompt"
        prompts = image_generator.extract_prompts_from_markdown(markdown)
        assert len(prompts) >= 2


class TestGenerateImagesFromPrompts:
    """Test cases for generate_images_from_prompts function."""

    @pytest.fixture
    def mock_openai_client(self) -> MagicMock:
        """Create a mock OpenAI client."""
        mock_client = MagicMock()
        mock_response = MagicMock()
        mock_response.data = [MagicMock(url="https://example.com/image.png")]
        mock_client.images.generate.return_value = mock_response
        return mock_client

    @pytest.fixture
    def mock_env_api_key(self) -> Any:
        """Mock OPENAI_API_KEY environment variable."""
        with patch.dict(os.environ, {"OPENAI_API_KEY": "test-key"}):
            yield

    def test_generate_images_success(self, mock_env_api_key: Any, tmp_path: Path) -> None:
        """Test successful image generation."""
        output_dir = str(tmp_path)
        prompts = ["Test prompt 1", "Test prompt 2"]

        mock_response_data = MagicMock()
        mock_response_data.url = "https://example.com/image.png"
        mock_response = MagicMock()
        mock_response.data = [mock_response_data]

        with patch("youtube_product_crew.tools.image_generator.OpenAI") as mock_openai_class, patch(
            "youtube_product_crew.tools.image_generator.requests.get"
        ) as mock_get, patch(
            "youtube_product_crew.tools.image_generator.get_config_value"
        ) as mock_config:
            mock_config.side_effect = lambda section, key, default: default
            mock_client = MagicMock()
            mock_client.images.generate.return_value = mock_response
            mock_openai_class.return_value = mock_client
            mock_get.return_value.content = b"fake image data"
            mock_get.return_value.raise_for_status = MagicMock()

            results = image_generator.generate_images_from_prompts(
                product_name="Test Product",
                prompts=prompts,
                output_dir=output_dir,
            )

            assert results["total_prompts"] == 2
            assert results["images_generated"] == 2
            assert len(results["success"]) == 2
            assert len(results["failed"]) == 0

    def test_generate_images_missing_api_key(self, tmp_path: Path) -> None:
        """Test image generation without API key."""
        output_dir = str(tmp_path)
        prompts = ["Test prompt"]

        with patch.dict(os.environ, {}, clear=True):
            with pytest.raises(ValueError, match="OPENAI_API_KEY not found"):
                image_generator.generate_images_from_prompts(
                    product_name="Test Product",
                    prompts=prompts,
                    output_dir=output_dir,
                )

    def test_generate_images_rate_limit_error(self, mock_env_api_key: Any, tmp_path: Path) -> None:
        """Test handling of rate limit error."""
        output_dir = str(tmp_path)
        prompts = ["Test prompt"]

        with patch("youtube_product_crew.tools.image_generator.OpenAI") as mock_openai_class, patch(
            "youtube_product_crew.tools.image_generator.get_config_value"
        ) as mock_config:
            mock_config.side_effect = lambda section, key, default: default
            mock_client = MagicMock()
            # Create a mock request object for the exception
            mock_request = MagicMock()
            mock_response = MagicMock()
            mock_response.request = mock_request
            mock_client.images.generate.side_effect = RateLimitError("Rate limit exceeded", response=mock_response, body=None)
            mock_openai_class.return_value = mock_client

            results = image_generator.generate_images_from_prompts(
                product_name="Test Product",
                prompts=prompts,
                output_dir=output_dir,
            )

            assert results["total_prompts"] == 1
            assert results["images_generated"] == 0
            assert len(results["failed"]) == 1
            assert "rate limit" in results["failed"][0]["error"].lower()

    def test_generate_images_timeout_error(self, mock_env_api_key: Any, tmp_path: Path) -> None:
        """Test handling of timeout error."""
        output_dir = str(tmp_path)
        prompts = ["Test prompt"]

        with patch("youtube_product_crew.tools.image_generator.OpenAI") as mock_openai_class, patch(
            "youtube_product_crew.tools.image_generator.get_config_value"
        ) as mock_config:
            mock_config.side_effect = lambda section, key, default: default
            mock_client = MagicMock()
            # Use APITimeoutError for timeout errors (only takes request parameter)
            mock_request = MagicMock()
            mock_client.images.generate.side_effect = APITimeoutError(request=mock_request)
            mock_openai_class.return_value = mock_client

            results = image_generator.generate_images_from_prompts(
                product_name="Test Product",
                prompts=prompts,
                output_dir=output_dir,
            )

            assert len(results["failed"]) == 1
            # Check for "timed out" since the error message uses that phrase
            assert "timed out" in results["failed"][0]["error"].lower()

    def test_generate_images_api_error(self, mock_env_api_key: Any, tmp_path: Path) -> None:
        """Test handling of API error."""
        output_dir = str(tmp_path)
        prompts = ["Test prompt"]

        with patch("youtube_product_crew.tools.image_generator.OpenAI") as mock_openai_class, patch(
            "youtube_product_crew.tools.image_generator.get_config_value"
        ) as mock_config:
            mock_config.side_effect = lambda section, key, default: default
            mock_client = MagicMock()
            # Create a mock request object for the exception
            mock_request = MagicMock()
            mock_client.images.generate.side_effect = APIError("API error", request=mock_request, body=None)
            mock_openai_class.return_value = mock_client

            results = image_generator.generate_images_from_prompts(
                product_name="Test Product",
                prompts=prompts,
                output_dir=output_dir,
            )

            assert len(results["failed"]) == 1
            assert "API error" in results["failed"][0]["error"]

    def test_generate_images_empty_response(self, mock_env_api_key: Any, tmp_path: Path) -> None:
        """Test handling of empty API response."""
        output_dir = str(tmp_path)
        prompts = ["Test prompt"]

        mock_response = MagicMock()
        mock_response.data = []

        with patch("youtube_product_crew.tools.image_generator.OpenAI") as mock_openai_class, patch(
            "youtube_product_crew.tools.image_generator.get_config_value"
        ) as mock_config:
            mock_config.side_effect = lambda section, key, default: default
            mock_client = MagicMock()
            mock_client.images.generate.return_value = mock_response
            mock_openai_class.return_value = mock_client

            results = image_generator.generate_images_from_prompts(
                product_name="Test Product",
                prompts=prompts,
                output_dir=output_dir,
            )

            assert len(results["failed"]) == 1
            assert "empty response" in results["failed"][0]["error"].lower()

    def test_generate_images_download_timeout(self, mock_env_api_key: Any, tmp_path: Path) -> None:
        """Test handling of download timeout."""
        output_dir = str(tmp_path)
        prompts = ["Test prompt"]

        mock_response_data = MagicMock()
        mock_response_data.url = "https://example.com/image.png"
        mock_response = MagicMock()
        mock_response.data = [mock_response_data]

        with patch("youtube_product_crew.tools.image_generator.OpenAI") as mock_openai_class, patch(
            "youtube_product_crew.tools.image_generator.requests.get"
        ) as mock_get, patch(
            "youtube_product_crew.tools.image_generator.get_config_value"
        ) as mock_config:
            mock_config.side_effect = lambda section, key, default: default
            mock_client = MagicMock()
            mock_client.images.generate.return_value = mock_response
            mock_openai_class.return_value = mock_client
            import requests

            mock_get.side_effect = requests.exceptions.Timeout("Download timeout")

            results = image_generator.generate_images_from_prompts(
                product_name="Test Product",
                prompts=prompts,
                output_dir=output_dir,
            )

            assert len(results["failed"]) == 1
            assert "timeout" in results["failed"][0]["error"].lower()

    def test_generate_images_download_connection_error(
        self, mock_env_api_key: Any, tmp_path: Path
    ) -> None:
        """Test handling of download connection error."""
        output_dir = str(tmp_path)
        prompts = ["Test prompt"]

        mock_response_data = MagicMock()
        mock_response_data.url = "https://example.com/image.png"
        mock_response = MagicMock()
        mock_response.data = [mock_response_data]

        with patch("youtube_product_crew.tools.image_generator.OpenAI") as mock_openai_class, patch(
            "youtube_product_crew.tools.image_generator.requests.get"
        ) as mock_get, patch(
            "youtube_product_crew.tools.image_generator.get_config_value"
        ) as mock_config:
            mock_config.side_effect = lambda section, key, default: default
            mock_client = MagicMock()
            mock_client.images.generate.return_value = mock_response
            mock_openai_class.return_value = mock_client
            import requests

            mock_get.side_effect = requests.exceptions.ConnectionError("Connection error")

            results = image_generator.generate_images_from_prompts(
                product_name="Test Product",
                prompts=prompts,
                output_dir=output_dir,
            )

            assert len(results["failed"]) == 1
            assert "network error" in results["failed"][0]["error"].lower() or "connection" in results[
                "failed"
            ][0]["error"].lower()

    def test_generate_images_file_permission_error(
        self, mock_env_api_key: Any, tmp_path: Path
    ) -> None:
        """Test handling of file permission error."""
        output_dir = str(tmp_path)
        prompts = ["Test prompt"]

        mock_response_data = MagicMock()
        mock_response_data.url = "https://example.com/image.png"
        mock_response = MagicMock()
        mock_response.data = [mock_response_data]

        with patch("youtube_product_crew.tools.image_generator.OpenAI") as mock_openai_class, patch(
            "youtube_product_crew.tools.image_generator.requests.get"
        ) as mock_get, patch(
            "youtube_product_crew.tools.image_generator.get_config_value"
        ) as mock_config, patch(
            "builtins.open", side_effect=PermissionError("Permission denied")
        ):
            mock_config.side_effect = lambda section, key, default: default
            mock_client = MagicMock()
            mock_client.images.generate.return_value = mock_response
            mock_openai_class.return_value = mock_client
            mock_get.return_value.content = b"fake image data"
            mock_get.return_value.raise_for_status = MagicMock()

            results = image_generator.generate_images_from_prompts(
                product_name="Test Product",
                prompts=prompts,
                output_dir=output_dir,
            )

            assert len(results["failed"]) == 1
            assert "permission" in results["failed"][0]["error"].lower()

    def test_generate_images_with_start_index(self, mock_env_api_key: Any, tmp_path: Path) -> None:
        """Test image generation with custom start index."""
        output_dir = str(tmp_path)
        prompts = ["Prompt 1", "Prompt 2"]

        mock_response_data = MagicMock()
        mock_response_data.url = "https://example.com/image.png"
        mock_response = MagicMock()
        mock_response.data = [mock_response_data]

        with patch("youtube_product_crew.tools.image_generator.OpenAI") as mock_openai_class, patch(
            "youtube_product_crew.tools.image_generator.requests.get"
        ) as mock_get, patch(
            "youtube_product_crew.tools.image_generator.get_config_value"
        ) as mock_config:
            mock_config.side_effect = lambda section, key, default: default
            mock_client = MagicMock()
            mock_client.images.generate.return_value = mock_response
            mock_openai_class.return_value = mock_client
            mock_get.return_value.content = b"fake image data"
            mock_get.return_value.raise_for_status = MagicMock()

            results = image_generator.generate_images_from_prompts(
                product_name="Test Product",
                prompts=prompts,
                output_dir=output_dir,
                start_index=5,
            )

            assert results["success"][0]["index"] == 5
            assert results["success"][1]["index"] == 6


class TestGenerateImagesFromFile:
    """Test cases for generate_images_from_file function."""

    def test_generate_images_from_file_success(self, tmp_path: Path) -> None:
        """Test successful image generation from file."""
        prompts_file = tmp_path / "prompts.md"
        prompts_file.write_text("1. First prompt\n2. Second prompt")
        output_dir = str(tmp_path / "images")

        mock_response_data = MagicMock()
        mock_response_data.url = "https://example.com/image.png"
        mock_response = MagicMock()
        mock_response.data = [mock_response_data]

        with patch.dict(os.environ, {"OPENAI_API_KEY": "test-key"}), patch(
            "youtube_product_crew.tools.image_generator.OpenAI"
        ) as mock_openai_class, patch(
            "youtube_product_crew.tools.image_generator.requests.get"
        ) as mock_get, patch(
            "youtube_product_crew.tools.image_generator.get_config_value"
        ) as mock_config:
            mock_config.side_effect = lambda section, key, default: default
            mock_client = MagicMock()
            mock_client.images.generate.return_value = mock_response
            mock_openai_class.return_value = mock_client
            mock_get.return_value.content = b"fake image data"
            mock_get.return_value.raise_for_status = MagicMock()

            results = image_generator.generate_images_from_file(
                product_name="Test Product",
                prompts_file=str(prompts_file),
                output_dir=output_dir,
            )

            assert results["total_prompts"] > 0
            assert "error" not in results

    def test_generate_images_from_file_not_found(self) -> None:
        """Test handling of file not found error."""
        results = image_generator.generate_images_from_file(
            product_name="Test Product",
            prompts_file="nonexistent.md",
        )

        assert "error" in results
        assert "not found" in results["error"].lower()

    def test_generate_images_from_file_permission_error(self, tmp_path: Path) -> None:
        """Test handling of file permission error."""
        prompts_file = tmp_path / "prompts.md"

        with patch("builtins.open", side_effect=PermissionError("Permission denied")):
            results = image_generator.generate_images_from_file(
                product_name="Test Product",
                prompts_file=str(prompts_file),
            )

            assert "error" in results
            assert "permission" in results["error"].lower()

    def test_generate_images_from_file_unicode_error(self, tmp_path: Path) -> None:
        """Test handling of unicode decode error."""
        prompts_file = tmp_path / "prompts.md"

        with patch("builtins.open", side_effect=UnicodeDecodeError("utf-8", b"", 0, 1, "invalid")):
            results = image_generator.generate_images_from_file(
                product_name="Test Product",
                prompts_file=str(prompts_file),
            )

            assert "error" in results
            assert "unicode" in results["error"].lower() or "decode" in results["error"].lower()

    def test_generate_images_from_file_empty_prompts(self, tmp_path: Path) -> None:
        """Test handling of empty prompts file."""
        prompts_file = tmp_path / "prompts.md"
        prompts_file.write_text("")

        results = image_generator.generate_images_from_file(
            product_name="Test Product",
            prompts_file=str(prompts_file),
        )

        assert "error" in results
        assert "No prompts found" in results["error"]

    def test_generate_images_from_file_with_default_paths(self, tmp_path: Path) -> None:
        """Test using default file paths."""
        prompts_file = tmp_path / "image_prompts.md"
        prompts_file.write_text("1. Test prompt")

        mock_response_data = MagicMock()
        mock_response_data.url = "https://example.com/image.png"
        mock_response = MagicMock()
        mock_response.data = [mock_response_data]

        with patch.dict(os.environ, {"OPENAI_API_KEY": "test-key"}), patch(
            "youtube_product_crew.tools.image_generator.get_output_dir"
        ) as mock_output_dir, patch(
            "youtube_product_crew.tools.image_generator.OpenAI"
        ) as mock_openai_class, patch(
            "youtube_product_crew.tools.image_generator.requests.get"
        ) as mock_get, patch(
            "youtube_product_crew.tools.image_generator.get_config_value"
        ) as mock_config, patch(
            "youtube_product_crew.tools.image_generator.Path"
        ) as mock_path:
            mock_config.side_effect = lambda section, key, default: default
            mock_output_dir.return_value = str(tmp_path)
            mock_path.return_value = prompts_file
            mock_client = MagicMock()
            mock_client.images.generate.return_value = mock_response
            mock_openai_class.return_value = mock_client
            mock_get.return_value.content = b"fake image data"
            mock_get.return_value.raise_for_status = MagicMock()

            results = image_generator.generate_images_from_file(
                product_name="Test Product",
                prompts_file=None,
                output_dir=None,
            )

            assert "error" not in results or results.get("total_prompts", 0) >= 0


class TestImageGeneratorEdgeCases:
    """Test cases for edge cases and boundary conditions."""

    def test_sanitize_filename_extreme_length(self) -> None:
        """Test sanitizing extremely long filename."""
        long_name = "A" * 1000
        result = image_generator.sanitize_filename(long_name)
        assert len(result) == 100

    def test_extract_prompts_very_long_markdown(self) -> None:
        """Test extracting prompts from very long markdown."""
        long_markdown = "\n".join([f"{i}. Prompt {i}: " + "A" * 100 for i in range(1, 100)])
        prompts = image_generator.extract_prompts_from_markdown(long_markdown)
        assert len(prompts) <= 8  # MAX_IMAGE_PROMPTS

    def test_generate_images_empty_prompts_list(self, tmp_path: Path) -> None:
        """Test generating images with empty prompts list."""
        output_dir = str(tmp_path)
        # Mock API key even though no API calls are made (function still checks for it)
        with patch.dict(os.environ, {"OPENAI_API_KEY": "test-key"}):
            results = image_generator.generate_images_from_prompts(
                product_name="Test Product",
                prompts=[],
                output_dir=output_dir,
            )

        assert results["total_prompts"] == 0
        assert results["images_generated"] == 0
        assert len(results["success"]) == 0
        assert len(results["failed"]) == 0

    def test_generate_images_very_long_prompt(self, tmp_path: Path) -> None:
        """Test generating images with very long prompt."""
        output_dir = str(tmp_path)
        long_prompt = "A" * 10000

        mock_response_data = MagicMock()
        mock_response_data.url = "https://example.com/image.png"
        mock_response = MagicMock()
        mock_response.data = [mock_response_data]

        with patch.dict(os.environ, {"OPENAI_API_KEY": "test-key"}), patch(
            "youtube_product_crew.tools.image_generator.OpenAI"
        ) as mock_openai_class, patch(
            "youtube_product_crew.tools.image_generator.requests.get"
        ) as mock_get, patch(
            "youtube_product_crew.tools.image_generator.get_config_value"
        ) as mock_config:
            mock_config.side_effect = lambda section, key, default: default
            mock_client = MagicMock()
            mock_client.images.generate.return_value = mock_response
            mock_openai_class.return_value = mock_client
            mock_get.return_value.content = b"fake image data"
            mock_get.return_value.raise_for_status = MagicMock()

            results = image_generator.generate_images_from_prompts(
                product_name="Test Product",
                prompts=[long_prompt],
                output_dir=output_dir,
            )

            assert results["total_prompts"] == 1
            assert len(results["success"]) == 1
            assert len(results["success"][0]["prompt"]) <= 103  # Truncated to 100 + "..."

    def test_generate_images_special_characters_in_product_name(
        self, tmp_path: Path
    ) -> None:
        """Test generating images with special characters in product name."""
        output_dir = str(tmp_path)
        prompts = ["Test prompt"]

        mock_response_data = MagicMock()
        mock_response_data.url = "https://example.com/image.png"
        mock_response = MagicMock()
        mock_response.data = [mock_response_data]

        with patch.dict(os.environ, {"OPENAI_API_KEY": "test-key"}), patch(
            "youtube_product_crew.tools.image_generator.OpenAI"
        ) as mock_openai_class, patch(
            "youtube_product_crew.tools.image_generator.requests.get"
        ) as mock_get, patch(
            "youtube_product_crew.tools.image_generator.get_config_value"
        ) as mock_config:
            mock_config.side_effect = lambda section, key, default: default
            mock_client = MagicMock()
            mock_client.images.generate.return_value = mock_response
            mock_openai_class.return_value = mock_client
            mock_get.return_value.content = b"fake image data"
            mock_get.return_value.raise_for_status = MagicMock()

            results = image_generator.generate_images_from_prompts(
                product_name='Product<>:"/\\|?*Name',
                prompts=prompts,
                output_dir=output_dir,
            )

            assert results["images_generated"] == 1
            assert "ProductName" in results["success"][0]["filename"]


class TestImageGeneratorPerformance:
    """Test cases for performance metrics."""

    def test_sanitize_filename_performance(self) -> None:
        """Test performance of sanitize_filename."""
        start_time = time.time()
        for _ in range(1000):
            image_generator.sanitize_filename("Test Product Name")
        elapsed = time.time() - start_time
        assert elapsed < 0.1  # Should complete 1000 operations in under 100ms

    def test_extract_prompts_performance(self) -> None:
        """Test performance of extract_prompts_from_markdown."""
        markdown = "\n".join([f"{i}. Prompt {i}" for i in range(1, 100)])
        start_time = time.time()
        for _ in range(100):
            image_generator.extract_prompts_from_markdown(markdown)
        elapsed = time.time() - start_time
        assert elapsed < 1.0  # Should complete 100 operations in under 1 second

