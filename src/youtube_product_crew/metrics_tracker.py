"""
Performance metrics tracking for YouTube Product Crew executions.

This module provides metrics collection and tracking functionality for crew executions,
including execution time, per-task timing, success rates, and cache performance.
"""

# Standard library imports
from datetime import UTC, datetime
from typing import Any, Dict, List, Optional

# Third-party imports
from sqlalchemy import Boolean, Column, DateTime, Float, Integer, String, Text

# Local application imports
from .base_database import Base
from .logging_config import get_logger

logger = get_logger(__name__)


class ExecutionMetric(Base):
    """SQLAlchemy model for execution metrics."""
    
    __tablename__ = "execution_metrics"

    id = Column(Integer, primary_key=True, autoincrement=True)
    execution_id = Column(String(100), nullable=False, index=True, unique=True)
    product_name = Column(String(200), nullable=False, index=True)
    
    # Execution status
    success = Column(Boolean, nullable=False)
    error_message = Column(Text, nullable=True)
    
    # Timing metrics
    total_duration_seconds = Column(Float, nullable=False)
    start_time = Column(DateTime, nullable=False)
    end_time = Column(DateTime, nullable=False)
    
    # Cache metrics
    cache_hit = Column(Boolean, default=False)
    cache_hit_rate = Column(Float, default=0.0)  # Percentage
    
    # Task count
    total_tasks = Column(Integer, default=0)
    completed_tasks = Column(Integer, default=0)
    failed_tasks = Column(Integer, default=0)
    
    # Timestamps
    created_at = Column(DateTime, default=lambda: datetime.now(UTC), nullable=False)
    
    def __repr__(self) -> str:
        """String representation of the metric record."""
        return (
            f"<ExecutionMetric(id={self.id}, execution_id='{self.execution_id}', "
            f"product='{self.product_name}', duration={self.total_duration_seconds:.2f}s, "
            f"success={self.success})>"
        )


class TaskMetric(Base):
    """SQLAlchemy model for individual task metrics."""
    
    __tablename__ = "task_metrics"

    id = Column(Integer, primary_key=True, autoincrement=True)
    execution_id = Column(String(100), nullable=False, index=True)
    task_name = Column(String(200), nullable=False)
    
    # Timing
    duration_seconds = Column(Float, nullable=False)
    start_time = Column(DateTime, nullable=False)
    end_time = Column(DateTime, nullable=False)
    
    # Status
    success = Column(Boolean, nullable=False)
    error_message = Column(Text, nullable=True)
    
    # Agent info
    agent_name = Column(String(100), nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, default=lambda: datetime.now(UTC), nullable=False)
    
    def __repr__(self) -> str:
        """String representation of the task metric record."""
        return (
            f"<TaskMetric(id={self.id}, execution_id='{self.execution_id}', "
            f"task='{self.task_name}', duration={self.duration_seconds:.2f}s)>"
        )


class MetricsCollector:
    """
    Collect and store performance metrics for crew executions.
    
    This class provides methods to track execution times, task performance,
    success rates, and cache effectiveness.
    
    Attributes:
        execution_metrics: Dictionary to store execution-level metrics
        task_metrics: List to store task-level metrics
    """
    
    def __init__(self) -> None:
        """Initialize the metrics collector."""
        self.execution_metrics: Dict[str, Any] = {}
        self.task_metrics: List[Dict[str, Any]] = []
        logger.debug("MetricsCollector initialized")
    
    def create_execution_metric(
        self,
        execution_id: str,
        product_name: str,
        duration: float,
        success: bool,
        start_time: datetime,
        end_time: datetime,
        cache_hit: bool = False,
        cache_hit_rate: float = 0.0,
        total_tasks: int = 0,
        completed_tasks: int = 0,
        failed_tasks: int = 0,
        error_message: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Create an execution metric record.
        
        Args:
            execution_id: Unique identifier for the execution
            product_name: Name of the product being processed
            duration: Total execution duration in seconds
            success: Whether the execution succeeded
            start_time: Execution start timestamp
            end_time: Execution end timestamp
            cache_hit: Whether cache was used
            cache_hit_rate: Percentage of cache hits (0-100)
            total_tasks: Total number of tasks
            completed_tasks: Number of completed tasks
            failed_tasks: Number of failed tasks
            error_message: Optional error message if execution failed
            
        Returns:
            Dictionary containing execution metric data.
            
        Raises:
            ValueError: If required fields are invalid.
        """
        if not execution_id or not execution_id.strip():
            raise ValueError("execution_id cannot be empty")
        
        if not product_name or not product_name.strip():
            raise ValueError("product_name cannot be empty")
        
        if duration < 0:
            raise ValueError("duration cannot be negative")
        
        if not 0 <= cache_hit_rate <= 100:
            raise ValueError("cache_hit_rate must be between 0 and 100")
        
        if total_tasks < 0 or completed_tasks < 0 or failed_tasks < 0:
            raise ValueError("task counts cannot be negative")
        
        if start_time >= end_time:
            raise ValueError("start_time must be before end_time")
        
        metric = {
            "execution_id": execution_id.strip(),
            "product_name": product_name.strip(),
            "success": success,
            "error_message": error_message.strip() if error_message and error_message.strip() else None,
            "total_duration_seconds": duration,
            "start_time": start_time,
            "end_time": end_time,
            "cache_hit": cache_hit,
            "cache_hit_rate": cache_hit_rate,
            "total_tasks": total_tasks,
            "completed_tasks": completed_tasks,
            "failed_tasks": failed_tasks,
        }
        
        logger.debug(
            f"Created execution metric for {execution_id}: "
            f"{duration:.2f}s, success={success}"
        )
        
        return metric
    
    def create_task_metric(
        self,
        execution_id: str,
        task_name: str,
        duration: float,
        success: bool,
        start_time: datetime,
        end_time: datetime,
        agent_name: Optional[str] = None,
        error_message: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Create a task metric record.
        
        Args:
            execution_id: Unique identifier for the execution
            task_name: Name of the task
            duration: Task duration in seconds
            success: Whether the task succeeded
            start_time: Task start timestamp
            end_time: Task end timestamp
            agent_name: Optional name of the agent executing the task
            error_message: Optional error message if task failed
            
        Returns:
            Dictionary containing task metric data.
            
        Raises:
            ValueError: If required fields are invalid.
        """
        if not execution_id or not execution_id.strip():
            raise ValueError("execution_id cannot be empty")
        
        if not task_name or not task_name.strip():
            raise ValueError("task_name cannot be empty")
        
        if duration < 0:
            raise ValueError("duration cannot be negative")
        
        if start_time >= end_time:
            raise ValueError("start_time must be before end_time")
        
        metric = {
            "execution_id": execution_id.strip(),
            "task_name": task_name.strip(),
            "duration_seconds": duration,
            "success": success,
            "start_time": start_time,
            "end_time": end_time,
            "agent_name": agent_name.strip() if agent_name and agent_name.strip() else None,
            "error_message": error_message.strip() if error_message and error_message.strip() else None,
        }
        
        logger.debug(
            f"Created task metric for {task_name}: "
            f"{duration:.2f}s, success={success}"
        )
        
        return metric
    
    def track_execution(
        self,
        product_name: str,
        duration: float,
        task_times: Dict[str, float],
        success: bool,
    ) -> Dict[str, Any]:
        """
        Track execution metrics including total time and per-task time.
        
        This is a convenience method that combines execution and task metrics.
        
        Args:
            product_name: Name of the product
            duration: Total execution duration in seconds
            task_times: Dictionary mapping task names to their durations
            success: Whether the execution succeeded
            
        Returns:
            Dictionary with combined metrics data.
            
        Raises:
            ValueError: If required parameters are invalid.
        """
        if not product_name or not product_name.strip():
            raise ValueError("product_name cannot be empty")
        
        if duration < 0:
            raise ValueError("duration cannot be negative")
        
        # Create execution summary
        now = datetime.now(UTC)
        start_time = now
        end_time = now
        
        total_tasks = len(task_times)
        completed_tasks = total_tasks if success else 0
        failed_tasks = 0 if success else total_tasks
        
        # Calculate cache hit rate (0 for now, to be implemented)
        cache_hit = False
        cache_hit_rate = 0.0
        
        metrics = {
            "product_name": product_name.strip(),
            "duration": duration,
            "success": success,
            "task_times": task_times,
            "total_tasks": total_tasks,
            "completed_tasks": completed_tasks,
            "failed_tasks": failed_tasks,
            "cache_hit": cache_hit,
            "cache_hit_rate": cache_hit_rate,
            "start_time": start_time,
            "end_time": end_time,
        }
        
        logger.info(
            f"Tracked execution for '{product_name}': "
            f"{duration:.2f}s, {total_tasks} tasks, success={success}"
        )
        
        return metrics
    
    def calculate_success_rate(
        self,
        successful_executions: int,
        total_executions: int,
    ) -> float:
        """
        Calculate success rate percentage.
        
        Args:
            successful_executions: Number of successful executions
            total_executions: Total number of executions
            
        Returns:
            Success rate as percentage (0-100).
            
        Raises:
            ValueError: If counts are negative or total is less than successful.
        """
        if successful_executions < 0 or total_executions < 0:
            raise ValueError("execution counts cannot be negative")
        
        if successful_executions > total_executions:
            raise ValueError("successful executions cannot exceed total")
        
        if total_executions == 0:
            return 0.0
        
        rate = (successful_executions / total_executions) * 100
        
        logger.debug(
            f"Success rate: {rate:.2f}% ({successful_executions}/{total_executions})"
        )
        
        return rate
    
    def calculate_average_duration(
        self,
        durations: List[float],
    ) -> float:
        """
        Calculate average duration from a list of durations.
        
        Args:
            durations: List of duration values in seconds
            
        Returns:
            Average duration in seconds.
            
        Raises:
            ValueError: If durations list is empty or contains negative values.
        """
        if not durations:
            raise ValueError("durations list cannot be empty")
        
        if any(d < 0 for d in durations):
            raise ValueError("durations cannot contain negative values")
        
        average = sum(durations) / len(durations)
        
        logger.debug(f"Average duration: {average:.2f}s from {len(durations)} samples")
        
        return average
    
    def calculate_task_distribution(
        self,
        task_times: Dict[str, float],
    ) -> Dict[str, float]:
        """
        Calculate percentage distribution of time spent on each task.
        
        Args:
            task_times: Dictionary mapping task names to durations
            
        Returns:
            Dictionary mapping task names to percentage of total time.
            
        Raises:
            ValueError: If task_times is empty or contains invalid data.
        """
        if not task_times:
            raise ValueError("task_times cannot be empty")
        
        if any(t < 0 for t in task_times.values()):
            raise ValueError("task times cannot be negative")
        
        total_time = sum(task_times.values())
        
        if total_time == 0:
            # All tasks took 0 time, distribute equally
            equal_percentage = 100.0 / len(task_times)
            return {task: equal_percentage for task in task_times}
        
        distribution = {
            task: (time / total_time) * 100
            for task, time in task_times.items()
        }
        
        logger.debug(f"Task distribution calculated for {len(task_times)} tasks")
        
        return distribution

