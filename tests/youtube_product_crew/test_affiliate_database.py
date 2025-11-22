"""
Unit tests for affiliate_database module.

Tests affiliate database operations with comprehensive edge cases, performance metrics,
and validation tests. Uses in-memory SQLite database for testing.
"""

# Standard library imports
import sys
import tempfile
import time
from pathlib import Path
from unittest.mock import patch

import pytest

# Add src directory to path for imports
src_path = Path(__file__).parent.parent.parent / "src"
sys.path.insert(0, str(src_path))

# Local application imports
from youtube_product_crew import affiliate_database


class TestAffiliateLink:
    """Test cases for AffiliateLink model."""

    def test_affiliate_link_creation(self) -> None:
        """Test AffiliateLink model creation."""
        link = affiliate_database.AffiliateLink(
            product_name="Test Product",
            affiliate_url="https://amzn.to/abc123",
        )
        assert link.product_name == "Test Product"
        assert link.affiliate_url == "https://amzn.to/abc123"
        assert link.is_active is True

    def test_affiliate_link_repr(self) -> None:
        """Test AffiliateLink __repr__ method."""
        link = affiliate_database.AffiliateLink(
            product_name="Test Product",
            affiliate_url="https://amzn.to/abc123",
        )
        repr_str = repr(link)
        assert "AffiliateLink" in repr_str
        assert "Test Product" in repr_str


class TestAffiliateDatabaseManagerInit:
    """Test cases for AffiliateDatabaseManager initialization."""

    def test_init_with_default_url(self) -> None:
        """Test AffiliateDatabaseManager initialization with default URL."""
        with tempfile.TemporaryDirectory() as tmpdir:
            with patch("youtube_product_crew.affiliate_database.Path") as mock_path:
                mock_path.return_value.parent.parent = Path(tmpdir)
                manager = affiliate_database.AffiliateDatabaseManager()
                assert manager.model_class == affiliate_database.AffiliateLink
                # Dispose engine to release file lock on Windows
                manager.engine.dispose()

    def test_init_with_custom_url(self) -> None:
        """Test AffiliateDatabaseManager initialization with custom URL."""
        db_url = "sqlite:///:memory:"
        manager = affiliate_database.AffiliateDatabaseManager(database_url=db_url)
        assert manager.model_class == affiliate_database.AffiliateLink


class TestAffiliateDatabaseManagerAddAffiliateLink:
    """Test cases for add_affiliate_link() method."""

    @pytest.fixture
    def db_manager(self) -> affiliate_database.AffiliateDatabaseManager:
        """Create an affiliate database manager for testing."""
        return affiliate_database.AffiliateDatabaseManager(database_url="sqlite:///:memory:")

    def test_add_affiliate_link_with_required_fields(
        self, db_manager: affiliate_database.AffiliateDatabaseManager
    ) -> None:
        """Test add_affiliate_link with required fields only."""
        link = db_manager.add_affiliate_link(
            product_name="Test Product",
            affiliate_url="https://amzn.to/abc123",
        )
        assert link.id is not None
        assert link.product_name == "Test Product"
        assert link.affiliate_url == "https://amzn.to/abc123"

    def test_add_affiliate_link_with_all_fields(
        self, db_manager: affiliate_database.AffiliateDatabaseManager
    ) -> None:
        """Test add_affiliate_link with all fields."""
        link = db_manager.add_affiliate_link(
            product_name="Test Product",
            affiliate_url="https://amzn.to/abc123",
            product_description="A great product",
            category="Electronics",
        )
        assert link.product_name == "Test Product"
        assert link.affiliate_url == "https://amzn.to/abc123"
        assert link.product_description == "A great product"
        assert link.category == "Electronics"

    def test_add_affiliate_link_strips_whitespace(
        self, db_manager: affiliate_database.AffiliateDatabaseManager
    ) -> None:
        """Test add_affiliate_link strips whitespace from inputs."""
        link = db_manager.add_affiliate_link(
            product_name="  Test Product  ",
            affiliate_url="  https://amzn.to/abc123  ",
            product_description="  Description  ",
            category="  Electronics  ",
        )
        assert link.product_name == "Test Product"
        assert link.affiliate_url == "https://amzn.to/abc123"
        assert link.product_description == "Description"
        assert link.category == "Electronics"

    def test_add_affiliate_link_with_none_optional_fields(
        self, db_manager: affiliate_database.AffiliateDatabaseManager
    ) -> None:
        """Test add_affiliate_link with None optional fields."""
        link = db_manager.add_affiliate_link(
            product_name="Test Product",
            affiliate_url="https://amzn.to/abc123",
            product_description=None,
            category=None,
        )
        assert link.product_description is None
        assert link.category is None

    def test_add_affiliate_link_performance(
        self, db_manager: affiliate_database.AffiliateDatabaseManager
    ) -> None:
        """Test performance of add_affiliate_link operation."""
        start_time = time.time()
        for i in range(100):
            db_manager.add_affiliate_link(
                product_name=f"Product {i}",
                affiliate_url=f"https://amzn.to/{i}",
            )
        elapsed = time.time() - start_time
        assert elapsed < 2.0  # Should complete in under 2 seconds


class TestAffiliateDatabaseManagerGetAffiliateLinks:
    """Test cases for get_affiliate_links() method."""

    @pytest.fixture
    def db_manager(self) -> affiliate_database.AffiliateDatabaseManager:
        """Create an affiliate database manager with test data."""
        manager = affiliate_database.AffiliateDatabaseManager(database_url="sqlite:///:memory:")
        manager.add_affiliate_link(
            product_name="Product 1",
            affiliate_url="https://amzn.to/1",
            category="Electronics",
        )
        manager.add_affiliate_link(
            product_name="Product 2",
            affiliate_url="https://amzn.to/2",
            category="Home",
        )
        return manager

    def test_get_affiliate_links_returns_all(
        self, db_manager: affiliate_database.AffiliateDatabaseManager
    ) -> None:
        """Test get_affiliate_links returns all links."""
        links = db_manager.get_affiliate_links()
        assert len(links) == 2

    def test_get_affiliate_links_active_only(
        self, db_manager: affiliate_database.AffiliateDatabaseManager
    ) -> None:
        """Test get_affiliate_links with active_only filter."""
        # Add inactive link
        inactive = db_manager.add_affiliate_link(
            product_name="Inactive Product",
            affiliate_url="https://amzn.to/inactive",
            is_active=False,
        )
        links = db_manager.get_affiliate_links(active_only=True)
        assert len(links) == 2
        assert all(link.is_active for link in links)

    def test_get_affiliate_links_including_inactive(
        self, db_manager: affiliate_database.AffiliateDatabaseManager
    ) -> None:
        """Test get_affiliate_links including inactive links."""
        inactive = db_manager.add_affiliate_link(
            product_name="Inactive Product",
            affiliate_url="https://amzn.to/inactive",
            is_active=False,
        )
        links = db_manager.get_affiliate_links(active_only=False)
        assert len(links) == 3

    def test_get_affiliate_links_empty_database(self) -> None:
        """Test get_affiliate_links with empty database."""
        manager = affiliate_database.AffiliateDatabaseManager(database_url="sqlite:///:memory:")
        links = manager.get_affiliate_links()
        assert links == []

    def test_get_affiliate_links_performance(self) -> None:
        """Test performance of get_affiliate_links with many records."""
        manager = affiliate_database.AffiliateDatabaseManager(database_url="sqlite:///:memory:")
        for i in range(100):
            manager.add_affiliate_link(
                product_name=f"Product {i}",
                affiliate_url=f"https://amzn.to/{i}",
            )
        start_time = time.time()
        links = manager.get_affiliate_links()
        elapsed = time.time() - start_time
        assert elapsed < 1.0  # Should complete in under 1 second
        assert len(links) == 100


class TestAffiliateDatabaseManagerGetAffiliateLinkById:
    """Test cases for get_affiliate_link_by_id() method."""

    @pytest.fixture
    def db_manager(self) -> affiliate_database.AffiliateDatabaseManager:
        """Create an affiliate database manager with test data."""
        manager = affiliate_database.AffiliateDatabaseManager(database_url="sqlite:///:memory:")
        return manager

    def test_get_affiliate_link_by_id_existing(
        self, db_manager: affiliate_database.AffiliateDatabaseManager
    ) -> None:
        """Test get_affiliate_link_by_id with existing link."""
        link = db_manager.add_affiliate_link(
            product_name="Test Product",
            affiliate_url="https://amzn.to/abc123",
        )
        found = db_manager.get_affiliate_link_by_id(link.id)
        assert found is not None
        assert found.id == link.id
        assert found.product_name == "Test Product"

    def test_get_affiliate_link_by_id_nonexistent(
        self, db_manager: affiliate_database.AffiliateDatabaseManager
    ) -> None:
        """Test get_affiliate_link_by_id with nonexistent ID."""
        found = db_manager.get_affiliate_link_by_id(999)
        assert found is None


class TestAffiliateDatabaseManagerUpdateAffiliateLink:
    """Test cases for update_affiliate_link() method."""

    @pytest.fixture
    def db_manager(self) -> affiliate_database.AffiliateDatabaseManager:
        """Create an affiliate database manager with test data."""
        manager = affiliate_database.AffiliateDatabaseManager(database_url="sqlite:///:memory:")
        return manager

    def test_update_affiliate_link_existing(
        self, db_manager: affiliate_database.AffiliateDatabaseManager
    ) -> None:
        """Test update_affiliate_link with existing link."""
        link = db_manager.add_affiliate_link(
            product_name="Old Name",
            affiliate_url="https://amzn.to/old",
        )
        updated = db_manager.update_affiliate_link(link.id, product_name="New Name")
        assert updated is not None
        assert updated.product_name == "New Name"

    def test_update_affiliate_link_multiple_fields(
        self, db_manager: affiliate_database.AffiliateDatabaseManager
    ) -> None:
        """Test update_affiliate_link with multiple fields."""
        link = db_manager.add_affiliate_link(
            product_name="Old Name",
            affiliate_url="https://amzn.to/old",
            category="Old Category",
        )
        updated = db_manager.update_affiliate_link(
            link.id,
            product_name="New Name",
            affiliate_url="https://amzn.to/new",
            category="New Category",
        )
        assert updated is not None
        assert updated.product_name == "New Name"
        assert updated.affiliate_url == "https://amzn.to/new"
        assert updated.category == "New Category"

    def test_update_affiliate_link_nonexistent(
        self, db_manager: affiliate_database.AffiliateDatabaseManager
    ) -> None:
        """Test update_affiliate_link with nonexistent ID."""
        updated = db_manager.update_affiliate_link(999, product_name="New Name")
        assert updated is None


class TestAffiliateDatabaseManagerDeleteAffiliateLink:
    """Test cases for delete_affiliate_link() method."""

    @pytest.fixture
    def db_manager(self) -> affiliate_database.AffiliateDatabaseManager:
        """Create an affiliate database manager with test data."""
        manager = affiliate_database.AffiliateDatabaseManager(database_url="sqlite:///:memory:")
        return manager

    def test_delete_affiliate_link_existing(
        self, db_manager: affiliate_database.AffiliateDatabaseManager
    ) -> None:
        """Test delete_affiliate_link with existing link."""
        link = db_manager.add_affiliate_link(
            product_name="Test Product",
            affiliate_url="https://amzn.to/abc123",
        )
        result = db_manager.delete_affiliate_link(link.id)
        assert result is True
        found = db_manager.get_affiliate_link_by_id(link.id)
        assert found is None

    def test_delete_affiliate_link_nonexistent(
        self, db_manager: affiliate_database.AffiliateDatabaseManager
    ) -> None:
        """Test delete_affiliate_link with nonexistent ID."""
        result = db_manager.delete_affiliate_link(999)
        assert result is False


class TestAffiliateDatabaseManagerSearchAffiliateLinks:
    """Test cases for search_affiliate_links() method."""

    @pytest.fixture
    def db_manager(self) -> affiliate_database.AffiliateDatabaseManager:
        """Create an affiliate database manager with test data."""
        manager = affiliate_database.AffiliateDatabaseManager(database_url="sqlite:///:memory:")
        manager.add_affiliate_link(
            product_name="Amazon Fire TV",
            affiliate_url="https://amzn.to/fire",
            product_description="Smart TV with Alexa",
            category="Electronics",
        )
        manager.add_affiliate_link(
            product_name="iPhone 15",
            affiliate_url="https://amzn.to/iphone",
            product_description="Latest iPhone",
            category="Electronics",
        )
        return manager

    def test_search_affiliate_links_by_product_name(
        self, db_manager: affiliate_database.AffiliateDatabaseManager
    ) -> None:
        """Test search_affiliate_links finds links by product name."""
        results = db_manager.search_affiliate_links("Fire")
        assert len(results) == 1
        assert "Fire" in results[0].product_name

    def test_search_affiliate_links_by_description(
        self, db_manager: affiliate_database.AffiliateDatabaseManager
    ) -> None:
        """Test search_affiliate_links finds links by description."""
        results = db_manager.search_affiliate_links("Alexa")
        assert len(results) == 1

    def test_search_affiliate_links_by_category(
        self, db_manager: affiliate_database.AffiliateDatabaseManager
    ) -> None:
        """Test search_affiliate_links finds links by category."""
        results = db_manager.search_affiliate_links("Electronics")
        assert len(results) == 2

    def test_search_affiliate_links_case_insensitive(
        self, db_manager: affiliate_database.AffiliateDatabaseManager
    ) -> None:
        """Test search_affiliate_links is case insensitive."""
        results = db_manager.search_affiliate_links("FIRE")
        assert len(results) == 1

    def test_search_affiliate_links_no_matches(
        self, db_manager: affiliate_database.AffiliateDatabaseManager
    ) -> None:
        """Test search_affiliate_links with no matches."""
        results = db_manager.search_affiliate_links("nonexistent")
        assert results == []

    def test_search_affiliate_links_performance(self) -> None:
        """Test performance of search_affiliate_links."""
        manager = affiliate_database.AffiliateDatabaseManager(database_url="sqlite:///:memory:")
        for i in range(100):
            manager.add_affiliate_link(
                product_name=f"Product {i}",
                affiliate_url=f"https://amzn.to/{i}",
                product_description=f"Description {i}",
                category=f"Category {i % 10}",
            )
        start_time = time.time()
        results = manager.search_affiliate_links("Product")
        elapsed = time.time() - start_time
        assert elapsed < 1.0  # Should complete in under 1 second
        assert len(results) == 100


class TestAffiliateDatabaseManagerGetAffiliateLinkByProduct:
    """Test cases for get_affiliate_link_by_product() method."""

    @pytest.fixture
    def db_manager(self) -> affiliate_database.AffiliateDatabaseManager:
        """Create an affiliate database manager with test data."""
        manager = affiliate_database.AffiliateDatabaseManager(database_url="sqlite:///:memory:")
        manager.add_affiliate_link(
            product_name="Amazon Fire TV 65\" Omni Mini-LED Series",
            affiliate_url="https://amzn.to/fire",
        )
        manager.add_affiliate_link(
            product_name="iPhone 15 Pro Max",
            affiliate_url="https://amzn.to/iphone",
        )
        return manager

    def test_get_affiliate_link_by_product_exact_match(
        self, db_manager: affiliate_database.AffiliateDatabaseManager
    ) -> None:
        """Test get_affiliate_link_by_product with exact match."""
        result = db_manager.get_affiliate_link_by_product("Amazon Fire TV")
        assert result is not None
        assert "Fire" in result.product_name

    def test_get_affiliate_link_by_product_partial_match(
        self, db_manager: affiliate_database.AffiliateDatabaseManager
    ) -> None:
        """Test get_affiliate_link_by_product with partial match."""
        result = db_manager.get_affiliate_link_by_product("Fire TV")
        assert result is not None

    def test_get_affiliate_link_by_product_case_insensitive(
        self, db_manager: affiliate_database.AffiliateDatabaseManager
    ) -> None:
        """Test get_affiliate_link_by_product is case insensitive."""
        result = db_manager.get_affiliate_link_by_product("FIRE TV")
        assert result is not None

    def test_get_affiliate_link_by_product_no_match(
        self, db_manager: affiliate_database.AffiliateDatabaseManager
    ) -> None:
        """Test get_affiliate_link_by_product with no match."""
        result = db_manager.get_affiliate_link_by_product("Nonexistent Product")
        assert result is None

    def test_get_affiliate_link_by_product_inactive_link(
        self, db_manager: affiliate_database.AffiliateDatabaseManager
    ) -> None:
        """Test get_affiliate_link_by_product ignores inactive links."""
        # Add inactive link
        db_manager.add_affiliate_link(
            product_name="Inactive Product",
            affiliate_url="https://amzn.to/inactive",
            is_active=False,
        )
        result = db_manager.get_affiliate_link_by_product("Inactive")
        assert result is None  # Should not find inactive links

    def test_get_affiliate_link_by_product_performance(self) -> None:
        """Test performance of get_affiliate_link_by_product."""
        manager = affiliate_database.AffiliateDatabaseManager(database_url="sqlite:///:memory:")
        for i in range(100):
            manager.add_affiliate_link(
                product_name=f"Product {i}",
                affiliate_url=f"https://amzn.to/{i}",
            )
        start_time = time.time()
        for _ in range(100):
            _ = manager.get_affiliate_link_by_product("Product 50")
        elapsed = time.time() - start_time
        assert elapsed < 1.0  # Should complete in under 1 second

