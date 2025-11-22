"""
Unit tests for database module.

Tests database operations with comprehensive edge cases, performance metrics,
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
from youtube_product_crew import constants, database


class TestContentURL:
    """Test cases for ContentURL model."""

    def test_content_url_creation(self) -> None:
        """Test ContentURL model creation."""
        url = database.ContentURL(
            url="https://example.com",
            title="Test Title",
            content_type="youtube",
        )
        assert url.url == "https://example.com"
        assert url.title == "Test Title"
        assert url.content_type == "youtube"
        assert url.is_active is True

    def test_content_url_repr(self) -> None:
        """Test ContentURL __repr__ method."""
        url = database.ContentURL(
            url="https://example.com",
            title="Test Title",
            content_type="youtube",
        )
        repr_str = repr(url)
        assert "ContentURL" in repr_str
        assert "Test Title" in repr_str


class TestDatabaseManagerInit:
    """Test cases for DatabaseManager initialization."""

    def test_init_with_default_url(self) -> None:
        """Test DatabaseManager initialization with default URL."""
        with tempfile.TemporaryDirectory() as tmpdir:
            with patch("youtube_product_crew.database.Path") as mock_path:
                mock_path.return_value.parent.parent = Path(tmpdir)
                manager = database.DatabaseManager()
                assert manager.model_class == database.ContentURL
                # Close the database connection to avoid file locking issues on Windows
                manager.engine.dispose()

    def test_init_with_custom_url(self) -> None:
        """Test DatabaseManager initialization with custom URL."""
        db_url = "sqlite:///:memory:"
        manager = database.DatabaseManager(database_url=db_url)
        assert manager.model_class == database.ContentURL


class TestDatabaseManagerAddUrl:
    """Test cases for add_url() method."""

    @pytest.fixture
    def db_manager(self) -> database.DatabaseManager:
        """Create a database manager for testing."""
        return database.DatabaseManager(database_url="sqlite:///:memory:")

    def test_add_url_with_required_fields(self, db_manager: database.DatabaseManager) -> None:
        """Test add_url with required fields only."""
        url = db_manager.add_url(
            url="https://example.com",
            title="Test Title",
        )
        assert url.id is not None
        assert url.url == "https://example.com"
        assert url.title == "Test Title"
        assert url.content_type == constants.CONTENT_TYPE_OTHER

    def test_add_url_with_all_fields(self, db_manager: database.DatabaseManager) -> None:
        """Test add_url with all fields."""
        url = db_manager.add_url(
            url="https://youtube.com/watch?v=123",
            title="YouTube Video",
            keywords="tech, review",
            content_type="youtube",
            description="A tech review video",
        )
        assert url.url == "https://youtube.com/watch?v=123"
        assert url.title == "YouTube Video"
        assert url.keywords == "tech, review"
        assert url.content_type == "youtube"
        assert url.description == "A tech review video"

    def test_add_url_with_different_content_types(
        self, db_manager: database.DatabaseManager
    ) -> None:
        """Test add_url with different content types."""
        youtube_url = db_manager.add_url(
            url="https://youtube.com/video", title="Video", content_type="youtube"
        )
        social_url = db_manager.add_url(
            url="https://twitter.com/post", title="Post", content_type="social"
        )
        assert youtube_url.content_type == "youtube"
        assert social_url.content_type == "social"

    def test_add_url_duplicate_url(self, db_manager: database.DatabaseManager) -> None:
        """Test add_url with duplicate URL raises IntegrityError."""
        db_manager.add_url(url="https://example.com", title="First")
        with pytest.raises(Exception):  # IntegrityError or SQLAlchemyError
            db_manager.add_url(url="https://example.com", title="Second")

    def test_add_url_performance(self, db_manager: database.DatabaseManager) -> None:
        """Test performance of add_url operation."""
        start_time = time.time()
        for i in range(100):
            db_manager.add_url(url=f"https://example.com/{i}", title=f"Title {i}")
        elapsed = time.time() - start_time
        assert elapsed < 2.0  # Should complete in under 2 seconds


class TestDatabaseManagerGetUrls:
    """Test cases for get_urls() method."""

    @pytest.fixture
    def db_manager(self) -> database.DatabaseManager:
        """Create a database manager with test data."""
        manager = database.DatabaseManager(database_url="sqlite:///:memory:")
        manager.add_url(url="https://youtube.com/1", title="Video 1", content_type="youtube")
        manager.add_url(url="https://twitter.com/1", title="Post 1", content_type="social")
        manager.add_url(url="https://example.com/1", title="Other 1", content_type="other")
        return manager

    def test_get_urls_returns_all(self, db_manager: database.DatabaseManager) -> None:
        """Test get_urls returns all URLs."""
        urls = db_manager.get_urls()
        assert len(urls) == 3

    def test_get_urls_filter_by_content_type(
        self, db_manager: database.DatabaseManager
    ) -> None:
        """Test get_urls filters by content type."""
        youtube_urls = db_manager.get_urls(content_type="youtube")
        assert len(youtube_urls) == 1
        assert all(url.content_type == "youtube" for url in youtube_urls)

    def test_get_urls_active_only(self, db_manager: database.DatabaseManager) -> None:
        """Test get_urls with active_only filter."""
        # Add inactive URL
        inactive = db_manager.add_url(
            url="https://example.com/inactive", title="Inactive", is_active=False
        )
        urls = db_manager.get_urls(active_only=True)
        assert len(urls) == 3
        assert all(url.is_active for url in urls)

    def test_get_urls_including_inactive(self, db_manager: database.DatabaseManager) -> None:
        """Test get_urls including inactive URLs."""
        inactive = db_manager.add_url(
            url="https://example.com/inactive", title="Inactive", is_active=False
        )
        urls = db_manager.get_urls(active_only=False)
        assert len(urls) == 4

    def test_get_urls_empty_database(self) -> None:
        """Test get_urls with empty database."""
        manager = database.DatabaseManager(database_url="sqlite:///:memory:")
        urls = manager.get_urls()
        assert urls == []

    def test_get_urls_performance(self) -> None:
        """Test performance of get_urls with many records."""
        manager = database.DatabaseManager(database_url="sqlite:///:memory:")
        for i in range(100):
            manager.add_url(url=f"https://example.com/{i}", title=f"Title {i}")
        start_time = time.time()
        urls = manager.get_urls()
        elapsed = time.time() - start_time
        assert elapsed < 1.0  # Should complete in under 1 second
        assert len(urls) == 100


class TestDatabaseManagerGetUrlById:
    """Test cases for get_url_by_id() method."""

    @pytest.fixture
    def db_manager(self) -> database.DatabaseManager:
        """Create a database manager with test data."""
        manager = database.DatabaseManager(database_url="sqlite:///:memory:")
        return manager

    def test_get_url_by_id_existing(self, db_manager: database.DatabaseManager) -> None:
        """Test get_url_by_id with existing URL."""
        url = db_manager.add_url(url="https://example.com", title="Test")
        found = db_manager.get_url_by_id(url.id)
        assert found is not None
        assert found.id == url.id
        assert found.url == "https://example.com"

    def test_get_url_by_id_nonexistent(self, db_manager: database.DatabaseManager) -> None:
        """Test get_url_by_id with nonexistent ID."""
        found = db_manager.get_url_by_id(999)
        assert found is None


class TestDatabaseManagerUpdateUrl:
    """Test cases for update_url() method."""

    @pytest.fixture
    def db_manager(self) -> database.DatabaseManager:
        """Create a database manager with test data."""
        manager = database.DatabaseManager(database_url="sqlite:///:memory:")
        return manager

    def test_update_url_existing(self, db_manager: database.DatabaseManager) -> None:
        """Test update_url with existing URL."""
        url = db_manager.add_url(url="https://example.com", title="Old Title")
        updated = db_manager.update_url(url.id, title="New Title")
        assert updated is not None
        assert updated.title == "New Title"

    def test_update_url_multiple_fields(
        self, db_manager: database.DatabaseManager
    ) -> None:
        """Test update_url with multiple fields."""
        url = db_manager.add_url(
            url="https://example.com", title="Old", keywords="old keywords"
        )
        updated = db_manager.update_url(
            url.id, title="New", keywords="new keywords", description="New description"
        )
        assert updated is not None
        assert updated.title == "New"
        assert updated.keywords == "new keywords"
        assert updated.description == "New description"

    def test_update_url_nonexistent(self, db_manager: database.DatabaseManager) -> None:
        """Test update_url with nonexistent ID."""
        updated = db_manager.update_url(999, title="New")
        assert updated is None


class TestDatabaseManagerDeleteUrl:
    """Test cases for delete_url() method."""

    @pytest.fixture
    def db_manager(self) -> database.DatabaseManager:
        """Create a database manager with test data."""
        manager = database.DatabaseManager(database_url="sqlite:///:memory:")
        return manager

    def test_delete_url_existing(self, db_manager: database.DatabaseManager) -> None:
        """Test delete_url with existing URL."""
        url = db_manager.add_url(url="https://example.com", title="Test")
        result = db_manager.delete_url(url.id)
        assert result is True
        found = db_manager.get_url_by_id(url.id)
        assert found is None

    def test_delete_url_nonexistent(self, db_manager: database.DatabaseManager) -> None:
        """Test delete_url with nonexistent ID."""
        result = db_manager.delete_url(999)
        assert result is False


class TestDatabaseManagerSearchUrls:
    """Test cases for search_urls() method."""

    @pytest.fixture
    def db_manager(self) -> database.DatabaseManager:
        """Create a database manager with test data."""
        manager = database.DatabaseManager(database_url="sqlite:///:memory:")
        manager.add_url(
            url="https://youtube.com/tech",
            title="Tech Review",
            keywords="tech, gadgets",
            description="A tech review video",
        )
        manager.add_url(
            url="https://youtube.com/cooking",
            title="Cooking Tutorial",
            keywords="cooking, food",
            description="Learn to cook",
        )
        return manager

    def test_search_urls_by_title(self, db_manager: database.DatabaseManager) -> None:
        """Test search_urls finds URLs by title."""
        results = db_manager.search_urls("tech")
        assert len(results) == 1
        assert "tech" in results[0].title.lower()

    def test_search_urls_by_keywords(self, db_manager: database.DatabaseManager) -> None:
        """Test search_urls finds URLs by keywords."""
        results = db_manager.search_urls("gadgets")
        assert len(results) == 1

    def test_search_urls_by_description(
        self, db_manager: database.DatabaseManager
    ) -> None:
        """Test search_urls finds URLs by description."""
        results = db_manager.search_urls("cook")
        assert len(results) == 1

    def test_search_urls_case_insensitive(
        self, db_manager: database.DatabaseManager
    ) -> None:
        """Test search_urls is case insensitive."""
        results = db_manager.search_urls("TECH")
        assert len(results) == 1

    def test_search_urls_no_matches(self, db_manager: database.DatabaseManager) -> None:
        """Test search_urls with no matches."""
        results = db_manager.search_urls("nonexistent")
        assert results == []

    def test_search_urls_performance(self) -> None:
        """Test performance of search_urls."""
        manager = database.DatabaseManager(database_url="sqlite:///:memory:")
        for i in range(100):
            manager.add_url(
                url=f"https://example.com/{i}",
                title=f"Title {i}",
                keywords=f"keyword{i}",
                description=f"Description {i}",
            )
        start_time = time.time()
        results = manager.search_urls("keyword")
        elapsed = time.time() - start_time
        assert elapsed < 1.0  # Should complete in under 1 second
        assert len(results) == 100


class TestDatabaseManagerGetRelevantUrlsForProduct:
    """Test cases for get_relevant_urls_for_product() method."""

    @pytest.fixture
    def db_manager(self) -> database.DatabaseManager:
        """Create a database manager with test data."""
        manager = database.DatabaseManager(database_url="sqlite:///:memory:")
        manager.add_url(
            url="https://youtube.com/fire",
            title="Fire TV Review",
            keywords="fire, tv, amazon",
            description="Review of Amazon Fire TV",
        )
        manager.add_url(
            url="https://youtube.com/tv",
            title="TV Comparison",
            keywords="tv, comparison",
            description="TV comparison video",
        )
        manager.add_url(
            url="https://youtube.com/unrelated",
            title="Unrelated Video",
            keywords="cooking, food",
            description="Cooking tutorial",
        )
        return manager

    def test_get_relevant_urls_finds_matches(
        self, db_manager: database.DatabaseManager
    ) -> None:
        """Test get_relevant_urls_for_product finds relevant URLs."""
        results = db_manager.get_relevant_urls_for_product("Amazon Fire TV")
        assert len(results) >= 1
        # Should find URLs matching "fire", "tv", or "amazon"

    def test_get_relevant_urls_respects_limit(
        self, db_manager: database.DatabaseManager
    ) -> None:
        """Test get_relevant_urls_for_product respects limit."""
        results = db_manager.get_relevant_urls_for_product("TV", limit=1)
        assert len(results) <= 1

    def test_get_relevant_urls_empty_product_name(
        self, db_manager: database.DatabaseManager
    ) -> None:
        """Test get_relevant_urls_for_product with empty product name."""
        with pytest.raises(ValueError, match="Product name cannot be empty"):
            db_manager.get_relevant_urls_for_product("")

    def test_get_relevant_urls_whitespace_only(
        self, db_manager: database.DatabaseManager
    ) -> None:
        """Test get_relevant_urls_for_product with whitespace-only name."""
        with pytest.raises(ValueError, match="Product name cannot be empty"):
            db_manager.get_relevant_urls_for_product("   ")

    def test_get_relevant_urls_no_matches(
        self, db_manager: database.DatabaseManager
    ) -> None:
        """Test get_relevant_urls_for_product with no matches."""
        results = db_manager.get_relevant_urls_for_product("Nonexistent Product XYZ")
        assert results == []

    def test_get_relevant_urls_performance(self) -> None:
        """Test performance of get_relevant_urls_for_product."""
        manager = database.DatabaseManager(database_url="sqlite:///:memory:")
        for i in range(100):
            manager.add_url(
                url=f"https://example.com/{i}",
                title=f"Product {i} Review",
                keywords=f"product, {i}",
                description=f"Review of product {i}",
            )
        start_time = time.time()
        results = manager.get_relevant_urls_for_product("Product Review", limit=10)
        elapsed = time.time() - start_time
        assert elapsed < 1.0  # Should complete in under 1 second
        assert len(results) <= 10

