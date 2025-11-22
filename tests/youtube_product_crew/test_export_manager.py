"""
Unit tests for export_manager module.

Tests export functionality with comprehensive edge cases, performance metrics,
and validation tests. Mocks database managers and file system operations.
"""

# Standard library imports
import csv
import json
import sys
import time
import zipfile
from datetime import datetime
from pathlib import Path
from typing import Any, List
from unittest.mock import MagicMock, patch

import pytest

# Add src directory to path for imports
src_path = Path(__file__).parent.parent.parent / "src"
sys.path.insert(0, str(src_path))

# Local application imports
from youtube_product_crew import export_manager


class TestExportUrlsToJson:
    """Test cases for export_urls_to_json function."""

    @pytest.fixture
    def mock_url(self) -> MagicMock:
        """Create a mock URL object."""
        url = MagicMock()
        url.id = 1
        url.url = "https://example.com"
        url.title = "Test URL"
        url.keywords = "test, keywords"
        url.content_type = "youtube"
        url.description = "Test description"
        url.is_active = True
        url.created_at = datetime.now()
        url.updated_at = datetime.now()
        return url

    def test_export_urls_to_json_success(self, mock_url: MagicMock, tmp_path: Path) -> None:
        """Test successfully exporting URLs to JSON."""
        output_file = tmp_path / "urls.json"

        with patch("youtube_product_crew.export_manager.db_manager") as mock_db, patch(
            "youtube_product_crew.export_manager.get_project_root"
        ) as mock_root:
            mock_db.get_all.return_value = [mock_url]
            mock_root.return_value = tmp_path

            result = export_manager.export_urls_to_json(str(output_file))
            assert result == str(output_file)
            assert output_file.exists()

            with open(output_file, "r", encoding="utf-8") as f:
                data = json.load(f)
                assert len(data) == 1
                assert data[0]["url"] == "https://example.com"
                assert data[0]["title"] == "Test URL"

    def test_export_urls_to_json_with_timestamp(self, mock_url: MagicMock, tmp_path: Path) -> None:
        """Test exporting URLs with auto-generated timestamp filename."""
        with patch("youtube_product_crew.export_manager.db_manager") as mock_db, patch(
            "youtube_product_crew.export_manager.get_project_root"
        ) as mock_root:
            mock_db.get_all.return_value = [mock_url]
            mock_root.return_value = tmp_path

            result = export_manager.export_urls_to_json()
            assert "urls_export_" in result
            assert result.endswith(".json")
            assert Path(result).exists()

    def test_export_urls_to_json_active_only(self, mock_url: MagicMock, tmp_path: Path) -> None:
        """Test exporting only active URLs."""
        inactive_url = MagicMock()
        inactive_url.is_active = False
        inactive_url.id = 2
        inactive_url.url = "https://inactive.com"
        inactive_url.title = "Inactive"
        inactive_url.keywords = None
        inactive_url.content_type = "other"
        inactive_url.description = None
        inactive_url.created_at = None
        inactive_url.updated_at = None

        output_file = tmp_path / "urls.json"

        with patch("youtube_product_crew.export_manager.db_manager") as mock_db, patch(
            "youtube_product_crew.export_manager.get_project_root"
        ) as mock_root:
            mock_db.get_all.return_value = [mock_url]
            mock_root.return_value = tmp_path

            export_manager.export_urls_to_json(str(output_file), active_only=True)
            mock_db.get_all.assert_called_once_with(active_only=True)

    def test_export_urls_to_json_empty_list(self, tmp_path: Path) -> None:
        """Test exporting empty URL list."""
        output_file = tmp_path / "urls.json"

        with patch("youtube_product_crew.export_manager.db_manager") as mock_db, patch(
            "youtube_product_crew.export_manager.get_project_root"
        ) as mock_root:
            mock_db.get_all.return_value = []
            mock_root.return_value = tmp_path

            result = export_manager.export_urls_to_json(str(output_file))
            assert Path(result).exists()

            with open(output_file, "r", encoding="utf-8") as f:
                data = json.load(f)
                assert data == []

    def test_export_urls_to_json_permission_error(self, mock_url: MagicMock, tmp_path: Path) -> None:
        """Test handling of permission error."""
        output_file = tmp_path / "urls.json"

        with patch("youtube_product_crew.export_manager.db_manager") as mock_db, patch(
            "youtube_product_crew.export_manager.get_project_root"
        ) as mock_root, patch("builtins.open", side_effect=PermissionError("Permission denied")):
            mock_db.get_all.return_value = [mock_url]
            mock_root.return_value = tmp_path

            with pytest.raises(PermissionError):
                export_manager.export_urls_to_json(str(output_file))

    def test_export_urls_to_json_os_error(self, mock_url: MagicMock, tmp_path: Path) -> None:
        """Test handling of OS error."""
        output_file = tmp_path / "urls.json"

        with patch("youtube_product_crew.export_manager.db_manager") as mock_db, patch(
            "youtube_product_crew.export_manager.get_project_root"
        ) as mock_root, patch("builtins.open", side_effect=OSError("OS error")):
            mock_db.get_all.return_value = [mock_url]
            mock_root.return_value = tmp_path

            with pytest.raises(OSError):
                export_manager.export_urls_to_json(str(output_file))

    def test_export_urls_to_json_with_none_values(self, tmp_path: Path) -> None:
        """Test exporting URLs with None values."""
        url = MagicMock()
        url.id = 1
        url.url = "https://example.com"
        url.title = "Test"
        url.keywords = None
        url.content_type = "youtube"
        url.description = None
        url.is_active = True
        url.created_at = None
        url.updated_at = None

        output_file = tmp_path / "urls.json"

        with patch("youtube_product_crew.export_manager.db_manager") as mock_db, patch(
            "youtube_product_crew.export_manager.get_project_root"
        ) as mock_root:
            mock_db.get_all.return_value = [url]
            mock_root.return_value = tmp_path

            export_manager.export_urls_to_json(str(output_file))

            with open(output_file, "r", encoding="utf-8") as f:
                data = json.load(f)
                assert data[0]["keywords"] == ""
                assert data[0]["description"] == ""
                assert data[0]["created_at"] is None


class TestExportUrlsToCsv:
    """Test cases for export_urls_to_csv function."""

    @pytest.fixture
    def mock_url(self) -> MagicMock:
        """Create a mock URL object."""
        url = MagicMock()
        url.id = 1
        url.url = "https://example.com"
        url.title = "Test URL"
        url.keywords = "test, keywords"
        url.content_type = "youtube"
        url.description = "Test description"
        url.is_active = True
        url.created_at = datetime.now()
        url.updated_at = datetime.now()
        return url

    def test_export_urls_to_csv_success(self, mock_url: MagicMock, tmp_path: Path) -> None:
        """Test successfully exporting URLs to CSV."""
        output_file = tmp_path / "urls.csv"

        with patch("youtube_product_crew.export_manager.db_manager") as mock_db, patch(
            "youtube_product_crew.export_manager.get_project_root"
        ) as mock_root:
            mock_db.get_all.return_value = [mock_url]
            mock_root.return_value = tmp_path

            result = export_manager.export_urls_to_csv(str(output_file))
            assert result == str(output_file)
            assert output_file.exists()

            with open(output_file, "r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                rows = list(reader)
                assert len(rows) == 1
                assert rows[0]["url"] == "https://example.com"
                assert rows[0]["title"] == "Test URL"
                assert rows[0]["is_active"] == "Active"

    def test_export_urls_to_csv_with_timestamp(self, mock_url: MagicMock, tmp_path: Path) -> None:
        """Test exporting URLs with auto-generated timestamp filename."""
        with patch("youtube_product_crew.export_manager.db_manager") as mock_db, patch(
            "youtube_product_crew.export_manager.get_project_root"
        ) as mock_root:
            mock_db.get_all.return_value = [mock_url]
            mock_root.return_value = tmp_path

            result = export_manager.export_urls_to_csv()
            assert "urls_export_" in result
            assert result.endswith(".csv")
            assert Path(result).exists()

    def test_export_urls_to_csv_inactive(self, tmp_path: Path) -> None:
        """Test exporting inactive URLs."""
        url = MagicMock()
        url.id = 1
        url.url = "https://example.com"
        url.title = "Test"
        url.keywords = None
        url.content_type = "youtube"
        url.description = None
        url.is_active = False
        url.created_at = None
        url.updated_at = None

        output_file = tmp_path / "urls.csv"

        with patch("youtube_product_crew.export_manager.db_manager") as mock_db, patch(
            "youtube_product_crew.export_manager.get_project_root"
        ) as mock_root:
            mock_db.get_all.return_value = [url]
            mock_root.return_value = tmp_path

            export_manager.export_urls_to_csv(str(output_file))

            with open(output_file, "r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                rows = list(reader)
                assert rows[0]["is_active"] == "Inactive"


class TestExportAffiliateLinksToJson:
    """Test cases for export_affiliate_links_to_json function."""

    @pytest.fixture
    def mock_link(self) -> MagicMock:
        """Create a mock affiliate link object."""
        link = MagicMock()
        link.id = 1
        link.product_name = "Test Product"
        link.affiliate_url = "https://amzn.to/test"
        link.product_description = "Test description"
        link.category = "Electronics"
        link.is_active = True
        link.created_at = datetime.now()
        link.updated_at = datetime.now()
        return link

    def test_export_affiliate_links_to_json_success(
        self, mock_link: MagicMock, tmp_path: Path
    ) -> None:
        """Test successfully exporting affiliate links to JSON."""
        output_file = tmp_path / "links.json"

        with patch("youtube_product_crew.export_manager.affiliate_db_manager") as mock_db, patch(
            "youtube_product_crew.export_manager.get_project_root"
        ) as mock_root:
            mock_db.get_all.return_value = [mock_link]
            mock_root.return_value = tmp_path

            result = export_manager.export_affiliate_links_to_json(str(output_file))
            assert result == str(output_file)
            assert output_file.exists()

            with open(output_file, "r", encoding="utf-8") as f:
                data = json.load(f)
                assert len(data) == 1
                assert data[0]["product_name"] == "Test Product"
                assert data[0]["affiliate_url"] == "https://amzn.to/test"

    def test_export_affiliate_links_to_json_with_timestamp(
        self, mock_link: MagicMock, tmp_path: Path
    ) -> None:
        """Test exporting affiliate links with auto-generated timestamp filename."""
        with patch("youtube_product_crew.export_manager.affiliate_db_manager") as mock_db, patch(
            "youtube_product_crew.export_manager.get_project_root"
        ) as mock_root:
            mock_db.get_all.return_value = [mock_link]
            mock_root.return_value = tmp_path

            result = export_manager.export_affiliate_links_to_json()
            assert "affiliate_links_export_" in result
            assert result.endswith(".json")
            assert Path(result).exists()


class TestExportAffiliateLinksToCsv:
    """Test cases for export_affiliate_links_to_csv function."""

    @pytest.fixture
    def mock_link(self) -> MagicMock:
        """Create a mock affiliate link object."""
        link = MagicMock()
        link.id = 1
        link.product_name = "Test Product"
        link.affiliate_url = "https://amzn.to/test"
        link.product_description = "Test description"
        link.category = "Electronics"
        link.is_active = True
        link.created_at = datetime.now()
        link.updated_at = datetime.now()
        return link

    def test_export_affiliate_links_to_csv_success(
        self, mock_link: MagicMock, tmp_path: Path
    ) -> None:
        """Test successfully exporting affiliate links to CSV."""
        output_file = tmp_path / "links.csv"

        with patch("youtube_product_crew.export_manager.affiliate_db_manager") as mock_db, patch(
            "youtube_product_crew.export_manager.get_project_root"
        ) as mock_root:
            mock_db.get_all.return_value = [mock_link]
            mock_root.return_value = tmp_path

            result = export_manager.export_affiliate_links_to_csv(str(output_file))
            assert result == str(output_file)
            assert output_file.exists()

            with open(output_file, "r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                rows = list(reader)
                assert len(rows) == 1
                assert rows[0]["product_name"] == "Test Product"
                assert rows[0]["is_active"] == "Active"


class TestExportOutputFiles:
    """Test cases for export_output_files function."""

    def test_export_output_files_success(self, tmp_path: Path) -> None:
        """Test successfully exporting output files to zip."""
        output_dir = tmp_path / "output"
        output_dir.mkdir()
        (output_dir / "test.md").write_text("# Test")
        (output_dir / "another.md").write_text("# Another")

        images_dir = output_dir / "images"
        images_dir.mkdir()
        (images_dir / "image1.png").write_bytes(b"fake image")

        zip_file = tmp_path / "export.zip"

        with patch("youtube_product_crew.export_manager.get_project_root") as mock_root:
            mock_root.return_value = tmp_path

            result = export_manager.export_output_files(output_path=str(zip_file))
            assert result == str(zip_file)
            assert zip_file.exists()

            with zipfile.ZipFile(zip_file, "r") as zf:
                files = zf.namelist()
                assert "test.md" in files
                assert "another.md" in files
                assert "images/image1.png" in files

    def test_export_output_files_with_product_name(self, tmp_path: Path) -> None:
        """Test exporting output files filtered by product name."""
        output_dir = tmp_path / "output"
        output_dir.mkdir()
        (output_dir / "product1_test.md").write_text("# Test")
        (output_dir / "product2_test.md").write_text("# Test")

        zip_file = tmp_path / "export.zip"

        with patch("youtube_product_crew.export_manager.get_project_root") as mock_root:
            mock_root.return_value = tmp_path

            result = export_manager.export_output_files(
                product_name="product1", output_path=str(zip_file)
            )
            assert zip_file.exists()

            with zipfile.ZipFile(zip_file, "r") as zf:
                files = zf.namelist()
                assert "product1_test.md" in files
                assert "product2_test.md" not in files

    def test_export_output_files_with_timestamp(self, tmp_path: Path) -> None:
        """Test exporting output files with auto-generated timestamp filename."""
        output_dir = tmp_path / "output"
        output_dir.mkdir()
        (output_dir / "test.md").write_text("# Test")

        with patch("youtube_product_crew.export_manager.get_project_root") as mock_root:
            mock_root.return_value = tmp_path

            result = export_manager.export_output_files()
            assert "output_export_" in result
            assert result.endswith(".zip")
            assert Path(result).exists()

    def test_export_output_files_directory_not_found(self) -> None:
        """Test handling of missing output directory."""
        with patch("youtube_product_crew.export_manager.get_project_root") as mock_root:
            mock_root.return_value = Path("/nonexistent")

            with pytest.raises(FileNotFoundError):
                export_manager.export_output_files()

    def test_export_output_files_permission_error(self, tmp_path: Path) -> None:
        """Test handling of permission error."""
        output_dir = tmp_path / "output"
        output_dir.mkdir()

        with patch("youtube_product_crew.export_manager.get_project_root") as mock_root, patch(
            "zipfile.ZipFile", side_effect=PermissionError("Permission denied")
        ):
            mock_root.return_value = tmp_path

            with pytest.raises(PermissionError):
                export_manager.export_output_files()

    def test_export_output_files_os_error(self, tmp_path: Path) -> None:
        """Test handling of OS error."""
        output_dir = tmp_path / "output"
        output_dir.mkdir()

        with patch("youtube_product_crew.export_manager.get_project_root") as mock_root, patch(
            "zipfile.ZipFile", side_effect=OSError("OS error")
        ):
            mock_root.return_value = tmp_path

            with pytest.raises(OSError):
                export_manager.export_output_files()

    def test_export_output_files_empty_directory(self, tmp_path: Path) -> None:
        """Test exporting from empty output directory."""
        output_dir = tmp_path / "output"
        output_dir.mkdir()

        zip_file = tmp_path / "export.zip"

        with patch("youtube_product_crew.export_manager.get_project_root") as mock_root:
            mock_root.return_value = tmp_path

            result = export_manager.export_output_files(output_path=str(zip_file))
            assert zip_file.exists()

            with zipfile.ZipFile(zip_file, "r") as zf:
                assert len(zf.namelist()) == 0


class TestExportManagerEdgeCases:
    """Test cases for edge cases and boundary conditions."""

    def test_export_urls_to_json_many_urls(self, tmp_path: Path) -> None:
        """Test exporting many URLs."""
        urls = []
        for i in range(100):
            url = MagicMock()
            url.id = i
            url.url = f"https://example.com/{i}"
            url.title = f"Title {i}"
            url.keywords = None
            url.content_type = "youtube"
            url.description = None
            url.is_active = True
            url.created_at = datetime.now()
            url.updated_at = datetime.now()
            urls.append(url)

        output_file = tmp_path / "urls.json"

        with patch("youtube_product_crew.export_manager.db_manager") as mock_db, patch(
            "youtube_product_crew.export_manager.get_project_root"
        ) as mock_root:
            mock_db.get_all.return_value = urls
            mock_root.return_value = tmp_path

            export_manager.export_urls_to_json(str(output_file))

            with open(output_file, "r", encoding="utf-8") as f:
                data = json.load(f)
                assert len(data) == 100

    def test_export_output_files_special_characters_in_product_name(self, tmp_path: Path) -> None:
        """Test exporting with special characters in product name."""
        output_dir = tmp_path / "output"
        output_dir.mkdir()
        # Create files - one that would match "Product" and "Name" (the function does substring matching)
        # The function checks if product_name.lower() is in md_file.stem.lower()
        # So "Product<>:"/\\|?*Name" won't match "ProductName_test", but we test it doesn't crash
        (output_dir / "ProductName_test.md").write_text("# Test")
        (output_dir / "other_test.md").write_text("# Other")

        zip_file = tmp_path / "export.zip"

        with patch("youtube_product_crew.export_manager.get_project_root") as mock_root:
            mock_root.return_value = tmp_path

            # Test that function handles special characters gracefully without crashing
            # The function does substring matching, so "product<>:"/\\|?*name" won't match "productname_test"
            result = export_manager.export_output_files(
                product_name='Product<>:"/\\|?*Name', output_path=str(zip_file)
            )
            assert zip_file.exists()
            # Verify the function completed successfully (doesn't crash with special chars)
            assert result == str(zip_file)


class TestExportManagerPerformance:
    """Test cases for performance metrics."""

    def test_export_urls_to_json_performance(self, tmp_path: Path) -> None:
        """Test performance of exporting URLs to JSON."""
        urls = []
        for i in range(100):
            url = MagicMock()
            url.id = i
            url.url = f"https://example.com/{i}"
            url.title = f"Title {i}"
            url.keywords = None
            url.content_type = "youtube"
            url.description = None
            url.is_active = True
            url.created_at = datetime.now()
            url.updated_at = datetime.now()
            urls.append(url)

        output_file = tmp_path / "urls.json"

        with patch("youtube_product_crew.export_manager.db_manager") as mock_db, patch(
            "youtube_product_crew.export_manager.get_project_root"
        ) as mock_root:
            mock_db.get_all.return_value = urls
            mock_root.return_value = tmp_path

            start_time = time.time()
            export_manager.export_urls_to_json(str(output_file))
            elapsed = time.time() - start_time
            assert elapsed < 1.0  # Should complete in under 1 second

    def test_export_urls_to_csv_performance(self, tmp_path: Path) -> None:
        """Test performance of exporting URLs to CSV."""
        urls = []
        for i in range(100):
            url = MagicMock()
            url.id = i
            url.url = f"https://example.com/{i}"
            url.title = f"Title {i}"
            url.keywords = None
            url.content_type = "youtube"
            url.description = None
            url.is_active = True
            url.created_at = datetime.now()
            url.updated_at = datetime.now()
            urls.append(url)

        output_file = tmp_path / "urls.csv"

        with patch("youtube_product_crew.export_manager.db_manager") as mock_db, patch(
            "youtube_product_crew.export_manager.get_project_root"
        ) as mock_root:
            mock_db.get_all.return_value = urls
            mock_root.return_value = tmp_path

            start_time = time.time()
            export_manager.export_urls_to_csv(str(output_file))
            elapsed = time.time() - start_time
            assert elapsed < 1.0  # Should complete in under 1 second

