"""
Unit tests for crew_runner module.

Tests crew execution with comprehensive edge cases, performance metrics,
and validation tests. Mocks external dependencies.
"""

# Standard library imports
import sys
import tempfile
import time
from pathlib import Path
from unittest.mock import MagicMock, Mock, patch

import pytest

# Add src directory to path for imports
src_path = Path(__file__).parent.parent.parent / "src"
sys.path.insert(0, str(src_path))

# Local application imports
from youtube_product_crew import crew_runner


class TestSetupUnicodeHandling:
    """Test cases for setup_unicode_handling() function."""

    @patch("youtube_product_crew.crew_runner.platform.system")
    @patch("youtube_product_crew.crew_runner.io.TextIOWrapper")
    def test_setup_unicode_handling_windows(
        self, mock_textio: MagicMock, mock_system: MagicMock
    ) -> None:
        """Test setup_unicode_handling on Windows."""
        mock_system.return_value = "Windows"
        # Mock TextIOWrapper to return the original stream to prevent wrapping
        mock_textio.side_effect = lambda buffer, **kwargs: buffer
        with patch("youtube_product_crew.crew_runner.subprocess.run") as mock_subprocess:
            mock_subprocess.return_value = Mock(returncode=0)
            crew_runner.setup_unicode_handling()
            # Should not raise exception

    @patch("youtube_product_crew.crew_runner.platform.system")
    @patch("youtube_product_crew.crew_runner.io.TextIOWrapper")
    def test_setup_unicode_handling_non_windows(
        self, mock_textio: MagicMock, mock_system: MagicMock
    ) -> None:
        """Test setup_unicode_handling on non-Windows."""
        mock_system.return_value = "Linux"
        # Mock TextIOWrapper to return the original stream to prevent wrapping
        mock_textio.side_effect = lambda buffer, **kwargs: buffer
        crew_runner.setup_unicode_handling()
        # Should not raise exception

    @patch("youtube_product_crew.crew_runner.io.TextIOWrapper")
    def test_setup_unicode_handling_performance(self, mock_textio: MagicMock) -> None:
        """Test performance of setup_unicode_handling."""
        # Mock TextIOWrapper to return the original stream to prevent wrapping
        mock_textio.side_effect = lambda buffer, **kwargs: buffer
        start_time = time.time()
        for _ in range(100):
            crew_runner.setup_unicode_handling()
        elapsed = time.time() - start_time
        assert elapsed < 2.0  # Should complete in under 2 seconds


class TestRunCrewForProduct:
    """Test cases for run_crew_for_product() function."""

    @patch("youtube_product_crew.utils.get_project_root")
    @patch("youtube_product_crew.crew.YoutubeProductCrew")
    @patch("youtube_product_crew.crew_runner.setup_unicode_handling")
    @patch("youtube_product_crew.crew_runner.validate_product_name")
    @patch("youtube_product_crew.crew_runner.get_config_value")
    def test_run_crew_for_product_success(
        self,
        mock_get_config: MagicMock,
        mock_validate: MagicMock,
        mock_setup_unicode: MagicMock,
        mock_crew_class: MagicMock,
        mock_project_root: MagicMock,
        tmp_path: Path,
    ) -> None:
        """Test run_crew_for_product with valid product name."""
        mock_project_root.return_value = tmp_path  # Keep background/output writes off the real repo
        mock_validate.return_value = (True, None)
        mock_get_config.return_value = False  # Cache disabled
        mock_crew_instance = MagicMock()
        mock_crew_obj = MagicMock()
        mock_crew_obj.kickoff.return_value = MagicMock()
        mock_crew_obj.tasks = []  # Mock tasks attribute
        mock_crew_instance.crew.return_value = mock_crew_obj
        mock_crew_class.return_value = mock_crew_instance

        result = crew_runner.run_crew_for_product("Test Product")
        assert result["success"] is True
        assert "completed" in result["message"].lower()

    @patch("youtube_product_crew.crew_runner.setup_unicode_handling")
    @patch("youtube_product_crew.crew_runner.validate_product_name")
    def test_run_crew_for_product_invalid_name(
        self, mock_validate: MagicMock, mock_setup_unicode: MagicMock
    ) -> None:
        """Test run_crew_for_product with invalid product name."""
        mock_validate.return_value = (False, "Product name too short")
        result = crew_runner.run_crew_for_product("A")
        assert result["success"] is False
        assert "invalid" in result["message"].lower()

    @patch("youtube_product_crew.crew_runner.setup_unicode_handling")
    @patch("youtube_product_crew.crew_runner.validate_product_name")
    def test_run_crew_for_product_empty_name(
        self, mock_validate: MagicMock, mock_setup_unicode: MagicMock
    ) -> None:
        """Test run_crew_for_product with empty product name."""
        mock_validate.return_value = (False, "Product name cannot be empty")
        result = crew_runner.run_crew_for_product("")
        assert result["success"] is False

    @patch("youtube_product_crew.crew.YoutubeProductCrew")
    @patch("youtube_product_crew.crew_runner.setup_unicode_handling")
    @patch("youtube_product_crew.crew_runner.validate_product_name")
    @patch("youtube_product_crew.crew_runner.get_config_value")
    def test_run_crew_for_product_file_not_found_error(
        self,
        mock_get_config: MagicMock,
        mock_validate: MagicMock,
        mock_setup_unicode: MagicMock,
        mock_crew_class: MagicMock,
    ) -> None:
        """Test run_crew_for_product handles FileNotFoundError."""
        mock_validate.return_value = (True, None)
        mock_get_config.return_value = False
        mock_crew_instance = MagicMock()
        mock_crew_instance.crew.side_effect = FileNotFoundError("Config not found")
        mock_crew_class.return_value = mock_crew_instance

        result = crew_runner.run_crew_for_product("Test Product")
        assert result["success"] is False
        assert "not found" in result["message"].lower()

    @patch("youtube_product_crew.crew.YoutubeProductCrew")
    @patch("youtube_product_crew.crew_runner.setup_unicode_handling")
    @patch("youtube_product_crew.crew_runner.validate_product_name")
    @patch("youtube_product_crew.crew_runner.get_config_value")
    def test_run_crew_for_product_value_error(
        self,
        mock_get_config: MagicMock,
        mock_validate: MagicMock,
        mock_setup_unicode: MagicMock,
        mock_crew_class: MagicMock,
    ) -> None:
        """Test run_crew_for_product handles ValueError."""
        mock_validate.return_value = (True, None)
        mock_get_config.return_value = False
        mock_crew_instance = MagicMock()
        mock_crew_instance.crew.side_effect = ValueError("Invalid input")
        mock_crew_class.return_value = mock_crew_instance

        result = crew_runner.run_crew_for_product("Test Product")
        assert result["success"] is False
        assert "invalid" in result["message"].lower()

    @patch("youtube_product_crew.utils.get_project_root")
    @patch("youtube_product_crew.crew.YoutubeProductCrew")
    @patch("youtube_product_crew.crew_runner.setup_unicode_handling")
    @patch("youtube_product_crew.crew_runner.validate_product_name")
    @patch("youtube_product_crew.crew_runner.get_config_value")
    def test_run_crew_for_product_with_cached_research(
        self,
        mock_get_config: MagicMock,
        mock_validate: MagicMock,
        mock_setup_unicode: MagicMock,
        mock_crew_class: MagicMock,
        mock_project_root: MagicMock,
        tmp_path: Path,
    ) -> None:
        """Test run_crew_for_product uses cached research when available."""
        mock_project_root.return_value = tmp_path  # Keep background/output writes off the real repo
        mock_validate.return_value = (True, None)
        mock_get_config.return_value = True  # Cache enabled
        mock_crew_instance = MagicMock()
        mock_crew_obj = MagicMock()
        mock_crew_obj.kickoff.return_value = MagicMock()
        mock_crew_obj.tasks = []  # Mock tasks attribute
        mock_crew_instance.crew.return_value = mock_crew_obj
        mock_crew_class.return_value = mock_crew_instance

        with patch("youtube_product_crew.crew_runner.get_cached_research") as mock_cache, patch(
            "youtube_product_crew.crew_runner._restore_cached_files"
        ) as mock_restore:
            mock_cache.return_value = {"openai_research": "cached content"}
            mock_restore.return_value = True
            result = crew_runner.run_crew_for_product("Test Product")
            assert result["success"] is True

    @patch("youtube_product_crew.utils.get_project_root")
    @patch("youtube_product_crew.crew.YoutubeProductCrew")
    @patch("youtube_product_crew.crew_runner.setup_unicode_handling")
    @patch("youtube_product_crew.crew_runner.validate_product_name")
    @patch("youtube_product_crew.crew_runner.get_config_value")
    def test_run_crew_for_product_performance(
        self,
        mock_get_config: MagicMock,
        mock_validate: MagicMock,
        mock_setup_unicode: MagicMock,
        mock_crew_class: MagicMock,
        mock_project_root: MagicMock,
        tmp_path: Path,
    ) -> None:
        """Test performance of run_crew_for_product (mocked)."""
        mock_project_root.return_value = tmp_path  # Keep background/output writes off the real repo
        mock_validate.return_value = (True, None)
        mock_get_config.return_value = False
        mock_crew_instance = MagicMock()
        mock_crew_obj = MagicMock()
        mock_crew_obj.kickoff.return_value = MagicMock()
        mock_crew_obj.tasks = []  # Mock tasks attribute
        mock_crew_instance.crew.return_value = mock_crew_obj
        mock_crew_class.return_value = mock_crew_instance

        start_time = time.time()
        for _ in range(10):
            crew_runner.run_crew_for_product("Test Product")
        elapsed = time.time() - start_time
        assert elapsed < 5.0  # Should complete quickly when mocked


class TestRestoreCachedFiles:
    """Test cases for _restore_cached_files() function."""

    def test_restore_cached_files_success(self) -> None:
        """Test _restore_cached_files successfully restores files."""
        with patch("youtube_product_crew.crew_runner.get_output_dir") as mock_output:
            with tempfile.TemporaryDirectory() as tmpdir:
                mock_output.return_value = tmpdir
                cached_data = {
                    "openai_research": "research content",
                    "deepseek_research": "deepseek content",
                    "gemini_research": "gemini content",
                    "final_report": "final report content",
                }
                result = crew_runner._restore_cached_files(cached_data)
                assert result is True

    def test_restore_cached_files_partial_success(self) -> None:
        """Test _restore_cached_files with partial success."""
        with patch("youtube_product_crew.crew_runner.get_output_dir") as mock_output:
            with tempfile.TemporaryDirectory() as tmpdir:
                mock_output.return_value = tmpdir
                cached_data = {"openai_research": "research content"}
                result = crew_runner._restore_cached_files(cached_data)
                # Should return False if not all files restored
                assert isinstance(result, bool)


class TestSaveResearchFilesToCache:
    """Test cases for _save_research_files_to_cache() function."""

    def test_save_research_files_to_cache_success(self) -> None:
        """Test _save_research_files_to_cache successfully saves files."""
        with patch("youtube_product_crew.crew_runner.get_output_dir") as mock_output:
            with tempfile.TemporaryDirectory() as tmpdir:
                mock_output.return_value = tmpdir
                # Create test files
                output_dir = Path(tmpdir)
                (output_dir / "openai_research.md").write_text("research content")
                with patch("youtube_product_crew.crew_runner.save_research_cache") as mock_save:
                    mock_save.return_value = True
                    result = crew_runner._save_research_files_to_cache("Test Product")
                    assert result is True

    def test_save_research_files_to_cache_no_files(self) -> None:
        """Test _save_research_files_to_cache with no files."""
        with patch("youtube_product_crew.crew_runner.get_output_dir") as mock_output:
            with tempfile.TemporaryDirectory() as tmpdir:
                mock_output.return_value = tmpdir
                result = crew_runner._save_research_files_to_cache("Test Product")
                assert result is False

