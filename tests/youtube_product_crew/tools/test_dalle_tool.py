"""
Unit tests for dalle_tool module.

Tests DALL-E image generator tool with comprehensive edge cases, performance metrics,
and validation tests. Mocks OpenAI API, file system, and image_generator dependencies.
"""

# Standard library imports
import sys
import time
from pathlib import Path
from typing import Any, Dict
from unittest.mock import MagicMock, mock_open, patch

import pytest

# Add src directory to path for imports
src_path = Path(__file__).parent.parent.parent.parent / "src"
sys.path.insert(0, str(src_path))

# Local application imports
from youtube_product_crew.tools import dalle_tool


class TestDalleImageGeneratorInput:
    """Test cases for DalleImageGeneratorInput schema."""

    def test_input_schema_with_all_fields(self) -> None:
        """Test input schema with all fields provided."""
        input_data = dalle_tool.DalleImageGeneratorInput(
            product_name="Test Product",
            prompts_file="test_prompts.md",
            output_dir="test_output",
            model="dall-e-3",
            size="1024x1024",
            quality="hd",
        )
        assert input_data.product_name == "Test Product"
        assert input_data.prompts_file == "test_prompts.md"
        assert input_data.output_dir == "test_output"
        assert input_data.model == "dall-e-3"
        assert input_data.size == "1024x1024"
        assert input_data.quality == "hd"

    def test_input_schema_with_required_only(self) -> None:
        """Test input schema with only required field."""
        input_data = dalle_tool.DalleImageGeneratorInput(product_name="Test Product")
        assert input_data.product_name == "Test Product"
        assert input_data.prompts_file is None
        assert input_data.output_dir is None

    def test_input_schema_with_defaults(self) -> None:
        """Test input schema uses default values."""
        input_data = dalle_tool.DalleImageGeneratorInput(product_name="Test Product")
        assert input_data.model == "dall-e-3"
        assert input_data.size == "1024x1024"
        assert input_data.quality == "standard"


class TestDalleImageGeneratorToolInit:
    """Test cases for DalleImageGeneratorTool initialization."""

    def test_tool_initialization(self) -> None:
        """Test tool initialization."""
        tool = dalle_tool.DalleImageGeneratorTool()
        assert tool.name == "DALL-E Image Generator"
        assert "Generates product images" in tool.description
        assert tool.args_schema == dalle_tool.DalleImageGeneratorInput


class TestDalleImageGeneratorToolRun:
    """Test cases for _run method."""

    def test_run_with_all_parameters(self) -> None:
        """Test _run with all parameters provided."""
        mock_results = {
            "success": [
                {"index": 1, "filename": "product_1.png", "prompt": "Test prompt 1"},
            ],
            "failed": [],
            "total_prompts": 1,
            "images_generated": 1,
        }

        with patch("youtube_product_crew.tools.dalle_tool.generate_images_from_file") as mock_gen:
            mock_gen.return_value = mock_results
            tool = dalle_tool.DalleImageGeneratorTool()
            result = tool._run(
                product_name="Test Product",
                prompts_file="test_prompts.md",
                output_dir="test_output",
                model="dall-e-3",
                size="1024x1024",
                quality="hd",
            )
            assert "DALL-E Image Generation Results" in result
            assert "Test Product" in result
            assert "product_1.png" in result
            mock_gen.assert_called_once_with(
                product_name="Test Product",
                prompts_file="test_prompts.md",
                output_dir="test_output",
                model="dall-e-3",
                size="1024x1024",
                quality="hd",
            )

    def test_run_with_defaults(self) -> None:
        """Test _run with default parameters."""
        mock_results = {
            "success": [],
            "failed": [],
            "total_prompts": 0,
            "images_generated": 0,
        }

        with patch("youtube_product_crew.tools.dalle_tool.generate_images_from_file") as mock_gen, patch(
            "youtube_product_crew.tools.dalle_tool.get_output_dir"
        ) as mock_output_dir:
            mock_output_dir.return_value = "output"
            mock_gen.return_value = mock_results
            tool = dalle_tool.DalleImageGeneratorTool()
            result = tool._run(product_name="Test Product")
            assert "DALL-E Image Generation Results" in result
            mock_gen.assert_called_once()

    def test_run_with_successful_generations(self) -> None:
        """Test _run with successful image generations."""
        mock_results = {
            "success": [
                {"index": 1, "filename": "product_1.png", "prompt": "Prompt 1"},
                {"index": 2, "filename": "product_2.png", "prompt": "Prompt 2"},
            ],
            "failed": [],
            "total_prompts": 2,
            "images_generated": 2,
        }

        with patch("youtube_product_crew.tools.dalle_tool.generate_images_from_file") as mock_gen:
            mock_gen.return_value = mock_results
            tool = dalle_tool.DalleImageGeneratorTool()
            result = tool._run(product_name="Test Product")
            assert "Images successfully generated: 2" in result
            assert "product_1.png" in result
            assert "product_2.png" in result
            assert "Prompt 1" in result
            assert "Prompt 2" in result
            assert "Failed generations: 0" in result

    def test_run_with_failed_generations(self) -> None:
        """Test _run with failed image generations."""
        mock_results = {
            "success": [],
            "failed": [
                {"index": 1, "prompt": "Prompt 1", "error": "API Error"},
                {"index": 2, "prompt": "Prompt 2", "error": "Timeout"},
            ],
            "total_prompts": 2,
            "images_generated": 0,
        }

        with patch("youtube_product_crew.tools.dalle_tool.generate_images_from_file") as mock_gen:
            mock_gen.return_value = mock_results
            tool = dalle_tool.DalleImageGeneratorTool()
            result = tool._run(product_name="Test Product")
            assert "Images successfully generated: 0" in result
            assert "Failed generations: 2" in result
            assert "API Error" in result
            assert "Timeout" in result
            assert "Prompt 1" in result
            assert "Prompt 2" in result

    def test_run_with_mixed_results(self) -> None:
        """Test _run with both successful and failed generations."""
        mock_results = {
            "success": [{"index": 1, "filename": "product_1.png", "prompt": "Prompt 1"}],
            "failed": [{"index": 2, "prompt": "Prompt 2", "error": "Error"}],
            "total_prompts": 2,
            "images_generated": 1,
        }

        with patch("youtube_product_crew.tools.dalle_tool.generate_images_from_file") as mock_gen:
            mock_gen.return_value = mock_results
            tool = dalle_tool.DalleImageGeneratorTool()
            result = tool._run(product_name="Test Product")
            assert "Images successfully generated: 1" in result
            assert "Failed generations: 1" in result
            assert "product_1.png" in result
            assert "Error" in result

    def test_run_with_error_in_results(self) -> None:
        """Test _run when results contain an error key."""
        mock_results = {"error": "Prompts file not found: test.md"}

        with patch("youtube_product_crew.tools.dalle_tool.generate_images_from_file") as mock_gen:
            mock_gen.return_value = mock_results
            tool = dalle_tool.DalleImageGeneratorTool()
            result = tool._run(product_name="Test Product")
            assert "❌ Error:" in result
            assert "Prompts file not found" in result

    def test_run_output_directory_in_result(self) -> None:
        """Test that output directory is included in result."""
        mock_results = {
            "success": [{"index": 1, "filename": "product_1.png", "prompt": "Prompt 1"}],
            "failed": [],
            "total_prompts": 1,
            "images_generated": 1,
        }

        with patch("youtube_product_crew.tools.dalle_tool.generate_images_from_file") as mock_gen:
            mock_gen.return_value = mock_results
            tool = dalle_tool.DalleImageGeneratorTool()
            result = tool._run(product_name="Test Product", output_dir="custom_output")
            assert "Images saved to: custom_output" in result


class TestDalleImageGeneratorToolEdgeCases:
    """Test cases for edge cases and boundary conditions."""

    def test_run_with_empty_success_list(self) -> None:
        """Test _run with empty success list."""
        mock_results = {
            "success": [],
            "failed": [],
            "total_prompts": 0,
            "images_generated": 0,
        }

        with patch("youtube_product_crew.tools.dalle_tool.generate_images_from_file") as mock_gen:
            mock_gen.return_value = mock_results
            tool = dalle_tool.DalleImageGeneratorTool()
            result = tool._run(product_name="Test Product")
            assert "Images successfully generated: 0" in result
            assert "Successfully Generated Images:" not in result

    def test_run_with_empty_failed_list(self) -> None:
        """Test _run with empty failed list."""
        mock_results = {
            "success": [{"index": 1, "filename": "product_1.png", "prompt": "Prompt 1"}],
            "failed": [],
            "total_prompts": 1,
            "images_generated": 1,
        }

        with patch("youtube_product_crew.tools.dalle_tool.generate_images_from_file") as mock_gen:
            mock_gen.return_value = mock_results
            tool = dalle_tool.DalleImageGeneratorTool()
            result = tool._run(product_name="Test Product")
            assert "Failed Generations:" not in result

    def test_run_with_very_long_product_name(self) -> None:
        """Test _run with very long product name."""
        long_name = "A" * 200
        mock_results = {
            "success": [],
            "failed": [],
            "total_prompts": 0,
            "images_generated": 0,
        }

        with patch("youtube_product_crew.tools.dalle_tool.generate_images_from_file") as mock_gen:
            mock_gen.return_value = mock_results
            tool = dalle_tool.DalleImageGeneratorTool()
            result = tool._run(product_name=long_name)
            assert long_name in result

    def test_run_with_many_successful_images(self) -> None:
        """Test _run with many successful image generations."""
        mock_results = {
            "success": [
                {"index": i, "filename": f"product_{i}.png", "prompt": f"Prompt {i}"}
                for i in range(1, 21)
            ],
            "failed": [],
            "total_prompts": 20,
            "images_generated": 20,
        }

        with patch("youtube_product_crew.tools.dalle_tool.generate_images_from_file") as mock_gen:
            mock_gen.return_value = mock_results
            tool = dalle_tool.DalleImageGeneratorTool()
            result = tool._run(product_name="Test Product")
            assert "Images successfully generated: 20" in result
            assert "product_1.png" in result
            assert "product_20.png" in result

    def test_run_with_many_failed_images(self) -> None:
        """Test _run with many failed image generations."""
        mock_results = {
            "success": [],
            "failed": [
                {"index": i, "prompt": f"Prompt {i}", "error": f"Error {i}"} for i in range(1, 21)
            ],
            "total_prompts": 20,
            "images_generated": 0,
        }

        with patch("youtube_product_crew.tools.dalle_tool.generate_images_from_file") as mock_gen:
            mock_gen.return_value = mock_results
            tool = dalle_tool.DalleImageGeneratorTool()
            result = tool._run(product_name="Test Product")
            assert "Failed generations: 20" in result
            assert "Error 1" in result
            assert "Error 20" in result

    def test_run_with_very_long_prompt(self) -> None:
        """Test _run with very long prompt text."""
        long_prompt = "A" * 500
        mock_results = {
            "success": [{"index": 1, "filename": "product_1.png", "prompt": long_prompt}],
            "failed": [],
            "total_prompts": 1,
            "images_generated": 1,
        }

        with patch("youtube_product_crew.tools.dalle_tool.generate_images_from_file") as mock_gen:
            mock_gen.return_value = mock_results
            tool = dalle_tool.DalleImageGeneratorTool()
            result = tool._run(product_name="Test Product")
            assert long_prompt in result

    def test_run_with_different_models(self) -> None:
        """Test _run with different DALL-E models."""
        models = ["dall-e-2", "dall-e-3"]
        for model in models:
            mock_results = {
                "success": [{"index": 1, "filename": "product_1.png", "prompt": "Prompt"}],
                "failed": [],
                "total_prompts": 1,
                "images_generated": 1,
            }

            with patch("youtube_product_crew.tools.dalle_tool.generate_images_from_file") as mock_gen, patch(
                "youtube_product_crew.tools.dalle_tool.get_output_dir"
            ) as mock_output_dir:
                # Mock get_output_dir to return predictable values
                mock_output_dir.side_effect = lambda subdir="": f"output/{subdir}" if subdir else "output"
                mock_gen.return_value = mock_results
                tool = dalle_tool.DalleImageGeneratorTool()
                result = tool._run(product_name="Test Product", model=model)
                assert "DALL-E Image Generation Results" in result
                # When prompts_file and output_dir are None, they get converted to default paths
                expected_prompts_file = str(Path("output") / "image_prompts.md")
                expected_output_dir = "output/images"
                mock_gen.assert_called_once_with(
                    product_name="Test Product",
                    prompts_file=expected_prompts_file,
                    output_dir=expected_output_dir,
                    model=model,
                    size="1024x1024",
                    quality="standard",
                )

    def test_run_with_different_sizes(self) -> None:
        """Test _run with different image sizes."""
        sizes = ["1024x1024", "1792x1024", "1024x1792"]
        for size in sizes:
            mock_results = {
                "success": [{"index": 1, "filename": "product_1.png", "prompt": "Prompt"}],
                "failed": [],
                "total_prompts": 1,
                "images_generated": 1,
            }

            with patch("youtube_product_crew.tools.dalle_tool.generate_images_from_file") as mock_gen:
                mock_gen.return_value = mock_results
                tool = dalle_tool.DalleImageGeneratorTool()
                tool._run(product_name="Test Product", size=size)
                call_args = mock_gen.call_args[1]
                assert call_args["size"] == size

    def test_run_with_different_qualities(self) -> None:
        """Test _run with different image qualities."""
        qualities = ["standard", "hd"]
        for quality in qualities:
            mock_results = {
                "success": [{"index": 1, "filename": "product_1.png", "prompt": "Prompt"}],
                "failed": [],
                "total_prompts": 1,
                "images_generated": 1,
            }

            with patch("youtube_product_crew.tools.dalle_tool.generate_images_from_file") as mock_gen:
                mock_gen.return_value = mock_results
                tool = dalle_tool.DalleImageGeneratorTool()
                tool._run(product_name="Test Product", quality=quality)
                call_args = mock_gen.call_args[1]
                assert call_args["quality"] == quality


class TestDalleImageGeneratorToolPerformance:
    """Test cases for performance metrics."""

    def test_run_performance(self) -> None:
        """Test performance of _run method."""
        mock_results = {
            "success": [{"index": 1, "filename": "product_1.png", "prompt": "Prompt 1"}],
            "failed": [],
            "total_prompts": 1,
            "images_generated": 1,
        }

        with patch("youtube_product_crew.tools.dalle_tool.generate_images_from_file") as mock_gen:
            mock_gen.return_value = mock_results
            tool = dalle_tool.DalleImageGeneratorTool()
            start_time = time.time()
            for _ in range(100):
                tool._run(product_name="Test Product")
            elapsed = time.time() - start_time
            assert elapsed < 1.0  # Should complete 100 runs in under 1 second

    def test_run_with_large_result_performance(self) -> None:
        """Test performance with large result string."""
        mock_results = {
            "success": [
                {
                    "index": i,
                    "filename": f"product_{i}.png",
                    "prompt": f"Prompt {i}: " + "A" * 200,
                }
                for i in range(1, 21)
            ],
            "failed": [],
            "total_prompts": 20,
            "images_generated": 20,
        }

        with patch("youtube_product_crew.tools.dalle_tool.generate_images_from_file") as mock_gen:
            mock_gen.return_value = mock_results
            tool = dalle_tool.DalleImageGeneratorTool()
            start_time = time.time()
            result = tool._run(product_name="Test Product")
            elapsed = time.time() - start_time
            assert elapsed < 0.1  # Should complete in under 100ms
            assert len(result) > 4000  # Result should include all content

