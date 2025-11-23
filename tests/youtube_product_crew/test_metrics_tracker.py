"""
Tests for the metrics tracker module.

This module tests the MetricsCollector class functionality including metric
creation, calculations, and validation.
"""

# Standard library imports
from datetime import UTC, datetime, timedelta

# Third-party imports
import pytest

# Local application imports
from src.youtube_product_crew.metrics_tracker import (
    ExecutionMetric,
    MetricsCollector,
    TaskMetric,
)


class TestMetricsCollector:
    """Test suite for MetricsCollector class."""
    
    def test_initialization(self):
        """Test MetricsCollector initialization."""
        collector = MetricsCollector()
        assert isinstance(collector.execution_metrics, dict)
        assert isinstance(collector.task_metrics, list)
    
    def test_create_execution_metric_valid(self):
        """Test creating a valid execution metric."""
        collector = MetricsCollector()
        
        start_time = datetime.now(UTC)
        end_time = start_time + timedelta(seconds=120)
        
        metric = collector.create_execution_metric(
            execution_id="exec_test_001",
            product_name="Test Product",
            duration=120.0,
            success=True,
            start_time=start_time,
            end_time=end_time,
            cache_hit=True,
            cache_hit_rate=75.0,
            total_tasks=5,
            completed_tasks=5,
            failed_tasks=0,
        )
        
        assert metric["execution_id"] == "exec_test_001"
        assert metric["product_name"] == "Test Product"
        assert metric["total_duration_seconds"] == 120.0
        assert metric["success"] is True
        assert metric["cache_hit"] is True
        assert metric["cache_hit_rate"] == 75.0
        assert metric["total_tasks"] == 5
    
    def test_create_execution_metric_empty_execution_id(self):
        """Test that empty execution_id raises ValueError."""
        collector = MetricsCollector()
        start_time = datetime.now(UTC)
        end_time = start_time + timedelta(seconds=10)
        
        with pytest.raises(ValueError, match="execution_id cannot be empty"):
            collector.create_execution_metric(
                execution_id="",
                product_name="Test",
                duration=10.0,
                success=True,
                start_time=start_time,
                end_time=end_time,
            )
    
    def test_create_execution_metric_negative_duration(self):
        """Test that negative duration raises ValueError."""
        collector = MetricsCollector()
        start_time = datetime.now(UTC)
        end_time = start_time + timedelta(seconds=10)
        
        with pytest.raises(ValueError, match="duration cannot be negative"):
            collector.create_execution_metric(
                execution_id="exec_001",
                product_name="Test",
                duration=-10.0,
                success=True,
                start_time=start_time,
                end_time=end_time,
            )
    
    def test_create_execution_metric_invalid_cache_hit_rate(self):
        """Test that invalid cache_hit_rate raises ValueError."""
        collector = MetricsCollector()
        start_time = datetime.now(UTC)
        end_time = start_time + timedelta(seconds=10)
        
        with pytest.raises(ValueError, match="cache_hit_rate must be between 0 and 100"):
            collector.create_execution_metric(
                execution_id="exec_001",
                product_name="Test",
                duration=10.0,
                success=True,
                start_time=start_time,
                end_time=end_time,
                cache_hit_rate=150.0,
            )
    
    def test_create_execution_metric_invalid_timestamps(self):
        """Test that invalid timestamps raise ValueError."""
        collector = MetricsCollector()
        start_time = datetime.now(UTC)
        end_time = start_time - timedelta(seconds=10)  # End before start
        
        with pytest.raises(ValueError, match="start_time must be before end_time"):
            collector.create_execution_metric(
                execution_id="exec_001",
                product_name="Test",
                duration=10.0,
                success=True,
                start_time=start_time,
                end_time=end_time,
            )
    
    def test_create_task_metric_valid(self):
        """Test creating a valid task metric."""
        collector = MetricsCollector()
        
        start_time = datetime.now(UTC)
        end_time = start_time + timedelta(seconds=30)
        
        metric = collector.create_task_metric(
            execution_id="exec_test_001",
            task_name="Research Task",
            duration=30.0,
            success=True,
            start_time=start_time,
            end_time=end_time,
            agent_name="Researcher",
        )
        
        assert metric["execution_id"] == "exec_test_001"
        assert metric["task_name"] == "Research Task"
        assert metric["duration_seconds"] == 30.0
        assert metric["success"] is True
        assert metric["agent_name"] == "Researcher"
    
    def test_create_task_metric_with_error(self):
        """Test creating a task metric with error message."""
        collector = MetricsCollector()
        
        start_time = datetime.now(UTC)
        end_time = start_time + timedelta(seconds=10)
        
        metric = collector.create_task_metric(
            execution_id="exec_test_001",
            task_name="Failed Task",
            duration=10.0,
            success=False,
            start_time=start_time,
            end_time=end_time,
            error_message="Task failed due to API error",
        )
        
        assert metric["success"] is False
        assert metric["error_message"] == "Task failed due to API error"
    
    def test_track_execution_valid(self):
        """Test tracking execution with task times."""
        collector = MetricsCollector()
        
        task_times = {
            "research": 60.0,
            "content_generation": 45.0,
            "image_creation": 30.0,
        }
        
        metrics = collector.track_execution(
            product_name="Test Product",
            duration=135.0,
            task_times=task_times,
            success=True,
        )
        
        assert metrics["product_name"] == "Test Product"
        assert metrics["duration"] == 135.0
        assert metrics["success"] is True
        assert metrics["total_tasks"] == 3
        assert metrics["completed_tasks"] == 3
        assert metrics["failed_tasks"] == 0
    
    def test_calculate_success_rate(self):
        """Test success rate calculation."""
        collector = MetricsCollector()
        
        # 8 out of 10 successful
        rate = collector.calculate_success_rate(8, 10)
        assert rate == 80.0
        
        # All successful
        rate = collector.calculate_success_rate(5, 5)
        assert rate == 100.0
        
        # None successful
        rate = collector.calculate_success_rate(0, 10)
        assert rate == 0.0
    
    def test_calculate_success_rate_zero_total(self):
        """Test success rate with zero total executions."""
        collector = MetricsCollector()
        rate = collector.calculate_success_rate(0, 0)
        assert rate == 0.0
    
    def test_calculate_success_rate_invalid_counts(self):
        """Test that invalid counts raise ValueError."""
        collector = MetricsCollector()
        
        with pytest.raises(ValueError, match="execution counts cannot be negative"):
            collector.calculate_success_rate(-1, 10)
        
        with pytest.raises(ValueError, match="successful executions cannot exceed total"):
            collector.calculate_success_rate(15, 10)
    
    def test_calculate_average_duration(self):
        """Test average duration calculation."""
        collector = MetricsCollector()
        
        durations = [10.0, 20.0, 30.0, 40.0]
        average = collector.calculate_average_duration(durations)
        assert average == 25.0
    
    def test_calculate_average_duration_single_value(self):
        """Test average duration with single value."""
        collector = MetricsCollector()
        average = collector.calculate_average_duration([42.0])
        assert average == 42.0
    
    def test_calculate_average_duration_empty_list(self):
        """Test that empty list raises ValueError."""
        collector = MetricsCollector()
        
        with pytest.raises(ValueError, match="durations list cannot be empty"):
            collector.calculate_average_duration([])
    
    def test_calculate_average_duration_negative_values(self):
        """Test that negative values raise ValueError."""
        collector = MetricsCollector()
        
        with pytest.raises(ValueError, match="durations cannot contain negative values"):
            collector.calculate_average_duration([10.0, -5.0, 20.0])
    
    def test_calculate_task_distribution(self):
        """Test task time distribution calculation."""
        collector = MetricsCollector()
        
        task_times = {
            "task1": 30.0,
            "task2": 20.0,
            "task3": 50.0,
        }
        
        distribution = collector.calculate_task_distribution(task_times)
        
        assert abs(distribution["task1"] - 30.0) < 0.1
        assert abs(distribution["task2"] - 20.0) < 0.1
        assert abs(distribution["task3"] - 50.0) < 0.1
        assert abs(sum(distribution.values()) - 100.0) < 0.1
    
    def test_calculate_task_distribution_zero_total(self):
        """Test task distribution with all zero times."""
        collector = MetricsCollector()
        
        task_times = {
            "task1": 0.0,
            "task2": 0.0,
        }
        
        distribution = collector.calculate_task_distribution(task_times)
        
        # Should distribute equally
        assert distribution["task1"] == 50.0
        assert distribution["task2"] == 50.0


class TestExecutionMetric:
    """Test suite for ExecutionMetric SQLAlchemy model."""
    
    def test_repr(self):
        """Test string representation of ExecutionMetric."""
        start_time = datetime.now(UTC)
        end_time = start_time + timedelta(seconds=120)
        
        metric = ExecutionMetric(
            id=1,
            execution_id="exec_123",
            product_name="Test Product",
            success=True,
            total_duration_seconds=120.0,
            start_time=start_time,
            end_time=end_time,
        )
        
        repr_str = repr(metric)
        assert "ExecutionMetric" in repr_str
        assert "exec_123" in repr_str
        assert "Test Product" in repr_str
        assert "120.00s" in repr_str


class TestTaskMetric:
    """Test suite for TaskMetric SQLAlchemy model."""
    
    def test_repr(self):
        """Test string representation of TaskMetric."""
        start_time = datetime.now(UTC)
        end_time = start_time + timedelta(seconds=30)
        
        metric = TaskMetric(
            id=1,
            execution_id="exec_123",
            task_name="Test Task",
            duration_seconds=30.0,
            success=True,
            start_time=start_time,
            end_time=end_time,
        )
        
        repr_str = repr(metric)
        assert "TaskMetric" in repr_str
        assert "exec_123" in repr_str
        assert "Test Task" in repr_str
        assert "30.00s" in repr_str


class TestMetricsCollectorEdgeCases:
    """Test edge cases and boundary conditions for metrics collection."""
    
    def test_very_long_execution(self):
        """Test metrics for very long execution (hours)."""
        collector = MetricsCollector()
        
        # 3 hour execution
        start_time = datetime.now(UTC)
        end_time = start_time + timedelta(hours=3)
        
        metric = collector.create_execution_metric(
            execution_id="exec_long",
            product_name="Long Product",
            duration=10800.0,  # 3 hours
            success=True,
            start_time=start_time,
            end_time=end_time,
        )
        
        assert metric["total_duration_seconds"] == 10800.0
    
    def test_very_short_execution(self):
        """Test metrics for very short execution (milliseconds)."""
        collector = MetricsCollector()
        
        start_time = datetime.now(UTC)
        end_time = start_time + timedelta(milliseconds=100)
        
        metric = collector.create_execution_metric(
            execution_id="exec_short",
            product_name="Quick Product",
            duration=0.1,
            success=True,
            start_time=start_time,
            end_time=end_time,
        )
        
        assert metric["total_duration_seconds"] == 0.1
    
    def test_many_tasks(self):
        """Test execution with many tasks."""
        collector = MetricsCollector()
        
        task_times = {f"task_{i}": float(i) for i in range(100)}
        
        metrics = collector.track_execution(
            product_name="Many Tasks Product",
            duration=sum(task_times.values()),
            task_times=task_times,
            success=True,
        )
        
        assert metrics["total_tasks"] == 100
    
    def test_special_characters_in_names(self):
        """Test metrics with special characters in names."""
        collector = MetricsCollector()
        
        start_time = datetime.now(UTC)
        end_time = start_time + timedelta(seconds=10)
        
        metric = collector.create_execution_metric(
            execution_id="exec_special_!@#$%",
            product_name="Product™ <Special> & Co.",
            duration=10.0,
            success=True,
            start_time=start_time,
            end_time=end_time,
        )
        
        assert "Product™ <Special> & Co." in metric["product_name"]
    
    def test_whitespace_handling(self):
        """Test that whitespace is properly trimmed."""
        collector = MetricsCollector()
        
        start_time = datetime.now(UTC)
        end_time = start_time + timedelta(seconds=10)
        
        metric = collector.create_execution_metric(
            execution_id="  exec_001  ",
            product_name="  Test Product  ",
            duration=10.0,
            success=True,
            start_time=start_time,
            end_time=end_time,
        )
        
        assert metric["execution_id"] == "exec_001"
        assert metric["product_name"] == "Test Product"


class TestMetricsCollectorPerformance:
    """Test performance characteristics of metrics collector."""
    
    def test_large_task_distribution(self):
        """Test distribution calculation with many tasks."""
        collector = MetricsCollector()
        
        task_times = {f"task_{i}": float(i + 1) for i in range(1000)}
        
        distribution = collector.calculate_task_distribution(task_times)
        
        assert len(distribution) == 1000
        assert abs(sum(distribution.values()) - 100.0) < 0.1
    
    def test_many_duration_calculations(self):
        """Test average calculation with many values."""
        collector = MetricsCollector()
        
        durations = [float(i) for i in range(1000)]
        
        average = collector.calculate_average_duration(durations)
        
        expected = sum(range(1000)) / 1000
        assert abs(average - expected) < 0.1

