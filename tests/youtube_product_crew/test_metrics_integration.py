"""
Tests for the metrics integration module.

This module tests ExecutionMetricsContext, TaskTimer, and the manual
metric creation / estimation utilities used during crew execution.
"""

# Standard library imports
from datetime import UTC, datetime, timedelta

# Third-party imports
import pytest

# Local application imports
from src.youtube_product_crew.metrics_database import MetricsDBManager
from src.youtube_product_crew.metrics_integration import (
    ExecutionMetricsContext,
    TaskTimer,
    create_manual_execution_metric,
    estimate_execution_time,
)


@pytest.fixture
def redirected_db(tmp_path, monkeypatch):
    """Redirect MetricsDBManager() calls inside metrics_integration to a temp DB."""
    db_manager = MetricsDBManager(tmp_path / "test_metrics.db")
    monkeypatch.setattr(
        "src.youtube_product_crew.metrics_integration.MetricsDBManager",
        lambda *args, **kwargs: db_manager,
    )
    return db_manager


class TestExecutionMetricsContext:
    """Test suite for ExecutionMetricsContext class."""

    def test_init_generates_execution_id_when_not_provided(self, redirected_db):
        """Test that an execution ID is auto-generated when not supplied."""
        context = ExecutionMetricsContext("Test Product")

        assert context.product_name == "Test Product"
        assert context.execution_id.startswith("exec_")
        assert context.collector is not None
        assert context.db_manager is not None

    def test_init_uses_provided_execution_id(self, redirected_db):
        """Test that an explicitly provided execution ID is used as-is."""
        context = ExecutionMetricsContext("Test Product", execution_id="custom_id_123")

        assert context.execution_id == "custom_id_123"

    def test_generate_execution_id_format(self):
        """Test execution ID format."""
        exec_id = ExecutionMetricsContext._generate_execution_id()

        parts = exec_id.split("_")
        assert len(parts) == 4
        assert parts[0] == "exec"
        assert len(parts[1]) == 8  # YYYYMMDD
        assert len(parts[2]) == 6  # HHMMSS
        assert len(parts[3]) == 8  # UUID part

    def test_generate_execution_id_uniqueness(self):
        """Test that execution IDs are unique."""
        ids = {ExecutionMetricsContext._generate_execution_id() for _ in range(100)}
        assert len(ids) == 100

    def test_start_and_end_task_records_duration(self, redirected_db):
        """Test that starting and ending a task records its duration."""
        context = ExecutionMetricsContext("Test Product")

        context.start_task("Research")
        context.end_task("Research", success=True)

        assert "Research" in context.task_times
        assert context.task_times["Research"] >= 0
        assert context.task_statuses["Research"] is True

    def test_end_task_without_start_is_noop(self, redirected_db):
        """Test that ending a task that was never started doesn't record a duration."""
        context = ExecutionMetricsContext("Test Product")

        context.end_task("Never Started", success=False, error_message="oops")

        assert "Never Started" not in context.task_times
        # Status is still recorded even though no duration was captured
        assert context.task_statuses["Never Started"] is False

    def test_end_task_records_error_message_on_failure(self, redirected_db):
        """Test that a failed task's error message is captured."""
        context = ExecutionMetricsContext("Test Product")

        context.start_task("Research")
        context.end_task("Research", success=False, error_message="network timeout")

        assert context.task_errors["Research"] == "network timeout"

    def test_set_cache_metrics(self, redirected_db):
        """Test setting cache performance metrics."""
        context = ExecutionMetricsContext("Test Product")

        context.set_cache_metrics(cache_hit=True, cache_hit_rate=75.0)

        assert context.cache_hit is True
        assert context.cache_hit_rate == 75.0

    def test_complete_execution(self, redirected_db):
        """Test marking execution as complete."""
        context = ExecutionMetricsContext("Test Product")

        context.complete_execution(success=True)

        assert context.success is True
        assert context.end_time is not None

    def test_save_metrics_returns_true_on_success(self, redirected_db):
        """Test that save_metrics persists records and returns True."""
        context = ExecutionMetricsContext("Test Product")
        context.start_task("Research")
        context.end_task("Research", success=True)
        context.complete_execution(success=True)

        assert context.save_metrics() is True

        saved = redirected_db.get_execution_metric(context.execution_id)
        assert saved is not None
        assert saved.product_name == "Test Product"

        saved_tasks = redirected_db.get_task_metrics(context.execution_id)
        assert len(saved_tasks) == 1
        assert saved_tasks[0].task_name == "Research"

    def test_save_metrics_returns_false_on_internal_exception(self, redirected_db, monkeypatch):
        """Test that save_metrics swallows exceptions and returns False."""
        context = ExecutionMetricsContext("Test Product")
        context.complete_execution(success=True)

        def raise_error(**kwargs):
            raise RuntimeError("db failure")

        monkeypatch.setattr(context.db_manager, "add_execution_metric", raise_error)

        assert context.save_metrics() is False

    def test_get_summary_contains_expected_keys(self, redirected_db):
        """Test that get_summary returns all expected fields with valid timestamps."""
        context = ExecutionMetricsContext("Test Product")
        context.start_task("Research")
        context.end_task("Research", success=True)
        context.complete_execution(success=True)

        summary = context.get_summary()

        expected_keys = {
            "execution_id", "product_name", "duration", "success",
            "start_time", "end_time", "total_tasks", "completed_tasks",
            "failed_tasks", "task_times", "cache_hit", "cache_hit_rate",
            "error_message",
        }
        assert expected_keys.issubset(summary.keys())
        # Timestamps should be ISO-formatted strings
        datetime.fromisoformat(summary["start_time"])
        datetime.fromisoformat(summary["end_time"])

    def test_context_manager_happy_path(self, redirected_db):
        """Test that using the context manager saves metrics on normal exit."""
        with ExecutionMetricsContext("Test Product") as context:
            context.start_task("Research")
            context.end_task("Research", success=True)
            exec_id = context.execution_id

        saved = redirected_db.get_execution_metric(exec_id)
        assert saved is not None
        assert saved.success is True

    def test_context_manager_exception_propagates_and_still_saves(self, redirected_db):
        """Test that an exception inside the block propagates but metrics still save."""
        exec_id = None

        with pytest.raises(ValueError, match="boom"), ExecutionMetricsContext("Test Product") as context:
            exec_id = context.execution_id
            raise ValueError("boom")

        saved = redirected_db.get_execution_metric(exec_id)
        assert saved is not None
        assert saved.success is False
        assert saved.error_message == "boom"


class TestTaskTimer:
    """Test suite for TaskTimer class."""

    def test_standalone_usage_records_duration(self):
        """Test that TaskTimer works without a metrics_context."""
        with TaskTimer("Research") as timer:
            pass

        assert timer.duration is not None
        assert timer.duration >= 0

    def test_used_with_metrics_context_calls_start_end(self, redirected_db):
        """Test that TaskTimer notifies the metrics context on enter and exit."""
        context = ExecutionMetricsContext("Test Product")

        with TaskTimer("Research", metrics_context=context):
            pass

        assert "Research" in context.task_times
        assert context.task_statuses["Research"] is True

    def test_exception_in_block_marks_task_failed(self, redirected_db):
        """Test that an exception inside TaskTimer marks the task as failed."""
        context = ExecutionMetricsContext("Test Product")

        with pytest.raises(ValueError, match="boom"), TaskTimer("Research", metrics_context=context):
            raise ValueError("boom")

        assert context.task_statuses["Research"] is False
        assert context.task_errors["Research"] == "boom"


class TestCreateManualExecutionMetric:
    """Test suite for create_manual_execution_metric."""

    def test_create_manual_execution_metric_success(self, redirected_db):
        """Test successfully creating a manual execution metric without tasks."""
        result = create_manual_execution_metric(
            product_name="Test Product",
            duration=42.0,
            success=True,
        )

        assert result["success"] is True
        assert result["execution_id"].startswith("exec_")
        assert result["duration"] == 42.0
        assert result["record_id"] is not None

    def test_create_manual_execution_metric_with_task_times(self, redirected_db):
        """Test creating a manual execution metric with per-task timings."""
        result = create_manual_execution_metric(
            product_name="Test Product",
            duration=30.0,
            success=True,
            task_times={"Research": 10.0, "Write": 20.0},
        )

        saved_tasks = redirected_db.get_task_metrics(result["execution_id"])
        assert len(saved_tasks) == 2
        task_names = {t.task_name for t in saved_tasks}
        assert task_names == {"Research", "Write"}

    def test_create_manual_execution_metric_failed_execution_splits_tasks(self, redirected_db):
        """Test that a failed execution marks all tasks as failed."""
        result = create_manual_execution_metric(
            product_name="Test Product",
            duration=15.0,
            success=False,
            task_times={"Research": 15.0},
            error_message="something broke",
        )

        saved = redirected_db.get_execution_metric(result["execution_id"])
        assert saved.success is False
        assert saved.total_tasks == 1
        assert saved.completed_tasks == 0
        assert saved.failed_tasks == 1
        assert saved.error_message == "something broke"

    def test_create_manual_execution_metric_zero_duration_raises(self, redirected_db):
        """Test that a zero duration still trips the start_time >= end_time validator."""
        with pytest.raises(ValueError, match="start_time must be before end_time"):
            create_manual_execution_metric(
                product_name="Test Product",
                duration=0.0,
                success=True,
            )


class TestEstimateExecutionTime:
    """Test suite for estimate_execution_time."""

    def test_estimate_no_history_default_baseline(self, redirected_db):
        """Test the low-confidence baseline estimate when there's no history."""
        estimate = estimate_execution_time("Unknown Product")

        assert estimate["confidence"] == "low"
        assert estimate["based_on_executions"] == 0
        assert abs(estimate["estimated_duration"] - (60.0 + 180.0 + 120.0)) < 0.0001

    def test_estimate_no_history_toggle_research_and_images(self, redirected_db):
        """Test that disabling research/images reduces the baseline estimate."""
        estimate = estimate_execution_time(
            "Unknown Product", include_research=False, include_images=False
        )

        assert abs(estimate["estimated_duration"] - 60.0) < 0.0001

    def test_estimate_with_history_uses_average(self, redirected_db):
        """Test that historical data produces a high-confidence average estimate."""
        product_name = "Historical Product"
        start = datetime.now(UTC)

        redirected_db.add_execution_metric(
            execution_id="exec_hist_1",
            product_name=product_name,
            duration=100.0,
            success=True,
            start_time=start,
            end_time=start + timedelta(seconds=100.0),
        )
        redirected_db.add_execution_metric(
            execution_id="exec_hist_2",
            product_name=product_name,
            duration=200.0,
            success=True,
            start_time=start,
            end_time=start + timedelta(seconds=200.0),
        )

        estimate = estimate_execution_time(product_name)

        assert estimate["confidence"] == "high"
        assert estimate["based_on_executions"] == 2
        assert abs(estimate["estimated_duration"] - 150.0) < 0.0001


class TestMetricsIntegrationEdgeCases:
    """Test edge cases and boundary conditions for metrics integration."""

    def test_very_long_product_name(self, redirected_db):
        """Test with a very long product name."""
        long_name = "A" * 300

        with ExecutionMetricsContext(long_name) as context:
            assert context.product_name == long_name

    def test_special_characters_in_product_name(self, redirected_db):
        """Test with special characters in the product name."""
        special_name = "Test Product™ \U0001f3ac <Special>"

        with ExecutionMetricsContext(special_name) as context:
            assert context.product_name == special_name

    def test_concurrent_contexts_unique_ids(self, redirected_db):
        """Test that multiple concurrently-created contexts get unique IDs."""
        contexts = [ExecutionMetricsContext(f"Product {i}") for i in range(5)]

        exec_ids = [c.execution_id for c in contexts]
        assert len(set(exec_ids)) == 5
