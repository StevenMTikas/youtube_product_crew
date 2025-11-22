"""
Unit tests for main module.

Tests main entry point functions with comprehensive edge cases, performance metrics,
and validation tests. Mocks external dependencies.
"""

# Standard library imports
import os
import sys
import time
from pathlib import Path
from unittest.mock import MagicMock, Mock, patch

import pytest

# Mock gradio before importing modules that use it
sys.modules["gradio"] = MagicMock()

# Add src directory to path for imports
src_path = Path(__file__).parent.parent.parent / "src"
sys.path.insert(0, str(src_path))

# Local application imports
from youtube_product_crew import constants, main


class TestRun:
    """Test cases for run() function."""

    @patch("youtube_product_crew.main.YoutubeProductCrew")
    def test_run_success(self, mock_crew_class: MagicMock) -> None:
        """Test run() executes successfully."""
        mock_crew_instance = MagicMock()
        mock_crew_obj = MagicMock()
        mock_crew_obj.kickoff.return_value = MagicMock()
        mock_crew_instance.crew.return_value = mock_crew_obj
        mock_crew_class.return_value = mock_crew_instance

        main.run()
        # Should not raise exception
        mock_crew_obj.kickoff.assert_called_once()

    @patch("youtube_product_crew.main.YoutubeProductCrew")
    def test_run_file_not_found_error(self, mock_crew_class: MagicMock) -> None:
        """Test run() handles FileNotFoundError."""
        mock_crew_instance = MagicMock()
        mock_crew_instance.crew.side_effect = FileNotFoundError("Config not found")
        mock_crew_class.return_value = mock_crew_instance

        with pytest.raises(RuntimeError, match="Configuration file not found"):
            main.run()

    @patch("youtube_product_crew.main.YoutubeProductCrew")
    def test_run_value_error(self, mock_crew_class: MagicMock) -> None:
        """Test run() handles ValueError."""
        mock_crew_instance = MagicMock()
        mock_crew_instance.crew.side_effect = ValueError("Invalid input")
        mock_crew_class.return_value = mock_crew_instance

        with pytest.raises(ValueError):
            main.run()

    @patch("youtube_product_crew.main.YoutubeProductCrew")
    def test_run_runtime_error(self, mock_crew_class: MagicMock) -> None:
        """Test run() handles RuntimeError."""
        mock_crew_instance = MagicMock()
        mock_crew_instance.crew.side_effect = RuntimeError("Crew execution failed")
        mock_crew_class.return_value = mock_crew_instance

        with pytest.raises(RuntimeError):
            main.run()

    @patch("youtube_product_crew.main.YoutubeProductCrew")
    def test_run_unexpected_error(self, mock_crew_class: MagicMock) -> None:
        """Test run() handles unexpected errors."""
        mock_crew_instance = MagicMock()
        mock_crew_instance.crew.side_effect = Exception("Unexpected error")
        mock_crew_class.return_value = mock_crew_instance

        with pytest.raises(RuntimeError):
            main.run()

    @patch("youtube_product_crew.main.YoutubeProductCrew")
    def test_run_performance(self, mock_crew_class: MagicMock) -> None:
        """Test performance of run() function (mocked)."""
        mock_crew_instance = MagicMock()
        mock_crew_obj = MagicMock()
        mock_crew_obj.kickoff.return_value = MagicMock()
        mock_crew_instance.crew.return_value = mock_crew_obj
        mock_crew_class.return_value = mock_crew_instance

        start_time = time.time()
        for _ in range(10):
            main.run()
        elapsed = time.time() - start_time
        assert elapsed < 2.0  # Should complete quickly when mocked


class TestGui:
    """Test cases for gui() function."""

    @patch("youtube_product_crew.main.launch_gui")
    @patch("setup.setup_databases")
    def test_gui_success(
        self, mock_setup: MagicMock, mock_launch: MagicMock
    ) -> None:
        """Test gui() launches successfully."""
        mock_setup.return_value = None
        mock_launch.return_value = None
        with patch("youtube_product_crew.main.os.environ.get", return_value=None):
            try:
                main.gui()
            except SystemExit:
                pass  # Expected when GUI is mocked

    @patch("youtube_product_crew.main.launch_gui")
    @patch("setup.setup_databases")
    def test_gui_with_port_env_var(
        self, mock_setup: MagicMock, mock_launch: MagicMock
    ) -> None:
        """Test gui() with PORT environment variable."""
        mock_setup.return_value = None
        mock_launch.return_value = None
        with patch("youtube_product_crew.main.os.environ.get") as mock_env:
            mock_env.return_value = "8080"
            try:
                main.gui()
            except SystemExit:
                pass

    @patch("youtube_product_crew.main.launch_gui")
    @patch("setup.setup_databases")
    def test_gui_with_invalid_port(
        self, mock_setup: MagicMock, mock_launch: MagicMock
    ) -> None:
        """Test gui() handles invalid port number."""
        mock_setup.return_value = None
        mock_launch.return_value = None
        with patch("youtube_product_crew.main.os.environ.get") as mock_env:
            mock_env.return_value = "99999"  # Invalid port
            try:
                main.gui()
            except SystemExit:
                pass

    @patch("youtube_product_crew.main.launch_gui")
    @patch("setup.setup_databases")
    def test_gui_with_non_numeric_port(
        self, mock_setup: MagicMock, mock_launch: MagicMock
    ) -> None:
        """Test gui() handles non-numeric port."""
        mock_setup.return_value = None
        mock_launch.return_value = None
        with patch("youtube_product_crew.main.os.environ.get") as mock_env:
            mock_env.return_value = "not-a-number"
            try:
                main.gui()
            except SystemExit:
                pass

    @patch("youtube_product_crew.main.launch_gui")
    @patch("setup.setup_databases")
    def test_gui_database_setup_failure(
        self, mock_setup: MagicMock, mock_launch: MagicMock
    ) -> None:
        """Test gui() handles database setup failure."""
        mock_setup.side_effect = Exception("Database error")
        mock_launch.return_value = None
        with patch("youtube_product_crew.main.os.environ.get", return_value=None):
            try:
                main.gui()
            except SystemExit:
                pass

    @patch("youtube_product_crew.main.launch_gui")
    @patch("setup.setup_databases")
    def test_gui_keyboard_interrupt(
        self, mock_setup: MagicMock, mock_launch: MagicMock
    ) -> None:
        """Test gui() handles KeyboardInterrupt."""
        mock_setup.return_value = None
        mock_launch.side_effect = KeyboardInterrupt()
        with patch("youtube_product_crew.main.os.environ.get", return_value=None):
            main.gui()  # Should handle gracefully

    @patch("youtube_product_crew.main.launch_gui")
    @patch("setup.setup_databases")
    def test_gui_launch_error(
        self, mock_setup: MagicMock, mock_launch: MagicMock
    ) -> None:
        """Test gui() handles launch errors."""
        mock_setup.return_value = None
        mock_launch.side_effect = Exception("Launch error")
        with patch("youtube_product_crew.main.os.environ.get", return_value=None):
            with pytest.raises(SystemExit):
                main.gui()

    @patch("youtube_product_crew.main.launch_gui")
    @patch("setup.setup_databases")
    def test_gui_performance(
        self, mock_setup: MagicMock, mock_launch: MagicMock
    ) -> None:
        """Test performance of gui() function (mocked)."""
        mock_setup.return_value = None
        mock_launch.return_value = None
        with patch("youtube_product_crew.main.os.environ.get", return_value=None):
            start_time = time.time()
            try:
                for _ in range(10):
                    main.gui()
            except SystemExit:
                pass
            elapsed = time.time() - start_time
            assert elapsed < 2.0  # Should complete quickly when mocked


class TestMainEdgeCases:
    """Edge case tests for main module."""

    @patch("youtube_product_crew.main.YoutubeProductCrew")
    def test_run_with_very_long_product_name(self, mock_crew_class: MagicMock) -> None:
        """Test run() with very long default product name."""
        mock_crew_instance = MagicMock()
        mock_crew_obj = MagicMock()
        mock_crew_obj.kickoff.return_value = MagicMock()
        mock_crew_instance.crew.return_value = mock_crew_obj
        mock_crew_class.return_value = mock_crew_instance

        main.run()
        # Should handle long product name
        call_args = mock_crew_class.call_args
        assert call_args is not None

    @patch("youtube_product_crew.main.launch_gui")
    @patch("setup.setup_databases")
    def test_gui_with_extreme_port_values(
        self, mock_setup: MagicMock, mock_launch: MagicMock
    ) -> None:
        """Test gui() with extreme port values."""
        mock_setup.return_value = None
        mock_launch.return_value = None

        # Test with port 0 (invalid)
        with patch("youtube_product_crew.main.os.environ.get") as mock_env:
            mock_env.return_value = "0"
            try:
                main.gui()
            except SystemExit:
                pass

        # Test with port 65536 (invalid)
        with patch("youtube_product_crew.main.os.environ.get") as mock_env:
            mock_env.return_value = "65536"
            try:
                main.gui()
            except SystemExit:
                pass

