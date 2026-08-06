"""
Tests for the GUI metrics handlers module.

This module tests the Gradio interface handlers for performance metrics
display and management.
"""

# Standard library imports
from datetime import UTC, datetime, timedelta
from pathlib import Path

# Third-party imports
import pytest

# Local application imports
from src.youtube_product_crew.gui_metrics_handlers import (
    export_metrics_data_interface,
    get_execution_metrics_interface,
    get_fastest_executions_interface,
    get_monthly_metrics_interface,
    get_performance_summary_interface,
    get_product_metrics_interface,
    get_slowest_executions_interface,
    get_task_performance_interface,
)
from src.youtube_product_crew.metrics_database import MetricsDBManager


def _add_execution(
    db_manager,
    execution_id,
    product_name="Test Product",
    success=True,
    cache_hit=False,
    duration=10.0,
    total_tasks=0,
    completed_tasks=0,
    failed_tasks=0,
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
        total_tasks=total_tasks,
        completed_tasks=completed_tasks,
        failed_tasks=failed_tasks,
    )


class TestGetExecutionMetricsInterface:
    """Test suite for get_execution_metrics_interface."""

    @pytest.fixture
    def db_with_data(self, tmp_path):
        """Create a database with an execution and its task metrics."""
        db_path = tmp_path / "test_metrics.db"
        db_manager = MetricsDBManager(db_path)

        execution_id = "exec_test_123"
        _add_execution(
            db_manager, execution_id, total_tasks=1, completed_tasks=1, failed_tasks=0
        )

        start = datetime.now(UTC)
        db_manager.add_task_metric(
            execution_id=execution_id,
            task_name="Research",
            duration=5.0,
            success=True,
            start_time=start,
            end_time=start + timedelta(seconds=5.0),
            agent_name="Researcher",
        )

        return db_manager, execution_id

    def test_valid_execution_id(self, db_with_data, monkeypatch):
        """Test retrieving metrics for a valid execution ID."""
        db_manager, execution_id = db_with_data

        monkeypatch.setattr(
            "src.youtube_product_crew.gui_metrics_handlers.MetricsDBManager",
            lambda: db_manager,
        )

        result = get_execution_metrics_interface(execution_id)

        assert "📊" in result
        assert execution_id in result
        assert "Test Product" in result
        assert "Research" in result
        assert "Researcher" in result

    def test_empty_execution_id(self):
        """Test with a blank execution ID."""
        result = get_execution_metrics_interface("")
        assert "❌" in result
        assert "Please enter an execution ID" in result

    def test_nonexistent_execution_id(self, tmp_path, monkeypatch):
        """Test with an execution ID that has no metrics."""
        db_manager = MetricsDBManager(tmp_path / "test_empty.db")

        monkeypatch.setattr(
            "src.youtube_product_crew.gui_metrics_handlers.MetricsDBManager",
            lambda: db_manager,
        )

        result = get_execution_metrics_interface("nonexistent_id")
        assert "ℹ️" in result
        assert "No metrics found" in result


class TestGetPerformanceSummaryInterface:
    """Test suite for get_performance_summary_interface."""

    def test_with_data(self, tmp_path, monkeypatch):
        """Test performance summary with executions present."""
        db_manager = MetricsDBManager(tmp_path / "test.db")
        _add_execution(db_manager, "exec_1", success=True)
        _add_execution(db_manager, "exec_2", success=False)

        monkeypatch.setattr(
            "src.youtube_product_crew.gui_metrics_handlers.MetricsDBManager",
            lambda: db_manager,
        )

        result = get_performance_summary_interface()

        assert "📈" in result
        assert "Performance Summary" in result
        assert "Success Rate" in result

    def test_empty_database(self, tmp_path, monkeypatch):
        """Test performance summary with no data."""
        db_manager = MetricsDBManager(tmp_path / "test_empty.db")

        monkeypatch.setattr(
            "src.youtube_product_crew.gui_metrics_handlers.MetricsDBManager",
            lambda: db_manager,
        )

        result = get_performance_summary_interface()
        assert "ℹ️" in result
        assert "No execution metrics found" in result


class TestGetTaskPerformanceInterface:
    """Test suite for get_task_performance_interface."""

    def test_with_data(self, tmp_path, monkeypatch):
        """Test task performance stats when data exists."""
        db_manager = MetricsDBManager(tmp_path / "test.db")
        start = datetime.now(UTC)
        db_manager.add_task_metric(
            execution_id="exec_1",
            task_name="Research",
            duration=5.0,
            success=True,
            start_time=start,
            end_time=start + timedelta(seconds=5.0),
        )

        monkeypatch.setattr(
            "src.youtube_product_crew.gui_metrics_handlers.MetricsDBManager",
            lambda: db_manager,
        )

        result = get_task_performance_interface("Research")

        assert "⚙️" in result
        assert "Research" in result
        assert "Success Rate" in result

    def test_no_matches(self, tmp_path, monkeypatch):
        """Test task performance when no tasks match."""
        db_manager = MetricsDBManager(tmp_path / "test_empty.db")

        monkeypatch.setattr(
            "src.youtube_product_crew.gui_metrics_handlers.MetricsDBManager",
            lambda: db_manager,
        )

        result = get_task_performance_interface("Nonexistent")
        assert "ℹ️" in result
        assert "No performance data found" in result


class TestGetProductMetricsInterface:
    """Test suite for get_product_metrics_interface."""

    def test_valid_product(self, tmp_path, monkeypatch):
        """Test retrieving metrics for a product with data."""
        db_manager = MetricsDBManager(tmp_path / "test.db")
        _add_execution(db_manager, "exec_1", product_name="My Product", success=True)
        _add_execution(db_manager, "exec_2", product_name="My Product", success=False)

        monkeypatch.setattr(
            "src.youtube_product_crew.gui_metrics_handlers.MetricsDBManager",
            lambda: db_manager,
        )

        result = get_product_metrics_interface("My Product")

        assert "📦" in result
        assert "My Product" in result
        assert "Total Executions: 2" in result

    def test_blank_product_name(self):
        """Test with a blank product name."""
        result = get_product_metrics_interface("")
        assert "❌" in result
        assert "Please enter a product name" in result

    def test_no_matches(self, tmp_path, monkeypatch):
        """Test with a product that has no metrics."""
        db_manager = MetricsDBManager(tmp_path / "test_empty.db")

        monkeypatch.setattr(
            "src.youtube_product_crew.gui_metrics_handlers.MetricsDBManager",
            lambda: db_manager,
        )

        result = get_product_metrics_interface("Unknown Product")
        assert "ℹ️" in result
        assert "No metrics found for product" in result


class TestGetSlowestExecutionsInterface:
    """Test suite for get_slowest_executions_interface."""

    @pytest.fixture
    def db_with_durations(self, tmp_path):
        """Create a database with executions of varying durations."""
        db_manager = MetricsDBManager(tmp_path / "test.db")
        for i, duration in enumerate([5.0, 50.0, 25.0]):
            _add_execution(db_manager, f"exec_{i}", duration=duration)
        return db_manager

    def test_default_limit(self, db_with_durations, monkeypatch):
        """Test with default limit."""
        monkeypatch.setattr(
            "src.youtube_product_crew.gui_metrics_handlers.MetricsDBManager",
            lambda: db_with_durations,
        )

        result = get_slowest_executions_interface()
        assert "🐌" in result
        assert "Slowest Executions" in result

    def test_custom_limit(self, db_with_durations, monkeypatch):
        """Test with a custom limit."""
        monkeypatch.setattr(
            "src.youtube_product_crew.gui_metrics_handlers.MetricsDBManager",
            lambda: db_with_durations,
        )

        result = get_slowest_executions_interface(limit=2)
        assert "Slowest Executions (Top 2)" in result

    def test_limit_clamping(self, db_with_durations, monkeypatch):
        """Test that out-of-range limits are clamped rather than erroring."""
        monkeypatch.setattr(
            "src.youtube_product_crew.gui_metrics_handlers.MetricsDBManager",
            lambda: db_with_durations,
        )

        result = get_slowest_executions_interface(limit=0)
        assert "Slowest Executions" in result

        result = get_slowest_executions_interface(limit=200)
        assert "Slowest Executions" in result

    def test_empty_database(self, tmp_path, monkeypatch):
        """Test with no executions in the database."""
        db_manager = MetricsDBManager(tmp_path / "test_empty.db")

        monkeypatch.setattr(
            "src.youtube_product_crew.gui_metrics_handlers.MetricsDBManager",
            lambda: db_manager,
        )

        result = get_slowest_executions_interface()
        assert "ℹ️" in result
        assert "No executions found" in result


class TestGetFastestExecutionsInterface:
    """Test suite for get_fastest_executions_interface."""

    @pytest.fixture
    def db_with_durations(self, tmp_path):
        """Create a database with executions of varying durations."""
        db_manager = MetricsDBManager(tmp_path / "test.db")
        for i, duration in enumerate([5.0, 50.0, 25.0]):
            _add_execution(db_manager, f"exec_{i}", duration=duration)
        return db_manager

    def test_default_limit(self, db_with_durations, monkeypatch):
        """Test with default limit."""
        monkeypatch.setattr(
            "src.youtube_product_crew.gui_metrics_handlers.MetricsDBManager",
            lambda: db_with_durations,
        )

        result = get_fastest_executions_interface()
        assert "⚡" in result
        assert "Fastest Executions" in result

    def test_custom_limit(self, db_with_durations, monkeypatch):
        """Test with a custom limit."""
        monkeypatch.setattr(
            "src.youtube_product_crew.gui_metrics_handlers.MetricsDBManager",
            lambda: db_with_durations,
        )

        result = get_fastest_executions_interface(limit=2)
        assert "Fastest Executions (Top 2)" in result

    def test_limit_clamping(self, db_with_durations, monkeypatch):
        """Test that out-of-range limits are clamped rather than erroring."""
        monkeypatch.setattr(
            "src.youtube_product_crew.gui_metrics_handlers.MetricsDBManager",
            lambda: db_with_durations,
        )

        result = get_fastest_executions_interface(limit=-5)
        assert "Fastest Executions" in result

        result = get_fastest_executions_interface(limit=1000)
        assert "Fastest Executions" in result

    def test_empty_database(self, tmp_path, monkeypatch):
        """Test with no executions in the database."""
        db_manager = MetricsDBManager(tmp_path / "test_empty.db")

        monkeypatch.setattr(
            "src.youtube_product_crew.gui_metrics_handlers.MetricsDBManager",
            lambda: db_manager,
        )

        result = get_fastest_executions_interface()
        assert "ℹ️" in result
        assert "No executions found" in result


class TestGetMonthlyMetricsInterface:
    """Test suite for get_monthly_metrics_interface."""

    def test_current_month_default(self, tmp_path, monkeypatch):
        """Test with default year/month (current month)."""
        db_manager = MetricsDBManager(tmp_path / "test.db")
        _add_execution(db_manager, "exec_1")

        monkeypatch.setattr(
            "src.youtube_product_crew.gui_metrics_handlers.MetricsDBManager",
            lambda: db_manager,
        )

        result = get_monthly_metrics_interface()

        assert "📅" in result
        assert "Monthly Metrics" in result

    def test_specific_year_and_month(self, tmp_path, monkeypatch):
        """Test with an explicit year/month."""
        db_manager = MetricsDBManager(tmp_path / "test.db")
        now = datetime.now(UTC)

        monkeypatch.setattr(
            "src.youtube_product_crew.gui_metrics_handlers.MetricsDBManager",
            lambda: db_manager,
        )

        result = get_monthly_metrics_interface(year=now.year, month=now.month)
        assert f"{now.year}-{now.month:02d}" in result

    def test_invalid_month(self, tmp_path, monkeypatch):
        """Test with an invalid month value."""
        db_manager = MetricsDBManager(tmp_path / "test.db")

        monkeypatch.setattr(
            "src.youtube_product_crew.gui_metrics_handlers.MetricsDBManager",
            lambda: db_manager,
        )

        result = get_monthly_metrics_interface(year=2024, month=13)
        assert "❌" in result
        assert "Invalid month" in result


class TestExportMetricsDataInterface:
    """Test suite for export_metrics_data_interface."""

    @pytest.fixture
    def db_with_export_data(self, tmp_path):
        """Create a database with a couple of records to export."""
        db_manager = MetricsDBManager(tmp_path / "test.db")
        _add_execution(db_manager, "exec_export_1", product_name="Product 1")
        _add_execution(db_manager, "exec_export_2", product_name="Product 2")
        return db_manager

    def _cleanup(self, result: str) -> None:
        """Remove any file the handler wrote, keeping the repo output dir tidy."""
        lines = [line.strip() for line in result.splitlines() if line.strip()]
        if lines:
            candidate = Path(lines[-1])
            if candidate.exists():
                candidate.unlink()

    def test_export_csv(self, db_with_export_data, monkeypatch):
        """Test exporting metrics data to CSV."""
        monkeypatch.setattr(
            "src.youtube_product_crew.gui_metrics_handlers.MetricsDBManager",
            lambda: db_with_export_data,
        )

        result = export_metrics_data_interface(output_format="csv")
        try:
            assert "✅" in result
            assert "Exported" in result
            assert ".csv" in result
        finally:
            self._cleanup(result)

    def test_export_json(self, db_with_export_data, monkeypatch):
        """Test exporting metrics data to JSON."""
        monkeypatch.setattr(
            "src.youtube_product_crew.gui_metrics_handlers.MetricsDBManager",
            lambda: db_with_export_data,
        )

        result = export_metrics_data_interface(output_format="json")
        try:
            assert "✅" in result
            assert "Exported" in result
            assert ".json" in result
        finally:
            self._cleanup(result)

    def test_export_filtered_by_product(self, db_with_export_data, monkeypatch):
        """Test exporting metrics filtered by product name."""
        monkeypatch.setattr(
            "src.youtube_product_crew.gui_metrics_handlers.MetricsDBManager",
            lambda: db_with_export_data,
        )

        result = export_metrics_data_interface(output_format="csv", product_name="Product 1")
        try:
            assert "✅" in result
        finally:
            self._cleanup(result)

    def test_export_invalid_format(self, db_with_export_data, monkeypatch):
        """Test exporting with an invalid format."""
        monkeypatch.setattr(
            "src.youtube_product_crew.gui_metrics_handlers.MetricsDBManager",
            lambda: db_with_export_data,
        )

        result = export_metrics_data_interface(output_format="invalid")

        assert "❌" in result
        assert "Invalid format" in result

    def test_export_empty_database(self, tmp_path, monkeypatch):
        """Test exporting from an empty database."""
        db_manager = MetricsDBManager(tmp_path / "test_empty.db")

        monkeypatch.setattr(
            "src.youtube_product_crew.gui_metrics_handlers.MetricsDBManager",
            lambda: db_manager,
        )

        result = export_metrics_data_interface(output_format="csv")
        assert "ℹ️" in result
        assert "No metrics found to export" in result


class TestGUIMetricsHandlersEdgeCases:
    """Test edge cases and error handling for GUI metrics handlers."""

    def test_special_characters_in_execution_id(self, tmp_path, monkeypatch):
        """Test that special characters in an execution ID are handled gracefully."""
        db_manager = MetricsDBManager(tmp_path / "test.db")

        monkeypatch.setattr(
            "src.youtube_product_crew.gui_metrics_handlers.MetricsDBManager",
            lambda: db_manager,
        )

        result = get_execution_metrics_interface("exec_<script>alert('xss')</script>")
        assert "❌" in result or "ℹ️" in result

    def test_performance_with_moderate_data_volume(self, tmp_path, monkeypatch):
        """Test handlers don't error out with a moderate number of records."""
        db_manager = MetricsDBManager(tmp_path / "test_large.db")
        for i in range(100):
            _add_execution(db_manager, f"exec_{i:04d}", duration=1.0 * (i + 1))

        monkeypatch.setattr(
            "src.youtube_product_crew.gui_metrics_handlers.MetricsDBManager",
            lambda: db_manager,
        )

        result = get_performance_summary_interface()
        assert "Performance Summary" in result

        result = get_slowest_executions_interface(limit=50)
        assert "Slowest Executions" in result
