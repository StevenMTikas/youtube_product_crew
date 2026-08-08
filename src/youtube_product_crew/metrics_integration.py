"""
Integration module for performance metrics tracking during crew execution.

This module provides utilities to track execution metrics during crew runs,
including timing, success tracking, and cache performance measurement.
"""

# Standard library imports
from datetime import datetime, timedelta, timezone
import time
from typing import Any
import uuid

# Local application imports
from .logging_config import get_logger
from .metrics_database import MetricsDBManager
from .metrics_tracker import MetricsCollector


logger = get_logger(__name__)


class ExecutionMetricsContext:
    """
    Context manager for tracking metrics during a crew execution.

    This class manages a single execution session and records all performance
    metrics including timing, tasks, and success status.
    """

    def __init__(self, product_name: str, execution_id: str | None = None) -> None:
        """
        Initialize execution metrics context.

        Args:
            product_name: Name of the product being processed
            execution_id: Optional execution ID (will be generated if not provided)
        """
        self.execution_id = execution_id or self._generate_execution_id()
        self.product_name = product_name
        self.collector = MetricsCollector()
        self.db_manager = MetricsDBManager()

        self.start_time = datetime.now(timezone.utc)
        self.end_time: datetime | None = None
        self.success = False
        self.error_message: str | None = None

        self.task_times: dict[str, float] = {}
        self.task_statuses: dict[str, bool] = {}
        self.task_start_times: dict[str, datetime] = {}
        self.task_end_times: dict[str, datetime] = {}
        self.task_errors: dict[str, str] = {}

        self.cache_hit = False
        self.cache_hit_rate = 0.0

        logger.info(f"Started metrics tracking for execution {self.execution_id}")

    @staticmethod
    def _generate_execution_id() -> str:
        """
        Generate a unique execution ID.

        Returns:
            Unique execution ID string.
        """
        timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        unique_id = str(uuid.uuid4())[:8]
        return f"exec_{timestamp}_{unique_id}"

    def start_task(self, task_name: str) -> None:
        """
        Mark the start of a task.

        Args:
            task_name: Name of the task starting
        """
        self.task_start_times[task_name] = datetime.now(timezone.utc)
        logger.debug(f"Task '{task_name}' started")

    def end_task(
        self,
        task_name: str,
        success: bool = True,
        error_message: str | None = None,
    ) -> None:
        """
        Mark the end of a task and calculate duration.

        Args:
            task_name: Name of the task ending
            success: Whether the task completed successfully
            error_message: Optional error message if task failed
        """
        end_time = datetime.now(timezone.utc)
        self.task_end_times[task_name] = end_time
        self.task_statuses[task_name] = success

        if task_name in self.task_start_times:
            start_time = self.task_start_times[task_name]
            duration = (end_time - start_time).total_seconds()
            self.task_times[task_name] = duration

            if not success and error_message:
                self.task_errors[task_name] = error_message

            logger.debug(
                f"Task '{task_name}' ended: {duration:.2f}s, success={success}"
            )
        else:
            logger.warning(f"Task '{task_name}' ended but no start time recorded")

    def set_cache_metrics(self, cache_hit: bool, cache_hit_rate: float = 0.0) -> None:
        """
        Set cache performance metrics.

        Args:
            cache_hit: Whether cache was used for this execution
            cache_hit_rate: Overall cache hit rate percentage (0-100)
        """
        self.cache_hit = cache_hit
        self.cache_hit_rate = cache_hit_rate
        logger.debug(f"Cache metrics: hit={cache_hit}, rate={cache_hit_rate:.2f}%")

    def complete_execution(self, success: bool, error_message: str | None = None) -> None:
        """
        Mark execution as complete.

        Args:
            success: Whether the execution succeeded
            error_message: Optional error message if execution failed
        """
        self.end_time = datetime.now(timezone.utc)
        self.success = success
        self.error_message = error_message

        duration = (self.end_time - self.start_time).total_seconds()

        logger.info(
            f"Execution {self.execution_id} completed: {duration:.2f}s, "
            f"success={success}, tasks={len(self.task_times)}"
        )

    def save_metrics(self) -> bool:
        """
        Save all collected metrics to database.

        Returns:
            True if metrics were saved successfully, False otherwise.
        """
        try:
            if self.end_time is None:
                self.end_time = datetime.now(timezone.utc)

            duration = (self.end_time - self.start_time).total_seconds()

            # Count task statuses
            total_tasks = len(self.task_times)
            completed_tasks = sum(1 for status in self.task_statuses.values() if status)
            failed_tasks = total_tasks - completed_tasks

            # Create execution metric
            exec_metric = self.collector.create_execution_metric(
                execution_id=self.execution_id,
                product_name=self.product_name,
                duration=duration,
                success=self.success,
                start_time=self.start_time,
                end_time=self.end_time,
                cache_hit=self.cache_hit,
                cache_hit_rate=self.cache_hit_rate,
                total_tasks=total_tasks,
                completed_tasks=completed_tasks,
                failed_tasks=failed_tasks,
                error_message=self.error_message,
            )

            # Save execution metric
            # create_execution_metric returns "total_duration_seconds", but
            # add_execution_metric expects "duration" - remap before unpacking.
            exec_metric["duration"] = exec_metric.pop("total_duration_seconds")
            self.db_manager.add_execution_metric(**exec_metric)

            # Save task metrics
            for task_name, task_duration in self.task_times.items():
                task_success = self.task_statuses.get(task_name, False)
                task_error = self.task_errors.get(task_name)
                task_start = self.task_start_times.get(task_name, self.start_time)
                task_end = self.task_end_times.get(task_name, self.end_time)

                task_metric = self.collector.create_task_metric(
                    execution_id=self.execution_id,
                    task_name=task_name,
                    duration=task_duration,
                    success=task_success,
                    start_time=task_start,
                    end_time=task_end,
                    error_message=task_error,
                )

                # create_task_metric returns "duration_seconds", but
                # add_task_metric expects "duration" - remap before unpacking.
                task_metric["duration"] = task_metric.pop("duration_seconds")
                self.db_manager.add_task_metric(**task_metric)

            logger.info(f"Saved metrics for execution {self.execution_id}")
            return True

        except Exception as e:
            logger.error(f"Error saving metrics: {e}")
            return False

    def get_summary(self) -> dict[str, Any]:
        """
        Get summary of execution metrics.

        Returns:
            Dictionary with execution summary.
        """
        end_time = self.end_time or datetime.now(timezone.utc)
        duration = (end_time - self.start_time).total_seconds()

        summary = {
            "execution_id": self.execution_id,
            "product_name": self.product_name,
            "duration": duration,
            "success": self.success,
            "start_time": self.start_time.isoformat(),
            "end_time": end_time.isoformat(),
            "total_tasks": len(self.task_times),
            "completed_tasks": sum(1 for s in self.task_statuses.values() if s),
            "failed_tasks": sum(1 for s in self.task_statuses.values() if not s),
            "task_times": self.task_times,
            "cache_hit": self.cache_hit,
            "cache_hit_rate": self.cache_hit_rate,
            "error_message": self.error_message,
        }

        return summary

    def __enter__(self) -> "ExecutionMetricsContext":
        """Enter context manager."""
        return self

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        """Exit context manager and save metrics."""
        if exc_type is not None:
            # Exception occurred
            self.complete_execution(success=False, error_message=str(exc_val))
        elif not self.end_time:
            # No exception but execution not explicitly completed
            self.complete_execution(success=True)

        # Always try to save metrics
        self.save_metrics()

        summary = self.get_summary()
        logger.info(
            f"Execution {self.execution_id} finished: "
            f"{summary['duration']:.2f}s, success={summary['success']}"
        )


class TaskTimer:
    """
    Context manager for timing individual tasks.

    This is a helper class for measuring task execution time.
    """

    def __init__(self, task_name: str, metrics_context: ExecutionMetricsContext | None = None) -> None:
        """
        Initialize task timer.

        Args:
            task_name: Name of the task to time
            metrics_context: Optional metrics context to update
        """
        self.task_name = task_name
        self.metrics_context = metrics_context
        self.start_time: float | None = None
        self.duration: float | None = None

    def __enter__(self) -> "TaskTimer":
        """Start timing the task."""
        self.start_time = time.time()

        if self.metrics_context:
            self.metrics_context.start_task(self.task_name)

        logger.debug(f"Started timing task: {self.task_name}")
        return self

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        """Stop timing the task."""
        if self.start_time:
            self.duration = time.time() - self.start_time

            if self.metrics_context:
                success = exc_type is None
                error_msg = str(exc_val) if exc_val else None
                self.metrics_context.end_task(self.task_name, success, error_msg)

            logger.debug(
                f"Task '{self.task_name}' completed in {self.duration:.2f}s"
            )


def create_manual_execution_metric(
    product_name: str,
    duration: float,
    success: bool,
    task_times: dict[str, float] | None = None,
    cache_hit: bool = False,
    error_message: str | None = None,
) -> dict[str, Any]:
    """
    Manually create and save an execution metric.

    This function is useful for recording metrics when automatic tracking
    is not available or for importing historical data.

    Args:
        product_name: Name of the product
        duration: Total execution duration in seconds
        success: Whether execution succeeded
        task_times: Optional dictionary of task names to durations
        cache_hit: Whether cache was used
        error_message: Optional error message

    Returns:
        Dictionary with the created metric information.

    Raises:
        ValueError: If invalid parameters are provided.
    """
    collector = MetricsCollector()
    db_manager = MetricsDBManager()

    # Generate execution ID
    execution_id = ExecutionMetricsContext._generate_execution_id()

    # Create timestamps
    start_time = datetime.now(timezone.utc)
    end_time = start_time + timedelta(seconds=duration)

    # Calculate task metrics
    task_times = task_times or {}
    total_tasks = len(task_times)
    completed_tasks = total_tasks if success else 0
    failed_tasks = 0 if success else total_tasks

    # Create execution metric
    exec_metric = collector.create_execution_metric(
        execution_id=execution_id,
        product_name=product_name,
        duration=duration,
        success=success,
        start_time=start_time,
        end_time=end_time,
        cache_hit=cache_hit,
        total_tasks=total_tasks,
        completed_tasks=completed_tasks,
        failed_tasks=failed_tasks,
        error_message=error_message,
    )

    # Save to database
    # create_execution_metric returns "total_duration_seconds", but
    # add_execution_metric expects "duration" - remap before unpacking.
    exec_metric["duration"] = exec_metric.pop("total_duration_seconds")
    saved_metric = db_manager.add_execution_metric(**exec_metric)

    # Save task metrics if provided
    for task_name, task_duration in task_times.items():
        task_metric = collector.create_task_metric(
            execution_id=execution_id,
            task_name=task_name,
            duration=task_duration,
            success=success,
            start_time=start_time,
            end_time=end_time,
        )
        # create_task_metric returns "duration_seconds", but
        # add_task_metric expects "duration" - remap before unpacking.
        task_metric["duration"] = task_metric.pop("duration_seconds")
        db_manager.add_task_metric(**task_metric)

    result = {
        "success": True,
        "execution_id": execution_id,
        "duration": duration,
        "record_id": saved_metric.id,
    }

    logger.info(
        f"Manually created execution metric: {execution_id} for '{product_name}' - "
        f"{duration:.2f}s"
    )

    return result


def estimate_execution_time(
    product_name: str,
    include_research: bool = True,
    include_images: bool = True,
) -> dict[str, Any]:
    """
    Estimate execution time based on historical data.

    Args:
        product_name: Name of the product
        include_research: Whether to include research tasks
        include_images: Whether to include image generation

    Returns:
        Dictionary with time estimates.
    """
    db_manager = MetricsDBManager()

    # Get historical data for this product
    product_metrics = db_manager.get_product_metrics(product_name)

    if product_metrics:
        # Use historical average
        avg_duration = sum(m.total_duration_seconds for m in product_metrics) / len(product_metrics)

        estimate = {
            "product_name": product_name,
            "estimated_duration": avg_duration,
            "based_on_executions": len(product_metrics),
            "confidence": "high",
        }
    else:
        # Use default estimates
        base_time = 60.0  # 1 minute base
        research_time = 180.0 if include_research else 0.0  # 3 minutes
        image_time = 120.0 if include_images else 0.0  # 2 minutes

        total_time = base_time + research_time + image_time

        estimate = {
            "product_name": product_name,
            "estimated_duration": total_time,
            "based_on_executions": 0,
            "confidence": "low",
        }

    logger.info(
        f"Estimated execution time for '{product_name}': "
        f"{estimate['estimated_duration']:.2f}s (confidence: {estimate['confidence']})"
    )

    return estimate

