"""
Unit tests for gui_export_handlers module.

Tests export functionality handlers with comprehensive edge cases, performance metrics,
and validation tests. Mocks export manager functions.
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
from youtube_product_crew import gui_export_handlers


class TestExportUrlsJsonInterface:
    """Test cases for export_urls_json_interface() function."""

    @patch("youtube_product_crew.gui_export_handlers.export_urls_to_json")
    def test_export_urls_json_with_active_only(self, mock_export) -> None:
        """Test exporting URLs to JSON with active_only=True."""
        mock_export.return_value = "/path/to/export.json"

        result = gui_export_handlers.export_urls_json_interface(active_only=True)

        assert "✅" in result
        assert "exported to" in result.lower()
        mock_export.assert_called_once_with(active_only=True)

    @patch("youtube_product_crew.gui_export_handlers.export_urls_to_json")
    def test_export_urls_json_with_all_urls(self, mock_export) -> None:
        """Test exporting URLs to JSON with active_only=False."""
        mock_export.return_value = "/path/to/export.json"

        result = gui_export_handlers.export_urls_json_interface(active_only=False)

        assert "✅" in result
        mock_export.assert_called_once_with(active_only=False)

    @patch("youtube_product_crew.gui_export_handlers.export_urls_to_json")
    def test_export_urls_json_with_error(self, mock_export) -> None:
        """Test exporting URLs to JSON with error."""
        mock_export.side_effect = Exception("Export error")

        result = gui_export_handlers.export_urls_json_interface(active_only=True)

        assert "❌" in result
        assert "Failed to export" in result
        assert "Export error" in result

    @patch("youtube_product_crew.gui_export_handlers.export_urls_to_json")
    def test_export_urls_json_performance(self, mock_export) -> None:
        """Test performance of export_urls_json_interface."""
        mock_export.return_value = "/path/to/export.json"

        start_time = time.time()
        for _ in range(50):
            gui_export_handlers.export_urls_json_interface(active_only=True)
        elapsed = time.time() - start_time

        assert elapsed < 1.0  # Should complete in under 1 second


class TestExportUrlsCsvInterface:
    """Test cases for export_urls_csv_interface() function."""

    @patch("youtube_product_crew.gui_export_handlers.export_urls_to_csv")
    def test_export_urls_csv_with_active_only(self, mock_export) -> None:
        """Test exporting URLs to CSV with active_only=True."""
        mock_export.return_value = "/path/to/export.csv"

        result = gui_export_handlers.export_urls_csv_interface(active_only=True)

        assert "✅" in result
        assert "exported to" in result.lower()
        mock_export.assert_called_once_with(active_only=True)

    @patch("youtube_product_crew.gui_export_handlers.export_urls_to_csv")
    def test_export_urls_csv_with_all_urls(self, mock_export) -> None:
        """Test exporting URLs to CSV with active_only=False."""
        mock_export.return_value = "/path/to/export.csv"

        result = gui_export_handlers.export_urls_csv_interface(active_only=False)

        assert "✅" in result
        mock_export.assert_called_once_with(active_only=False)

    @patch("youtube_product_crew.gui_export_handlers.export_urls_to_csv")
    def test_export_urls_csv_with_error(self, mock_export) -> None:
        """Test exporting URLs to CSV with error."""
        mock_export.side_effect = Exception("Export error")

        result = gui_export_handlers.export_urls_csv_interface(active_only=True)

        assert "❌" in result
        assert "Failed to export" in result

    @patch("youtube_product_crew.gui_export_handlers.export_urls_to_csv")
    def test_export_urls_csv_performance(self, mock_export) -> None:
        """Test performance of export_urls_csv_interface."""
        mock_export.return_value = "/path/to/export.csv"

        start_time = time.time()
        for _ in range(50):
            gui_export_handlers.export_urls_csv_interface(active_only=True)
        elapsed = time.time() - start_time

        assert elapsed < 1.0  # Should complete in under 1 second


class TestExportAffiliateLinksJsonInterface:
    """Test cases for export_affiliate_links_json_interface() function."""

    @patch("youtube_product_crew.gui_export_handlers.export_affiliate_links_to_json")
    def test_export_affiliate_links_json_with_active_only(self, mock_export) -> None:
        """Test exporting affiliate links to JSON with active_only=True."""
        mock_export.return_value = "/path/to/export.json"

        result = gui_export_handlers.export_affiliate_links_json_interface(active_only=True)

        assert "✅" in result
        assert "exported to" in result.lower()
        mock_export.assert_called_once_with(active_only=True)

    @patch("youtube_product_crew.gui_export_handlers.export_affiliate_links_to_json")
    def test_export_affiliate_links_json_with_all_links(self, mock_export) -> None:
        """Test exporting affiliate links to JSON with active_only=False."""
        mock_export.return_value = "/path/to/export.json"

        result = gui_export_handlers.export_affiliate_links_json_interface(active_only=False)

        assert "✅" in result
        mock_export.assert_called_once_with(active_only=False)

    @patch("youtube_product_crew.gui_export_handlers.export_affiliate_links_to_json")
    def test_export_affiliate_links_json_with_error(self, mock_export) -> None:
        """Test exporting affiliate links to JSON with error."""
        mock_export.side_effect = Exception("Export error")

        result = gui_export_handlers.export_affiliate_links_json_interface(active_only=True)

        assert "❌" in result
        assert "Failed to export" in result

    @patch("youtube_product_crew.gui_export_handlers.export_affiliate_links_to_json")
    def test_export_affiliate_links_json_performance(self, mock_export) -> None:
        """Test performance of export_affiliate_links_json_interface."""
        mock_export.return_value = "/path/to/export.json"

        start_time = time.time()
        for _ in range(50):
            gui_export_handlers.export_affiliate_links_json_interface(active_only=True)
        elapsed = time.time() - start_time

        assert elapsed < 1.0  # Should complete in under 1 second


class TestExportAffiliateLinksCsvInterface:
    """Test cases for export_affiliate_links_csv_interface() function."""

    @patch("youtube_product_crew.gui_export_handlers.export_affiliate_links_to_csv")
    def test_export_affiliate_links_csv_with_active_only(self, mock_export) -> None:
        """Test exporting affiliate links to CSV with active_only=True."""
        mock_export.return_value = "/path/to/export.csv"

        result = gui_export_handlers.export_affiliate_links_csv_interface(active_only=True)

        assert "✅" in result
        assert "exported to" in result.lower()
        mock_export.assert_called_once_with(active_only=True)

    @patch("youtube_product_crew.gui_export_handlers.export_affiliate_links_to_csv")
    def test_export_affiliate_links_csv_with_all_links(self, mock_export) -> None:
        """Test exporting affiliate links to CSV with active_only=False."""
        mock_export.return_value = "/path/to/export.csv"

        result = gui_export_handlers.export_affiliate_links_csv_interface(active_only=False)

        assert "✅" in result
        mock_export.assert_called_once_with(active_only=False)

    @patch("youtube_product_crew.gui_export_handlers.export_affiliate_links_to_csv")
    def test_export_affiliate_links_csv_with_error(self, mock_export) -> None:
        """Test exporting affiliate links to CSV with error."""
        mock_export.side_effect = Exception("Export error")

        result = gui_export_handlers.export_affiliate_links_csv_interface(active_only=True)

        assert "❌" in result
        assert "Failed to export" in result

    @patch("youtube_product_crew.gui_export_handlers.export_affiliate_links_to_csv")
    def test_export_affiliate_links_csv_performance(self, mock_export) -> None:
        """Test performance of export_affiliate_links_csv_interface."""
        mock_export.return_value = "/path/to/export.csv"

        start_time = time.time()
        for _ in range(50):
            gui_export_handlers.export_affiliate_links_csv_interface(active_only=True)
        elapsed = time.time() - start_time

        assert elapsed < 1.0  # Should complete in under 1 second


class TestExportOutputFilesInterface:
    """Test cases for export_output_files_interface() function."""

    @patch("youtube_product_crew.gui_export_handlers.export_output_files")
    def test_export_output_files_with_product_name(self, mock_export) -> None:
        """Test exporting output files with product name."""
        mock_export.return_value = "/path/to/export.zip"

        result = gui_export_handlers.export_output_files_interface(product_name="Test Product")

        assert "✅" in result
        assert "exported to" in result.lower()
        mock_export.assert_called_once_with(product_name="Test Product")

    @patch("youtube_product_crew.gui_export_handlers.export_output_files")
    def test_export_output_files_with_empty_product_name(self, mock_export) -> None:
        """Test exporting output files with empty product name (exports all)."""
        mock_export.return_value = "/path/to/export.zip"

        result = gui_export_handlers.export_output_files_interface(product_name="")

        assert "✅" in result
        # Empty product name should pass None
        mock_export.assert_called_once_with(product_name=None)

    @patch("youtube_product_crew.gui_export_handlers.export_output_files")
    def test_export_output_files_with_whitespace_product_name(self, mock_export) -> None:
        """Test exporting output files with whitespace-only product name."""
        mock_export.return_value = "/path/to/export.zip"

        result = gui_export_handlers.export_output_files_interface(product_name="   ")

        assert "✅" in result
        # Whitespace should be stripped and pass None
        mock_export.assert_called_once_with(product_name=None)

    @patch("youtube_product_crew.gui_export_handlers.export_output_files")
    def test_export_output_files_with_error(self, mock_export) -> None:
        """Test exporting output files with error."""
        mock_export.side_effect = Exception("Export error")

        result = gui_export_handlers.export_output_files_interface(product_name="Test Product")

        assert "❌" in result
        assert "Failed to export" in result

    @patch("youtube_product_crew.gui_export_handlers.export_output_files")
    def test_export_output_files_performance(self, mock_export) -> None:
        """Test performance of export_output_files_interface."""
        mock_export.return_value = "/path/to/export.zip"

        start_time = time.time()
        for _ in range(50):
            gui_export_handlers.export_output_files_interface(product_name="Test Product")
        elapsed = time.time() - start_time

        assert elapsed < 1.0  # Should complete in under 1 second

    @patch("youtube_product_crew.gui_export_handlers.export_output_files")
    def test_export_output_files_with_none_product_name(self, mock_export) -> None:
        """Test exporting output files with None product name."""
        mock_export.return_value = "/path/to/export.zip"

        # This tests the edge case where product_name might be None
        # The function should handle it gracefully
        result = gui_export_handlers.export_output_files_interface(product_name=None)  # type: ignore

        assert "✅" in result or "❌" in result  # Should handle None gracefully

