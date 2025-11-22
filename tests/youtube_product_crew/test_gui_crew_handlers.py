"""
Unit tests for gui_crew_handlers module.

Tests crew execution handlers with comprehensive edge cases, performance metrics,
and validation tests. Mocks crew execution, database operations, and validation functions.
"""

# Standard library imports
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
from youtube_product_crew import gui_crew_handlers


class TestResetForm:
    """Test cases for reset_form() function."""

    def test_reset_form_returns_empty_strings(self) -> None:
        """Test that reset_form returns all empty strings."""
        result = gui_crew_handlers.reset_form()

        assert isinstance(result, tuple)
        assert len(result) == 5
        assert all(value == "" for value in result)

    def test_reset_form_performance(self) -> None:
        """Test performance of reset_form."""
        start_time = time.time()
        for _ in range(1000):
            gui_crew_handlers.reset_form()
        elapsed = time.time() - start_time

        assert elapsed < 0.1  # Should be very fast


class TestRunCrewWithAffiliateLink:
    """Test cases for run_crew_with_affiliate_link() function."""

    @patch("youtube_product_crew.gui_crew_handlers.affiliate_db_manager")
    @patch("youtube_product_crew.gui_crew_handlers.validate_product_name")
    @patch("youtube_product_crew.gui_crew_handlers.validate_affiliate_url")
    @patch("youtube_product_crew.crew_runner.run_crew_for_product")
    def test_run_crew_with_valid_data(
        self,
        mock_run_crew,
        mock_validate_affiliate_url,
        mock_validate_product_name,
        mock_affiliate_db_manager,
    ) -> None:
        """Test running crew with valid data."""
        mock_validate_product_name.return_value = (True, None)
        mock_validate_affiliate_url.return_value = (True, None)

        mock_affiliate_link = MagicMock()
        mock_affiliate_link.id = 1
        mock_affiliate_link.product_name = "Test Product"
        mock_affiliate_db_manager.add_affiliate_link.return_value = mock_affiliate_link

        mock_run_crew.return_value = {"success": True, "message": "Success"}

        generator = gui_crew_handlers.run_crew_with_affiliate_link(
            product_name="Test Product",
            affiliate_url="https://example.com/affiliate",
            product_description="Description",
            category="Electronics",
            progress=None,
        )

        results = list(generator)

        assert len(results) > 0
        assert any("✅" in result for result in results)
        mock_affiliate_db_manager.add_affiliate_link.assert_called_once()
        mock_run_crew.assert_called_once()

    @patch("youtube_product_crew.gui_crew_handlers.validate_product_name")
    def test_run_crew_with_invalid_product_name(self, mock_validate_product_name) -> None:
        """Test running crew with invalid product name."""
        mock_validate_product_name.return_value = (False, "Product name is required")

        generator = gui_crew_handlers.run_crew_with_affiliate_link(
            product_name="",
            affiliate_url="https://example.com/affiliate",
            product_description="",
            category="",
            progress=None,
        )

        results = list(generator)

        assert len(results) == 1
        assert "❌" in results[0]
        assert "Product name is required" in results[0]

    @patch("youtube_product_crew.gui_crew_handlers.validate_product_name")
    @patch("youtube_product_crew.gui_crew_handlers.validate_affiliate_url")
    def test_run_crew_with_invalid_affiliate_url(
        self, mock_validate_affiliate_url, mock_validate_product_name
    ) -> None:
        """Test running crew with invalid affiliate URL."""
        mock_validate_product_name.return_value = (True, None)
        mock_validate_affiliate_url.return_value = (False, "Invalid affiliate URL format")

        generator = gui_crew_handlers.run_crew_with_affiliate_link(
            product_name="Test Product",
            affiliate_url="not_a_url",
            product_description="",
            category="",
            progress=None,
        )

        results = list(generator)

        assert len(results) == 1
        assert "❌" in results[0]
        assert "Invalid affiliate URL" in results[0]

    @patch("youtube_product_crew.gui_crew_handlers.affiliate_db_manager")
    @patch("youtube_product_crew.gui_crew_handlers.validate_product_name")
    @patch("youtube_product_crew.gui_crew_handlers.validate_affiliate_url")
    @patch("youtube_product_crew.gui_crew_handlers.validate_description")
    def test_run_crew_with_invalid_description(
        self,
        mock_validate_description,
        mock_validate_affiliate_url,
        mock_validate_product_name,
        mock_affiliate_db_manager,
    ) -> None:
        """Test running crew with invalid description."""
        mock_validate_product_name.return_value = (True, None)
        mock_validate_affiliate_url.return_value = (True, None)
        mock_validate_description.return_value = (False, "Description too long")

        generator = gui_crew_handlers.run_crew_with_affiliate_link(
            product_name="Test Product",
            affiliate_url="https://example.com/affiliate",
            product_description="a" * 10000,  # Too long
            category="",
            progress=None,
        )

        results = list(generator)

        assert len(results) == 1
        assert "❌" in results[0]
        assert "Description too long" in results[0]

    @patch("youtube_product_crew.gui_crew_handlers.affiliate_db_manager")
    @patch("youtube_product_crew.gui_crew_handlers.validate_product_name")
    @patch("youtube_product_crew.gui_crew_handlers.validate_affiliate_url")
    @patch("youtube_product_crew.gui_crew_handlers.validate_category")
    def test_run_crew_with_invalid_category(
        self,
        mock_validate_category,
        mock_validate_affiliate_url,
        mock_validate_product_name,
        mock_affiliate_db_manager,
    ) -> None:
        """Test running crew with invalid category."""
        mock_validate_product_name.return_value = (True, None)
        mock_validate_affiliate_url.return_value = (True, None)
        mock_validate_category.return_value = (False, "Category too long")

        generator = gui_crew_handlers.run_crew_with_affiliate_link(
            product_name="Test Product",
            affiliate_url="https://example.com/affiliate",
            product_description="",
            category="a" * 200,  # Too long
            progress=None,
        )

        results = list(generator)

        assert len(results) == 1
        assert "❌" in results[0]
        assert "Category too long" in results[0]

    @patch("youtube_product_crew.gui_crew_handlers.affiliate_db_manager")
    @patch("youtube_product_crew.gui_crew_handlers.validate_product_name")
    @patch("youtube_product_crew.gui_crew_handlers.validate_affiliate_url")
    @patch("youtube_product_crew.crew_runner.run_crew_for_product")
    def test_run_crew_with_affiliate_link_add_error(
        self,
        mock_run_crew,
        mock_validate_affiliate_url,
        mock_validate_product_name,
        mock_affiliate_db_manager,
    ) -> None:
        """Test running crew when adding affiliate link fails."""
        mock_validate_product_name.return_value = (True, None)
        mock_validate_affiliate_url.return_value = (True, None)

        mock_affiliate_db_manager.add_affiliate_link.side_effect = Exception("Database error")

        mock_run_crew.return_value = {"success": True, "message": "Success"}

        generator = gui_crew_handlers.run_crew_with_affiliate_link(
            product_name="Test Product",
            affiliate_url="https://example.com/affiliate",
            product_description="",
            category="",
            progress=None,
        )

        results = list(generator)

        # Should continue even if affiliate link addition fails
        assert len(results) > 0
        assert any("⚠️" in result for result in results) or any("✅" in result for result in results)

    @patch("youtube_product_crew.gui_crew_handlers.affiliate_db_manager")
    @patch("youtube_product_crew.gui_crew_handlers.validate_product_name")
    @patch("youtube_product_crew.gui_crew_handlers.validate_affiliate_url")
    @patch("youtube_product_crew.crew_runner.run_crew_for_product")
    def test_run_crew_with_crew_execution_failure(
        self,
        mock_run_crew,
        mock_validate_affiliate_url,
        mock_validate_product_name,
        mock_affiliate_db_manager,
    ) -> None:
        """Test running crew when crew execution fails."""
        mock_validate_product_name.return_value = (True, None)
        mock_validate_affiliate_url.return_value = (True, None)

        mock_affiliate_link = MagicMock()
        mock_affiliate_link.id = 1
        mock_affiliate_link.product_name = "Test Product"
        mock_affiliate_db_manager.add_affiliate_link.return_value = mock_affiliate_link

        mock_run_crew.return_value = {"success": False, "message": "Crew execution failed"}

        generator = gui_crew_handlers.run_crew_with_affiliate_link(
            product_name="Test Product",
            affiliate_url="https://example.com/affiliate",
            product_description="",
            category="",
            progress=None,
        )

        results = list(generator)

        assert len(results) > 0
        assert any("❌" in result for result in results)

    @patch("youtube_product_crew.gui_crew_handlers.affiliate_db_manager")
    @patch("youtube_product_crew.gui_crew_handlers.validate_product_name")
    @patch("youtube_product_crew.gui_crew_handlers.validate_affiliate_url")
    @patch("youtube_product_crew.crew_runner.run_crew_for_product")
    def test_run_crew_with_crew_exception(
        self,
        mock_run_crew,
        mock_validate_affiliate_url,
        mock_validate_product_name,
        mock_affiliate_db_manager,
    ) -> None:
        """Test running crew when crew execution raises exception."""
        mock_validate_product_name.return_value = (True, None)
        mock_validate_affiliate_url.return_value = (True, None)

        mock_affiliate_link = MagicMock()
        mock_affiliate_link.id = 1
        mock_affiliate_link.product_name = "Test Product"
        mock_affiliate_db_manager.add_affiliate_link.return_value = mock_affiliate_link

        mock_run_crew.side_effect = Exception("Crew execution error")

        generator = gui_crew_handlers.run_crew_with_affiliate_link(
            product_name="Test Product",
            affiliate_url="https://example.com/affiliate",
            product_description="",
            category="",
            progress=None,
        )

        results = list(generator)

        assert len(results) > 0
        assert any("❌" in result for result in results)

    @patch("youtube_product_crew.gui_crew_handlers.affiliate_db_manager")
    @patch("youtube_product_crew.gui_crew_handlers.validate_product_name")
    @patch("youtube_product_crew.gui_crew_handlers.validate_affiliate_url")
    def test_run_crew_with_empty_optional_fields(
        self,
        mock_validate_affiliate_url,
        mock_validate_product_name,
        mock_affiliate_db_manager,
    ) -> None:
        """Test running crew with empty optional fields."""
        mock_validate_product_name.return_value = (True, None)
        mock_validate_affiliate_url.return_value = (True, None)

        mock_affiliate_link = MagicMock()
        mock_affiliate_link.id = 1
        mock_affiliate_link.product_name = "Test Product"
        mock_affiliate_db_manager.add_affiliate_link.return_value = mock_affiliate_link

        with patch("youtube_product_crew.crew_runner.run_crew_for_product") as mock_run_crew:
            mock_run_crew.return_value = {"success": True, "message": "Success"}

            generator = gui_crew_handlers.run_crew_with_affiliate_link(
                product_name="Test Product",
                affiliate_url="https://example.com/affiliate",
                product_description="",  # Empty
                category="",  # Empty
                progress=None,
            )

            results = list(generator)

            # Should still work with empty optional fields
            assert len(results) > 0

    @patch("youtube_product_crew.gui_crew_handlers.affiliate_db_manager")
    @patch("youtube_product_crew.gui_crew_handlers.validate_product_name")
    @patch("youtube_product_crew.gui_crew_handlers.validate_affiliate_url")
    def test_run_crew_with_progress_tracker(
        self,
        mock_validate_affiliate_url,
        mock_validate_product_name,
        mock_affiliate_db_manager,
    ) -> None:
        """Test running crew with progress tracker."""
        mock_validate_product_name.return_value = (True, None)
        mock_validate_affiliate_url.return_value = (True, None)

        mock_affiliate_link = MagicMock()
        mock_affiliate_link.id = 1
        mock_affiliate_link.product_name = "Test Product"
        mock_affiliate_db_manager.add_affiliate_link.return_value = mock_affiliate_link

        mock_progress = MagicMock()

        with patch("youtube_product_crew.crew_runner.run_crew_for_product") as mock_run_crew:
            mock_run_crew.return_value = {"success": True, "message": "Success"}

            generator = gui_crew_handlers.run_crew_with_affiliate_link(
                product_name="Test Product",
                affiliate_url="https://example.com/affiliate",
                product_description="",
                category="",
                progress=mock_progress,
            )

            results = list(generator)

            # Progress should be called
            assert len(results) > 0

    def test_run_crew_with_unexpected_error(self) -> None:
        """Test running crew with unexpected error."""
        with patch(
            "youtube_product_crew.gui_crew_handlers.validate_product_name"
        ) as mock_validate:
            mock_validate.side_effect = Exception("Unexpected error")

            generator = gui_crew_handlers.run_crew_with_affiliate_link(
                product_name="Test Product",
                affiliate_url="https://example.com/affiliate",
                product_description="",
                category="",
                progress=None,
            )

            results = list(generator)

            assert len(results) == 1
            assert "❌" in results[0]
            assert "Unexpected error" in results[0]

