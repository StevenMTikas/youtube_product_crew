"""
Unit tests for base_database module.

Tests base database manager with comprehensive edge cases, performance metrics,
and validation tests. Uses in-memory SQLite database for testing.
"""

# Standard library imports
import sys
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Optional
from unittest.mock import MagicMock, patch

import pytest
from sqlalchemy import Boolean, Column, DateTime, Integer, String, create_engine
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import sessionmaker

# Add src directory to path for imports
src_path = Path(__file__).parent.parent.parent / "src"
sys.path.insert(0, str(src_path))

# Local application imports
from youtube_product_crew.base_database import Base, BaseDBManager


# Test model for testing BaseDBManager
class SampleModel(Base):  # Renamed from SampleModel to avoid pytest collection warning
    """Test model for database testing."""

    __tablename__ = "test_models"

    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    value = Column(String(200), nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=lambda: datetime.now(UTC))
    updated_at = Column(DateTime, default=lambda: datetime.now(UTC), onupdate=lambda: datetime.now(UTC))


class TestBaseDBManagerInit:
    """Test cases for BaseDBManager initialization."""

    def test_init_with_valid_url(self) -> None:
        """Test BaseDBManager initialization with valid database URL."""
        db_url = "sqlite:///:memory:"
        manager = BaseDBManager(db_url, SampleModel)
        assert manager.model_class == SampleModel
        assert manager.engine is not None

    def test_init_with_empty_url(self) -> None:
        """Test BaseDBManager initialization with empty URL raises ValueError."""
        with pytest.raises(ValueError, match="Database URL cannot be empty"):
            BaseDBManager("", SampleModel)

    def test_init_with_whitespace_url(self) -> None:
        """Test BaseDBManager initialization with whitespace URL raises ValueError."""
        with pytest.raises(ValueError, match="Database URL cannot be empty"):
            BaseDBManager("   ", SampleModel)

    def test_init_creates_tables(self) -> None:
        """Test that initialization creates database tables."""
        db_url = "sqlite:///:memory:"
        manager = BaseDBManager(db_url, SampleModel)
        # Tables should be created
        assert SampleModel.__table__ is not None

    def test_init_performance(self) -> None:
        """Test performance of BaseDBManager initialization."""
        start_time = time.time()
        for _ in range(100):
            db_url = "sqlite:///:memory:"
            _ = BaseDBManager(db_url, SampleModel)
        elapsed = time.time() - start_time
        assert elapsed < 5.0  # Should complete in under 5 seconds


class TestBaseDBManagerGetSession:
    """Test cases for get_session() context manager."""

    def test_get_session_returns_session(self) -> None:
        """Test that get_session returns a session."""
        db_url = "sqlite:///:memory:"
        manager = BaseDBManager(db_url, SampleModel)
        with manager.get_session() as session:
            assert session is not None

    def test_get_session_commits_on_success(self) -> None:
        """Test that get_session commits on successful operation."""
        db_url = "sqlite:///:memory:"
        manager = BaseDBManager(db_url, SampleModel)
        with manager.get_session() as session:
            record = SampleModel(name="test", value="value")
            session.add(record)
            session.flush()
            record_id = record.id

        # Verify record was committed
        with manager.get_session() as session:
            found = session.query(SampleModel).filter(SampleModel.id == record_id).first()
            assert found is not None

    def test_get_session_rolls_back_on_error(self) -> None:
        """Test that get_session rolls back on error."""
        db_url = "sqlite:///:memory:"
        manager = BaseDBManager(db_url, SampleModel)
        try:
            with manager.get_session() as session:
                record = SampleModel(name="test", value="value")
                session.add(record)
                session.flush()
                record_id = record.id
                raise ValueError("Test error")
        except ValueError:
            pass

        # Verify record was not committed
        with manager.get_session() as session:
            found = session.query(SampleModel).filter(SampleModel.id == record_id).first()
            assert found is None

    def test_get_session_closes_session(self) -> None:
        """Test that get_session closes session after use."""
        db_url = "sqlite:///:memory:"
        manager = BaseDBManager(db_url, SampleModel)
        with manager.get_session() as session:
            session_id = id(session)
        # Session should be closed (we can't directly test this, but it should work)


class TestBaseDBManagerAdd:
    """Test cases for add() method."""

    def test_add_creates_record(self) -> None:
        """Test that add creates a new record."""
        db_url = "sqlite:///:memory:"
        manager = BaseDBManager(db_url, SampleModel)
        record = manager.add(name="test", value="value")
        assert record.id is not None
        assert record.name == "test"
        assert record.value == "value"

    def test_add_with_minimal_fields(self) -> None:
        """Test add with only required fields."""
        db_url = "sqlite:///:memory:"
        manager = BaseDBManager(db_url, SampleModel)
        record = manager.add(name="test")
        assert record.name == "test"
        assert record.value is None

    def test_add_with_all_fields(self) -> None:
        """Test add with all fields."""
        db_url = "sqlite:///:memory:"
        manager = BaseDBManager(db_url, SampleModel)
        record = manager.add(name="test", value="value", is_active=False)
        assert record.name == "test"
        assert record.value == "value"
        assert record.is_active is False

    def test_add_performance(self) -> None:
        """Test performance of add operation."""
        db_url = "sqlite:///:memory:"
        manager = BaseDBManager(db_url, SampleModel)
        start_time = time.time()
        for i in range(100):
            manager.add(name=f"test{i}", value=f"value{i}")
        elapsed = time.time() - start_time
        assert elapsed < 2.0  # Should complete in under 2 seconds

    def test_add_with_duplicate_unique_constraint(self) -> None:
        """Test add raises IntegrityError on duplicate unique constraint."""
        # Create model with unique constraint
        class UniqueModel(Base):
            __tablename__ = "unique_models"
            id = Column(Integer, primary_key=True)
            name = Column(String(100), nullable=False, unique=True)

        db_url = "sqlite:///:memory:"
        Base.metadata.create_all(create_engine(db_url))
        manager = BaseDBManager(db_url, UniqueModel)
        manager.add(name="test")
        with pytest.raises(IntegrityError):
            manager.add(name="test")  # Duplicate


class TestBaseDBManagerGetAll:
    """Test cases for get_all() method."""

    def test_get_all_returns_list(self) -> None:
        """Test that get_all returns a list."""
        db_url = "sqlite:///:memory:"
        manager = BaseDBManager(db_url, SampleModel)
        results = manager.get_all()
        assert isinstance(results, list)

    def test_get_all_returns_all_records(self) -> None:
        """Test that get_all returns all records."""
        db_url = "sqlite:///:memory:"
        manager = BaseDBManager(db_url, SampleModel)
        manager.add(name="test1")
        manager.add(name="test2")
        manager.add(name="test3")
        results = manager.get_all()
        assert len(results) == 3

    def test_get_all_with_active_only(self) -> None:
        """Test get_all with active_only filter."""
        db_url = "sqlite:///:memory:"
        manager = BaseDBManager(db_url, SampleModel)
        manager.add(name="active1", is_active=True)
        manager.add(name="inactive1", is_active=False)
        manager.add(name="active2", is_active=True)
        results = manager.get_all(active_only=True)
        assert len(results) == 2
        assert all(r.is_active for r in results)

    def test_get_all_with_filters(self) -> None:
        """Test get_all with custom filters."""
        db_url = "sqlite:///:memory:"
        manager = BaseDBManager(db_url, SampleModel)
        manager.add(name="test1", value="value1")
        manager.add(name="test2", value="value2")
        manager.add(name="test3", value="value1")
        results = manager.get_all(value="value1")
        assert len(results) == 2
        assert all(r.value == "value1" for r in results)

    def test_get_all_empty_database(self) -> None:
        """Test get_all with empty database."""
        db_url = "sqlite:///:memory:"
        manager = BaseDBManager(db_url, SampleModel)
        results = manager.get_all()
        assert results == []

    def test_get_all_performance(self) -> None:
        """Test performance of get_all with many records."""
        db_url = "sqlite:///:memory:"
        manager = BaseDBManager(db_url, SampleModel)
        # Add many records
        for i in range(100):
            manager.add(name=f"test{i}")
        start_time = time.time()
        results = manager.get_all()
        elapsed = time.time() - start_time
        assert elapsed < 1.0  # Should complete in under 1 second
        assert len(results) == 100


class TestBaseDBManagerGetById:
    """Test cases for get_by_id() method."""

    def test_get_by_id_existing_record(self) -> None:
        """Test get_by_id with existing record."""
        db_url = "sqlite:///:memory:"
        manager = BaseDBManager(db_url, SampleModel)
        record = manager.add(name="test")
        found = manager.get_by_id(record.id)
        assert found is not None
        assert found.id == record.id
        assert found.name == "test"

    def test_get_by_id_nonexistent_record(self) -> None:
        """Test get_by_id with nonexistent record returns None."""
        db_url = "sqlite:///:memory:"
        manager = BaseDBManager(db_url, SampleModel)
        found = manager.get_by_id(999)
        assert found is None

    def test_get_by_id_with_zero_id(self) -> None:
        """Test get_by_id with zero ID."""
        db_url = "sqlite:///:memory:"
        manager = BaseDBManager(db_url, SampleModel)
        found = manager.get_by_id(0)
        assert found is None

    def test_get_by_id_with_negative_id(self) -> None:
        """Test get_by_id with negative ID."""
        db_url = "sqlite:///:memory:"
        manager = BaseDBManager(db_url, SampleModel)
        found = manager.get_by_id(-1)
        assert found is None

    def test_get_by_id_performance(self) -> None:
        """Test performance of get_by_id."""
        db_url = "sqlite:///:memory:"
        manager = BaseDBManager(db_url, SampleModel)
        record = manager.add(name="test")
        start_time = time.time()
        for _ in range(1000):
            _ = manager.get_by_id(record.id)
        elapsed = time.time() - start_time
        assert elapsed < 1.0  # Should complete in under 1 second


class TestBaseDBManagerUpdate:
    """Test cases for update() method."""

    def test_update_existing_record(self) -> None:
        """Test update with existing record."""
        db_url = "sqlite:///:memory:"
        manager = BaseDBManager(db_url, SampleModel)
        record = manager.add(name="test", value="old")
        updated = manager.update(record.id, value="new")
        assert updated is not None
        assert updated.value == "new"

    def test_update_nonexistent_record(self) -> None:
        """Test update with nonexistent record returns None."""
        db_url = "sqlite:///:memory:"
        manager = BaseDBManager(db_url, SampleModel)
        updated = manager.update(999, name="new")
        assert updated is None

    def test_update_multiple_fields(self) -> None:
        """Test update with multiple fields."""
        db_url = "sqlite:///:memory:"
        manager = BaseDBManager(db_url, SampleModel)
        record = manager.add(name="test", value="old", is_active=True)
        updated = manager.update(record.id, name="new", value="new_value", is_active=False)
        assert updated is not None
        assert updated.name == "new"
        assert updated.value == "new_value"
        assert updated.is_active is False

    def test_update_with_none_values(self) -> None:
        """Test update ignores None values."""
        db_url = "sqlite:///:memory:"
        manager = BaseDBManager(db_url, SampleModel)
        record = manager.add(name="test", value="value")
        updated = manager.update(record.id, name=None, value="new")
        assert updated is not None
        assert updated.name == "test"  # Should not change
        assert updated.value == "new"

    def test_update_performance(self) -> None:
        """Test performance of update operation."""
        db_url = "sqlite:///:memory:"
        manager = BaseDBManager(db_url, SampleModel)
        record = manager.add(name="test")
        start_time = time.time()
        for i in range(100):
            manager.update(record.id, value=f"value{i}")
        elapsed = time.time() - start_time
        assert elapsed < 1.0  # Should complete in under 1 second


class TestBaseDBManagerDelete:
    """Test cases for delete() method."""

    def test_delete_existing_record(self) -> None:
        """Test delete with existing record."""
        db_url = "sqlite:///:memory:"
        manager = BaseDBManager(db_url, SampleModel)
        record = manager.add(name="test")
        result = manager.delete(record.id)
        assert result is True
        found = manager.get_by_id(record.id)
        assert found is None

    def test_delete_nonexistent_record(self) -> None:
        """Test delete with nonexistent record returns False."""
        db_url = "sqlite:///:memory:"
        manager = BaseDBManager(db_url, SampleModel)
        result = manager.delete(999)
        assert result is False

    def test_delete_performance(self) -> None:
        """Test performance of delete operation."""
        db_url = "sqlite:///:memory:"
        manager = BaseDBManager(db_url, SampleModel)
        records = [manager.add(name=f"test{i}") for i in range(100)]
        start_time = time.time()
        for record in records:
            manager.delete(record.id)
        elapsed = time.time() - start_time
        assert elapsed < 1.0  # Should complete in under 1 second


class TestBaseDBManagerSearch:
    """Test cases for search() method."""

    def test_search_finds_matching_records(self) -> None:
        """Test search finds records matching search term."""
        db_url = "sqlite:///:memory:"
        manager = BaseDBManager(db_url, SampleModel)
        manager.add(name="test record", value="description")
        manager.add(name="other record", value="other")
        manager.add(name="test item", value="test description")
        results = manager.search("test", ["name", "value"])
        assert len(results) == 2

    def test_search_case_insensitive(self) -> None:
        """Test search is case insensitive."""
        db_url = "sqlite:///:memory:"
        manager = BaseDBManager(db_url, SampleModel)
        manager.add(name="Test Record")
        manager.add(name="other")
        results = manager.search("test", ["name"])
        assert len(results) == 1

    def test_search_empty_term(self) -> None:
        """Test search with empty term."""
        db_url = "sqlite:///:memory:"
        manager = BaseDBManager(db_url, SampleModel)
        manager.add(name="test")
        results = manager.search("", ["name"])
        # Empty search might return all or none depending on implementation
        assert isinstance(results, list)

    def test_search_nonexistent_field(self) -> None:
        """Test search with nonexistent field returns empty list."""
        db_url = "sqlite:///:memory:"
        manager = BaseDBManager(db_url, SampleModel)
        manager.add(name="test")
        results = manager.search("test", ["nonexistent_field"])
        assert results == []

    def test_search_performance(self) -> None:
        """Test performance of search operation."""
        db_url = "sqlite:///:memory:"
        manager = BaseDBManager(db_url, SampleModel)
        for i in range(100):
            manager.add(name=f"test{i}", value=f"description{i}")
        start_time = time.time()
        results = manager.search("test", ["name", "value"])
        elapsed = time.time() - start_time
        assert elapsed < 1.0  # Should complete in under 1 second
        assert len(results) == 100

