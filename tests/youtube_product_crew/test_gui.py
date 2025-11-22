"""
Unit tests for gui module.

Tests GUI creation and launch functions with comprehensive edge cases, performance metrics,
and validation tests. Mocks Gradio components and environment variables.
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
from youtube_product_crew import gui


class TestCreateGradioInterface:
    """Test cases for create_gradio_interface() function."""

    @patch("youtube_product_crew.gui.gr")
    def test_create_gradio_interface_creates_blocks(self, mock_gr) -> None:
        """Test that create_gradio_interface creates a Gradio Blocks interface."""
        mock_interface = MagicMock()
        mock_gr.Blocks.return_value.__enter__.return_value = mock_interface

        result = gui.create_gradio_interface()

        # Should return the interface
        assert result is not None
        mock_gr.Blocks.assert_called_once()

    @patch("youtube_product_crew.gui.gr")
    def test_create_gradio_interface_performance(self, mock_gr) -> None:
        """Test performance of create_gradio_interface."""
        mock_interface = MagicMock()
        mock_gr.Blocks.return_value.__enter__.return_value = mock_interface

        start_time = time.time()
        for _ in range(10):
            gui.create_gradio_interface()
        elapsed = time.time() - start_time

        # Interface creation should be reasonably fast
        assert elapsed < 5.0  # Should complete in under 5 seconds for 10 iterations

    @patch("youtube_product_crew.gui.gr")
    def test_create_gradio_interface_with_exception(self, mock_gr) -> None:
        """Test create_gradio_interface with exception during creation."""
        mock_gr.Blocks.side_effect = Exception("Gradio error")

        with pytest.raises(Exception):
            gui.create_gradio_interface()


class TestLaunchGui:
    """Test cases for launch_gui() function."""

    @patch("youtube_product_crew.gui.create_gradio_interface")
    @patch("youtube_product_crew.gui.os.environ")
    def test_launch_gui_with_default_port(
        self, mock_environ, mock_create_interface
    ) -> None:
        """Test launching GUI with default port."""
        mock_interface = MagicMock()
        mock_create_interface.return_value = mock_interface
        # Mock get to return default when key not found (simulating missing env var)
        def mock_get(key, default=None):
            if key == "PORT":
                return default  # Return default (7860) when PORT not in env
            return default
        mock_environ.get.side_effect = mock_get

        gui.launch_gui(share=False, server_name="127.0.0.1", server_port=None)

        mock_interface.launch.assert_called_once()
        call_kwargs = mock_interface.launch.call_args[1]
        assert call_kwargs["share"] is False
        assert call_kwargs["server_name"] == "127.0.0.1"
        assert call_kwargs["server_port"] == 7860  # DEFAULT_PORT

    @patch("youtube_product_crew.gui.create_gradio_interface")
    @patch("youtube_product_crew.gui.os.environ")
    def test_launch_gui_with_env_port(
        self, mock_environ, mock_create_interface
    ) -> None:
        """Test launching GUI with PORT environment variable."""
        mock_interface = MagicMock()
        mock_create_interface.return_value = mock_interface
        mock_environ.get.return_value = "8080"  # PORT env var

        gui.launch_gui(share=False, server_name="127.0.0.1", server_port=None)

        call_kwargs = mock_interface.launch.call_args[1]
        assert call_kwargs["server_port"] == 8080

    @patch("youtube_product_crew.gui.create_gradio_interface")
    def test_launch_gui_with_custom_port(self, mock_create_interface) -> None:
        """Test launching GUI with custom port."""
        mock_interface = MagicMock()
        mock_create_interface.return_value = mock_interface

        gui.launch_gui(share=False, server_name="127.0.0.1", server_port=9000)

        call_kwargs = mock_interface.launch.call_args[1]
        assert call_kwargs["server_port"] == 9000

    @patch("youtube_product_crew.gui.create_gradio_interface")
    def test_launch_gui_with_share_enabled(self, mock_create_interface) -> None:
        """Test launching GUI with share enabled."""
        mock_interface = MagicMock()
        mock_create_interface.return_value = mock_interface

        gui.launch_gui(share=True, server_name="127.0.0.1", server_port=7860)

        call_kwargs = mock_interface.launch.call_args[1]
        assert call_kwargs["share"] is True

    @patch("youtube_product_crew.gui.create_gradio_interface")
    def test_launch_gui_with_external_host(self, mock_create_interface) -> None:
        """Test launching GUI with external host."""
        mock_interface = MagicMock()
        mock_create_interface.return_value = mock_interface

        gui.launch_gui(share=False, server_name="0.0.0.0", server_port=7860)

        call_kwargs = mock_interface.launch.call_args[1]
        assert call_kwargs["server_name"] == "0.0.0.0"

    @patch("youtube_product_crew.gui.create_gradio_interface")
    def test_launch_gui_with_port_already_in_use(self, mock_create_interface) -> None:
        """Test launching GUI when port is already in use."""
        mock_interface = MagicMock()
        mock_create_interface.return_value = mock_interface
        mock_interface.launch.side_effect = OSError("Address already in use")

        with pytest.raises(OSError) as exc_info:
            gui.launch_gui(share=False, server_name="127.0.0.1", server_port=7860)

        assert "already in use" in str(exc_info.value).lower()

    @patch("youtube_product_crew.gui.create_gradio_interface")
    def test_launch_gui_with_permission_denied(self, mock_create_interface) -> None:
        """Test launching GUI with permission denied error."""
        mock_interface = MagicMock()
        mock_create_interface.return_value = mock_interface
        mock_interface.launch.side_effect = OSError("Permission denied")

        with pytest.raises(PermissionError):
            gui.launch_gui(share=False, server_name="127.0.0.1", server_port=7860)

    @patch("youtube_product_crew.gui.create_gradio_interface")
    def test_launch_gui_with_invalid_configuration(self, mock_create_interface) -> None:
        """Test launching GUI with invalid server configuration."""
        mock_interface = MagicMock()
        mock_create_interface.return_value = mock_interface
        mock_interface.launch.side_effect = ValueError("Invalid configuration")

        with pytest.raises(ValueError) as exc_info:
            gui.launch_gui(share=False, server_name="127.0.0.1", server_port=7860)

        assert "Invalid server configuration" in str(exc_info.value)

    @patch("youtube_product_crew.gui.create_gradio_interface")
    def test_launch_gui_with_unexpected_error(self, mock_create_interface) -> None:
        """Test launching GUI with unexpected error."""
        mock_interface = MagicMock()
        mock_create_interface.return_value = mock_interface
        mock_interface.launch.side_effect = Exception("Unexpected error")

        with pytest.raises(RuntimeError) as exc_info:
            gui.launch_gui(share=False, server_name="127.0.0.1", server_port=7860)

        assert "Unexpected error launching GUI" in str(exc_info.value)

    @patch("youtube_product_crew.gui.create_gradio_interface")
    @patch("youtube_product_crew.gui.os.environ")
    def test_launch_gui_with_invalid_env_port(
        self, mock_environ, mock_create_interface
    ) -> None:
        """Test launching GUI with invalid PORT environment variable."""
        mock_interface = MagicMock()
        mock_create_interface.return_value = mock_interface
        mock_environ.get.return_value = "not_a_number"  # Invalid PORT

        # Should raise ValueError when converting to int
        with pytest.raises((ValueError, TypeError)):
            gui.launch_gui(share=False, server_name="127.0.0.1", server_port=None)

    @patch("youtube_product_crew.gui.create_gradio_interface")
    def test_launch_gui_performance(self, mock_create_interface) -> None:
        """Test performance of launch_gui (without actually launching)."""
        mock_interface = MagicMock()
        mock_create_interface.return_value = mock_interface

        start_time = time.time()
        for _ in range(10):
            gui.launch_gui(share=False, server_name="127.0.0.1", server_port=7860)
        elapsed = time.time() - start_time

        # Should be fast (just setting up, not actually launching)
        assert elapsed < 1.0  # Should complete in under 1 second for 10 iterations

    @patch("youtube_product_crew.gui.create_gradio_interface")
    @patch("youtube_product_crew.gui.os.environ")
    def test_launch_gui_with_zero_port(
        self, mock_environ, mock_create_interface
    ) -> None:
        """Test launching GUI with zero port (edge case)."""
        mock_interface = MagicMock()
        mock_create_interface.return_value = mock_interface
        mock_environ.get.return_value = "0"  # Zero port

        gui.launch_gui(share=False, server_name="127.0.0.1", server_port=None)

        call_kwargs = mock_interface.launch.call_args[1]
        assert call_kwargs["server_port"] == 0

    @patch("youtube_product_crew.gui.create_gradio_interface")
    @patch("youtube_product_crew.gui.os.environ")
    def test_launch_gui_with_negative_port(
        self, mock_environ, mock_create_interface
    ) -> None:
        """Test launching GUI with negative port (edge case)."""
        mock_interface = MagicMock()
        mock_create_interface.return_value = mock_interface
        mock_environ.get.return_value = "-1"  # Negative port

        gui.launch_gui(share=False, server_name="127.0.0.1", server_port=None)

        call_kwargs = mock_interface.launch.call_args[1]
        assert call_kwargs["server_port"] == -1

