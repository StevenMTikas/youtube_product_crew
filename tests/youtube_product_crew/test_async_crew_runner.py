"""
Tests for async crew execution helpers.
"""

# Standard library imports
from pathlib import Path
from unittest.mock import AsyncMock, patch

# Third-party imports
import pytest

# Local application imports
from youtube_product_crew import async_crew_runner


class _StubTask:
    """Simple stub for CrewAI Task objects."""

    def __init__(self, name: str) -> None:
        self.name = name


@pytest.mark.asyncio
async def test_run_research_agents_parallel_returns_expected_map() -> None:
    """Ensure run_research_agents_parallel executes all research tasks."""

    async def fake_run_task_async(task, task_name, product_name, progress_tracker=None):
        """Mock _run_task_async to return deterministic output per task."""
        return task_name, f"{task_name} result for {product_name}"

    with patch("youtube_product_crew.crew.YoutubeProductCrew") as mock_crew, patch(
        "youtube_product_crew.async_crew_runner._run_task_async",
        side_effect=fake_run_task_async,
    ):
        crew_instance = mock_crew.return_value
        crew_instance.openai_research.return_value = _StubTask("openai_research")
        crew_instance.deepseek_research.return_value = _StubTask("deepseek_research")
        crew_instance.gemini_research.return_value = _StubTask("gemini_research")

        results, errors = await async_crew_runner.run_research_agents_parallel("Test Product")

        assert results == {
            "openai_research": "openai_research result for Test Product",
            "deepseek_research": "deepseek_research result for Test Product",
            "gemini_research": "gemini_research result for Test Product",
        }
        assert errors == []


@pytest.mark.asyncio
async def test_run_research_agents_parallel_reports_failed_task() -> None:
    """A failed research task should be reported in errors, not silently dropped."""

    async def fake_run_task_async(task, task_name, product_name, progress_tracker=None):
        """Fail the deepseek task while the others succeed."""
        if task_name == "deepseek_research":
            raise RuntimeError("deepseek API timeout")
        return task_name, f"{task_name} result for {product_name}"

    with patch("youtube_product_crew.crew.YoutubeProductCrew") as mock_crew, patch(
        "youtube_product_crew.async_crew_runner._run_task_async",
        side_effect=fake_run_task_async,
    ):
        crew_instance = mock_crew.return_value
        crew_instance.openai_research.return_value = _StubTask("openai_research")
        crew_instance.deepseek_research.return_value = _StubTask("deepseek_research")
        crew_instance.gemini_research.return_value = _StubTask("gemini_research")

        results, errors = await async_crew_runner.run_research_agents_parallel("Test Product")

        assert results == {
            "openai_research": "openai_research result for Test Product",
            "gemini_research": "gemini_research result for Test Product",
        }
        assert len(errors) == 1
        assert "deepseek_research" in errors[0]
        assert "deepseek API timeout" in errors[0]


@pytest.mark.asyncio
async def test_run_crew_hybrid_returns_compiled_files(tmp_path: Path) -> None:
    """Validate run_crew_hybrid orchestrates sources and returns compiled file paths."""
    research_results = {
        "openai_research": "OpenAI data",
        "deepseek_research": "DeepSeek data",
        "gemini_research": "Gemini data",
    }
    background_path = tmp_path / "background.md"
    background_path.write_text("Background content", encoding="utf-8")
    deliverable_path = tmp_path / "deliverable.md"
    deliverable_path.write_text("Deliverable content", encoding="utf-8")

    async def fake_run_task_async(task, task_name, product_name, progress_tracker=None):
        """Mock _run_task_async to return predictable content."""
        content_map = {
            "final_report": "Final report content",
            "script": "Script content",
            "keywords": "keyword1, keyword2",
            "title": "Awesome Title",
            "description": "Product description",
            "image_prompts": "Prompt list",
        }
        return task_name, content_map.get(task_name, f"{task_name} content")

    fake_images_result = {
        "success": [{"index": 1, "filename": "img1.png", "prompt": "Prompt 1"}],
        "failed": [],
        "total_prompts": 1,
        "images_generated": 1,
        "images_output_dir": str(tmp_path / "images"),
    }

    with patch("youtube_product_crew.crew.YoutubeProductCrew") as mock_crew, patch(
        "youtube_product_crew.async_crew_runner.run_research_agents_parallel",
        AsyncMock(return_value=(research_results, [])),
    ), patch(
        "youtube_product_crew.async_crew_runner._run_task_async", side_effect=fake_run_task_async
    ), patch(
        "youtube_product_crew.async_crew_runner.generate_images_from_prompts_async",
        AsyncMock(return_value=fake_images_result),
    ), patch(
        "youtube_product_crew.async_crew_runner.persist_background_sources"
    ) as mock_persist_bg, patch(
        "youtube_product_crew.async_crew_runner.persist_deliverable_sources"
    ) as mock_persist_deliverable, patch(
        "youtube_product_crew.async_crew_runner.extract_prompts_from_markdown",
        return_value=["prompt1", "prompt2"],
    ), patch(
        "youtube_product_crew.async_crew_runner.compile_background_file",
        return_value=background_path,
    ), patch(
        "youtube_product_crew.async_crew_runner.ensure_background_filename",
        side_effect=lambda product, path: path,
    ), patch(
        "youtube_product_crew.async_crew_runner.compile_deliverable_file",
        return_value=deliverable_path,
    ), patch(
        "youtube_product_crew.async_crew_runner.ensure_deliverable_filename",
        side_effect=lambda product, path: path,
    ), patch(
        "youtube_product_crew.async_crew_runner.cleanup_background_source_files"
    ), patch(
        "youtube_product_crew.async_crew_runner.cleanup_deliverable_source_files"
    ):
        mock_crew.return_value.openai_research.return_value = _StubTask("openai_research")
        result = await async_crew_runner.run_crew_hybrid("Samsung TV")

    assert result["success"] is True
    assert result["background_file"] == str(background_path)
    assert result["deliverable_file"] == str(deliverable_path)
    assert result["research_errors"] == []
    mock_persist_bg.assert_called_once()
    mock_persist_deliverable.assert_called_once()

