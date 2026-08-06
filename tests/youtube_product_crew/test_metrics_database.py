"""
Tests for the metrics database module.

This module tests the MetricsDBManager class and database operations
for execution and task performance metrics tracking.
"""

# Standard library imports
from datetime import UTC, datetime, timedelta

# Third-party imports
import pytest

# Local application imports
from src.youtube_product_crew.metrics_database import MetricsDBManager


class TestMetricsDBManagerInitialization:
    """Test suite for MetricsDBManager initialization."""

    def test_initialization_with_path(self, tmp_path):
        """Test initialization with explicit database path."""
        db_path = tmp_path / "test_metrics.db"
        db_manager = MetricsDBManager(db_path)

        assert db_path.exists()
        assert db_manager.model_class.__name__ == "ExecutionMetric"

    def test_initialization_default_path(self):
        """Test initialization with default path."""
        db_manager = MetricsDBManager()
        assert db_manager.model_class.__name__ == "ExecutionMetric"


class TestMetricsDBManagerCRUD:
    """Test suite for basic CRUD operations."""

    @pytest.fixture
    def db_manager(self, tmp_path):
        """Create a temporary database manager for testing."""
        db_path = tmp_path / "test_metrics.db"
        return MetricsDBManager(db_path)

    def test_add_execution_metric(self, db_manager):
        """Test adding an execution metric."""
        start = datetime.now(UTC)
        end = start + timedelta(seconds=12.5)

        metric = db_manager.add_execution_metric(
            execution_id="exec_test_001",
            product_name="Test Product",
            duration=12.5,
            success=True,
            start_time=start,
            end_time=end,
            cache_hit=True,
            cache_hit_rate=50.0,
            total_tasks=3,
            completed_tasks=3,
            failed_tasks=0,
        )

        assert metric.id is not None
        assert metric.execution_id == "exec_test_001"
        assert metric.product_name == "Test Product"
        assert metric.total_duration_seconds == 12.5
        assert metric.success is True
        assert metric.cache_hit is True
        assert metric.cache_hit_rate == 50.0
        assert metric.total_tasks == 3

    def test_add_task_metric(self, db_manager):
        """Test adding a task metric."""
        start = datetime.now(UTC)
        end = start + timedelta(seconds=3.0)

        task = db_manager.add_task_metric(
            execution_id="exec_test_002",
            task_name="Research",
            duration=3.0,
            success=True,
            start_time=start,
            end_time=end,
            agent_name="Researcher",
        )

        assert task.id is not None
        assert task.execution_id == "exec_test_002"
        assert task.task_name == "Research"
        assert task.duration_seconds == 3.0
        assert task.agent_name == "Researcher"

    def test_get_execution_metric_found(self, db_manager):
        """Test getting an execution metric that exists."""
        start = datetime.now(UTC)
        end = start + timedelta(seconds=5.0)

        db_manager.add_execution_metric(
            execution_id="exec_test_003",
            product_name="Test Product",
            duration=5.0,
            success=True,
            start_time=start,
            end_time=end,
        )

        result = db_manager.get_execution_metric("exec_test_003")
        assert result is not None
        assert result.execution_id == "exec_test_003"

    def test_get_execution_metric_not_found(self, db_manager):
        """Test getting an execution metric that doesn't exist."""
        result = db_manager.get_execution_metric("nonexistent")
        assert result is None

    def test_get_task_metrics(self, db_manager):
        """Test getting all task metrics for an execution."""
        execution_id = "exec_test_004"
        start = datetime.now(UTC)

        db_manager.add_task_metric(
            execution_id=execution_id,
            task_name="Research",
            duration=2.0,
            success=True,
            start_time=start,
            end_time=start + timedelta(seconds=2.0),
        )

        db_manager.add_task_metric(
            execution_id=execution_id,
            task_name="Write",
            duration=4.0,
            success=True,
            start_time=start + timedelta(seconds=2.0),
            end_time=start + timedelta(seconds=6.0),
        )

        tasks = db_manager.get_task_metrics(execution_id)
        assert len(tasks) == 2
        assert all(t.execution_id == execution_id for t in tasks)
        # Ordered by start_time ascending
        assert tasks[0].task_name == "Research"
        assert tasks[1].task_name == "Write"

    def test_get_product_metrics(self, db_manager):
        """Test getting all execution metrics for a product."""
        product_name = "Test Product Alpha"
        start = datetime.now(UTC)

        db_manager.add_execution_metric(
            execution_id="exec_test_005",
            product_name=product_name,
            duration=10.0,
            success=True,
            start_time=start,
            end_time=start + timedelta(seconds=10.0),
        )

        db_manager.add_execution_metric(
            execution_id="exec_test_006",
            product_name=product_name,
            duration=20.0,
            success=False,
            start_time=start,
            end_time=start + timedelta(seconds=20.0),
        )

        results = db_manager.get_product_metrics(product_name)
        assert len(results) == 2
        assert all(r.product_name == product_name for r in results)


class TestMetricsDBManagerAggregates:
    """Test suite for aggregate metric calculations."""

    @pytest.fixture
    def db_manager(self, tmp_path):
        """Create a temporary database manager for testing."""
        db_path = tmp_path / "test_metrics.db"
        return MetricsDBManager(db_path)

    def _add_execution(
        self,
        db_manager,
        execution_id,
        product_name="Test Product",
        success=True,
        cache_hit=False,
        duration=10.0,
    ):
        start = datetime.now(UTC)
        return db_manager.add_execution_metric(
            execution_id=execution_id,
            product_name=product_name,
            duration=duration,
            success=success,
            start_time=start,
            end_time=start + timedelta(seconds=duration),
            cache_hit=cache_hit,
        )

    def test_get_success_rate(self, db_manager):
        """Test success rate calculation across all executions."""
        self._add_execution(db_manager, "exec_sr_1", success=True)
        self._add_execution(db_manager, "exec_sr_2", success=True)
        self._add_execution(db_manager, "exec_sr_3", success=False)

        rate = db_manager.get_success_rate()
        assert abs(rate - (2 / 3 * 100)) < 0.0001

    def test_get_success_rate_filtered_by_product(self, db_manager):
        """Test success rate calculation filtered by product name."""
        self._add_execution(db_manager, "exec_sr_4", product_name="Product A", success=True)
        self._add_execution(db_manager, "exec_sr_5", product_name="Product B", success=False)

        rate = db_manager.get_success_rate(product_name="Product A")
        assert abs(rate - 100.0) < 0.0001

    def test_get_success_rate_empty_database(self, db_manager):
        """Test success rate returns 0.0 for an empty database."""
        assert db_manager.get_success_rate() == 0.0

    def test_get_average_duration(self, db_manager):
        """Test average duration calculation."""
        self._add_execution(db_manager, "exec_ad_1", duration=10.0)
        self._add_execution(db_manager, "exec_ad_2", duration=20.0)

        average = db_manager.get_average_duration()
        assert abs(average - 15.0) < 0.0001

    def test_get_average_duration_empty_database(self, db_manager):
        """Test average duration returns 0.0 for an empty database."""
        assert db_manager.get_average_duration() == 0.0

    def test_get_cache_hit_rate(self, db_manager):
        """Test cache hit rate calculation."""
        self._add_execution(db_manager, "exec_chr_1", cache_hit=True)
        self._add_execution(db_manager, "exec_chr_2", cache_hit=True)
        self._add_execution(db_manager, "exec_chr_3", cache_hit=False)
        self._add_execution(db_manager, "exec_chr_4", cache_hit=False)

        rate = db_manager.get_cache_hit_rate()
        assert abs(rate - 50.0) < 0.0001

    def test_get_cache_hit_rate_empty_database(self, db_manager):
        """Test cache hit rate returns 0.0 for an empty database."""
        assert db_manager.get_cache_hit_rate() == 0.0

    def test_get_task_performance_with_data(self, db_manager):
        """Test task performance statistics with data present."""
        start = datetime.now(UTC)

        db_manager.add_task_metric(
            execution_id="exec_tp_1",
            task_name="Research",
            duration=5.0,
            success=True,
            start_time=start,
            end_time=start + timedelta(seconds=5.0),
        )

        db_manager.add_task_metric(
            execution_id="exec_tp_2",
            task_name="Research",
            duration=15.0,
            success=False,
            start_time=start,
            end_time=start + timedelta(seconds=15.0),
        )

        stats = db_manager.get_task_performance("Research")

        assert stats["total_executions"] == 2
        assert stats["successful_executions"] == 1
        assert stats["failed_executions"] == 1
        assert abs(stats["success_rate"] - 50.0) < 0.0001
        assert abs(stats["average_duration"] - 10.0) < 0.0001
        assert abs(stats["min_duration"] - 5.0) < 0.0001
        assert abs(stats["max_duration"] - 15.0) < 0.0001

    def test_get_task_performance_no_matches(self, db_manager):
        """Test task performance returns zeroed dict when no tasks match."""
        stats = db_manager.get_task_performance("Nonexistent Task")

        assert stats == {
            "total_executions": 0,
            "successful_executions": 0,
            "failed_executions": 0,
            "success_rate": 0.0,
            "average_duration": 0.0,
            "min_duration": 0.0,
            "max_duration": 0.0,
        }


class TestMetricsDBManagerTimeBasedQueries:
    """Test suite for time-based and ordering queries."""

    @pytest.fixture
    def db_manager(self, tmp_path):
        """Create a temporary database manager for testing."""
        db_path = tmp_path / "test_metrics.db"
        return MetricsDBManager(db_path)

    def test_get_recent_executions_ordering(self, db_manager):
        """Test that recent executions are ordered most-recent-first."""
        base = datetime.now(UTC)

        for i in range(5):
            db_manager.add_execution_metric(
                execution_id=f"exec_recent_{i:03d}",
                product_name=f"Product {i}",
                duration=1.0,
                success=True,
                start_time=base,
                end_time=base + timedelta(seconds=1.0),
                created_at=base + timedelta(seconds=i),
            )

        results = db_manager.get_recent_executions(limit=10)
        assert len(results) == 5
        for i in range(len(results) - 1):
            assert results[i].created_at >= results[i + 1].created_at

    def test_get_daily_metrics_with_data(self, db_manager):
        """Test daily metrics calculation with data for today."""
        start = datetime.now(UTC)

        db_manager.add_execution_metric(
            execution_id="exec_daily_1",
            product_name="Test Product",
            duration=10.0,
            success=True,
            start_time=start,
            end_time=start + timedelta(seconds=10.0),
            cache_hit=True,
        )

        db_manager.add_execution_metric(
            execution_id="exec_daily_2",
            product_name="Test Product",
            duration=20.0,
            success=False,
            start_time=start,
            end_time=start + timedelta(seconds=20.0),
            cache_hit=False,
        )

        metrics = db_manager.get_daily_metrics()

        assert metrics["total_executions"] == 2
        assert metrics["successful_executions"] == 1
        assert metrics["failed_executions"] == 1
        assert abs(metrics["success_rate"] - 50.0) < 0.0001
        assert abs(metrics["total_duration"] - 30.0) < 0.0001
        assert abs(metrics["average_duration"] - 15.0) < 0.0001
        assert metrics["cache_hits"] == 1
        assert abs(metrics["cache_hit_rate"] - 50.0) < 0.0001

    def test_get_daily_metrics_empty_day(self, db_manager):
        """Test daily metrics returns zeroed dict for a day with no data."""
        past_date = datetime(2020, 1, 1, tzinfo=UTC)

        metrics = db_manager.get_daily_metrics(date=past_date)

        assert metrics == {
            "date": past_date.date(),
            "total_executions": 0,
            "successful_executions": 0,
            "failed_executions": 0,
            "success_rate": 0.0,
            "total_duration": 0.0,
            "average_duration": 0.0,
            "cache_hits": 0,
            "cache_hit_rate": 0.0,
        }

    def test_get_monthly_metrics_current_month(self, db_manager):
        """Test monthly metrics calculation for the current month."""
        now = datetime.now(UTC)
        start = now

        db_manager.add_execution_metric(
            execution_id="exec_monthly_1",
            product_name="Test Product",
            duration=30.0,
            success=True,
            start_time=start,
            end_time=start + timedelta(seconds=30.0),
        )

        metrics = db_manager.get_monthly_metrics(now.year, now.month)

        assert metrics["year"] == now.year
        assert metrics["month"] == now.month
        assert metrics["total_executions"] == 1
        assert abs(metrics["total_duration"] - 30.0) < 0.0001

    def test_get_monthly_metrics_december_rollover(self, db_manager):
        """Test that December correctly rolls over to January of the next year."""
        metrics = db_manager.get_monthly_metrics(year=2020, month=12)

        assert metrics["year"] == 2020
        assert metrics["month"] == 12
        assert metrics["total_executions"] == 0

    def test_get_monthly_metrics_invalid_month(self, db_manager):
        """Test that an invalid month raises ValueError."""
        with pytest.raises(ValueError, match="Month must be between 1 and 12"):
            db_manager.get_monthly_metrics(2024, 13)

        with pytest.raises(ValueError, match="Month must be between 1 and 12"):
            db_manager.get_monthly_metrics(2024, -1)

    def test_get_slowest_executions(self, db_manager):
        """Test that slowest executions are ordered by duration descending."""
        start = datetime.now(UTC)

        for i, duration in enumerate([5.0, 50.0, 25.0]):
            db_manager.add_execution_metric(
                execution_id=f"exec_slow_{i}",
                product_name="Test Product",
                duration=duration,
                success=True,
                start_time=start,
                end_time=start + timedelta(seconds=duration),
            )

        results = db_manager.get_slowest_executions(limit=10)
        durations = [r.total_duration_seconds for r in results]
        assert durations == sorted(durations, reverse=True)
        assert durations[0] == 50.0

    def test_get_fastest_executions(self, db_manager):
        """Test that fastest executions are ordered by duration ascending."""
        start = datetime.now(UTC)

        for i, duration in enumerate([5.0, 50.0, 25.0]):
            db_manager.add_execution_metric(
                execution_id=f"exec_fast_{i}",
                product_name="Test Product",
                duration=duration,
                success=True,
                start_time=start,
                end_time=start + timedelta(seconds=duration),
            )

        results = db_manager.get_fastest_executions(limit=10)
        durations = [r.total_duration_seconds for r in results]
        assert durations == sorted(durations)
        assert durations[0] == 5.0


class TestMetricsDBManagerEdgeCases:
    """Test edge cases and error conditions."""

    def test_empty_database_queries(self, tmp_path):
        """Test queries on an empty database."""
        db_path = tmp_path / "test_empty.db"
        db_manager = MetricsDBManager(db_path)

        assert db_manager.get_execution_metric("nonexistent") is None
        assert db_manager.get_task_metrics("nonexistent") == []
        assert db_manager.get_product_metrics("nonexistent") == []
        assert db_manager.get_success_rate() == 0.0
        assert db_manager.get_average_duration() == 0.0
        assert db_manager.get_cache_hit_rate() == 0.0
        assert db_manager.get_recent_executions() == []
        assert db_manager.get_slowest_executions() == []
        assert db_manager.get_fastest_executions() == []

    def test_large_number_of_records(self, tmp_path):
        """Test performance and correctness with a large number of records."""
        db_path = tmp_path / "test_large.db"
        db_manager = MetricsDBManager(db_path)
        start = datetime.now(UTC)

        for i in range(500):
            db_manager.add_execution_metric(
                execution_id=f"exec_{i:04d}",
                product_name=f"Product {i % 10}",
                duration=1.0 * (i + 1),
                success=(i % 2 == 0),
                start_time=start,
                end_time=start + timedelta(seconds=1.0 * (i + 1)),
            )

        assert db_manager.get_success_rate() != 0.0

        recent = db_manager.get_recent_executions(limit=10)
        assert len(recent) == 10

        slowest = db_manager.get_slowest_executions(limit=5)
        assert len(slowest) == 5
