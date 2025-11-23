"""
Database manager for performance metrics tracking.

This module provides database operations for storing and retrieving execution
and task metrics, including aggregations and analytics.
"""

# Standard library imports
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional

# Third-party imports
from sqlalchemy import func

# Local application imports
from .base_database import BaseDBManager
from .logging_config import get_logger
from .metrics_tracker import ExecutionMetric, TaskMetric

logger = get_logger(__name__)

# Metrics database file name
METRICS_DB_NAME = "execution_metrics.db"


class MetricsDBManager(BaseDBManager[ExecutionMetric]):
    """Database manager for execution and task metrics."""
    
    def __init__(self, database_path: Optional[Path] = None) -> None:
        """
        Initialize the metrics database manager.
        
        Args:
            database_path: Optional path to database file. If None, uses default location.
            
        Raises:
            ValueError: When database_path is invalid.
            SQLAlchemyError: When database connection fails.
        """
        if database_path is None:
            # Default to src directory
            database_path = Path(__file__).parent / METRICS_DB_NAME
        
        database_url = f"sqlite:///{database_path}"
        super().__init__(database_url, ExecutionMetric)
        logger.info(f"Metrics database initialized at: {database_path}")
    
    def add_execution_metric(
        self,
        execution_id: str,
        product_name: str,
        duration: float,
        success: bool,
        start_time: datetime,
        end_time: datetime,
        **kwargs: Any,
    ) -> ExecutionMetric:
        """
        Add an execution metric record to the database.
        
        Args:
            execution_id: Unique identifier for the execution
            product_name: Name of the product
            duration: Total execution duration in seconds
            success: Whether execution succeeded
            start_time: Execution start timestamp
            end_time: Execution end timestamp
            **kwargs: Additional fields (cache_hit, total_tasks, etc.)
            
        Returns:
            The newly created execution metric record.
            
        Raises:
            ValueError: If required fields are invalid.
            IntegrityError: If database constraint is violated.
            SQLAlchemyError: If database operation fails.
        """
        logger.debug(f"Adding execution metric for {execution_id}: {duration:.2f}s")
        
        return self.add(
            execution_id=execution_id,
            product_name=product_name,
            total_duration_seconds=duration,
            success=success,
            start_time=start_time,
            end_time=end_time,
            **kwargs,
        )
    
    def add_task_metric(
        self,
        execution_id: str,
        task_name: str,
        duration: float,
        success: bool,
        start_time: datetime,
        end_time: datetime,
        **kwargs: Any,
    ) -> TaskMetric:
        """
        Add a task metric record to the database.
        
        Args:
            execution_id: Unique identifier for the execution
            task_name: Name of the task
            duration: Task duration in seconds
            success: Whether task succeeded
            start_time: Task start timestamp
            end_time: Task end timestamp
            **kwargs: Additional fields (agent_name, error_message, etc.)
            
        Returns:
            The newly created task metric record.
            
        Raises:
            ValueError: If required fields are invalid.
            IntegrityError: If database constraint is violated.
            SQLAlchemyError: If database operation fails.
        """
        logger.debug(f"Adding task metric for {task_name}: {duration:.2f}s")
        
        with self.get_session() as session:
            task_metric = TaskMetric(
                execution_id=execution_id,
                task_name=task_name,
                duration_seconds=duration,
                success=success,
                start_time=start_time,
                end_time=end_time,
                **kwargs,
            )
            session.add(task_metric)
            session.flush()
            session.refresh(task_metric)
            session.expunge(task_metric)
            return task_metric
    
    def get_execution_metric(self, execution_id: str) -> Optional[ExecutionMetric]:
        """
        Get execution metric by execution ID.
        
        Args:
            execution_id: Unique identifier for the execution
            
        Returns:
            Execution metric record, or None if not found.
        """
        with self.get_session() as session:
            result = session.query(ExecutionMetric).filter(
                ExecutionMetric.execution_id == execution_id
            ).first()
            
            if result:
                session.expunge(result)
            
            logger.debug(f"Retrieved execution metric for {execution_id}: {result is not None}")
            return result
    
    def get_task_metrics(self, execution_id: str) -> List[TaskMetric]:
        """
        Get all task metrics for a specific execution.
        
        Args:
            execution_id: Unique identifier for the execution
            
        Returns:
            List of task metric records.
        """
        with self.get_session() as session:
            results = session.query(TaskMetric).filter(
                TaskMetric.execution_id == execution_id
            ).order_by(TaskMetric.start_time.asc()).all()
            
            # Expunge all objects
            for obj in results:
                session.expunge(obj)
            
            logger.debug(f"Found {len(results)} task metrics for execution {execution_id}")
            return results
    
    def get_product_metrics(self, product_name: str) -> List[ExecutionMetric]:
        """
        Get all execution metrics for a specific product.
        
        Args:
            product_name: Name of the product
            
        Returns:
            List of execution metric records.
        """
        with self.get_session() as session:
            results = session.query(ExecutionMetric).filter(
                ExecutionMetric.product_name == product_name
            ).order_by(ExecutionMetric.created_at.desc()).all()
            
            # Expunge all objects
            for obj in results:
                session.expunge(obj)
            
            logger.debug(f"Found {len(results)} execution metrics for product '{product_name}'")
            return results
    
    def get_success_rate(self, product_name: Optional[str] = None) -> float:
        """
        Calculate overall success rate.
        
        Args:
            product_name: Optional product name to filter by
            
        Returns:
            Success rate as percentage (0-100).
        """
        with self.get_session() as session:
            query = session.query(ExecutionMetric)
            
            if product_name:
                query = query.filter(ExecutionMetric.product_name == product_name)
            
            total = query.count()
            
            if total == 0:
                return 0.0
            
            successful = query.filter(ExecutionMetric.success == True).count()
            
            rate = (successful / total) * 100
            
            logger.debug(f"Success rate: {rate:.2f}% ({successful}/{total})")
            return rate
    
    def get_average_duration(self, product_name: Optional[str] = None) -> float:
        """
        Calculate average execution duration.
        
        Args:
            product_name: Optional product name to filter by
            
        Returns:
            Average duration in seconds.
        """
        with self.get_session() as session:
            query = session.query(func.avg(ExecutionMetric.total_duration_seconds))
            
            if product_name:
                query = query.filter(ExecutionMetric.product_name == product_name)
            
            result = query.scalar()
            average = float(result) if result is not None else 0.0
            
            logger.debug(f"Average duration: {average:.2f}s")
            return average
    
    def get_cache_hit_rate(self, product_name: Optional[str] = None) -> float:
        """
        Calculate overall cache hit rate.
        
        Args:
            product_name: Optional product name to filter by
            
        Returns:
            Cache hit rate as percentage (0-100).
        """
        with self.get_session() as session:
            query = session.query(ExecutionMetric)
            
            if product_name:
                query = query.filter(ExecutionMetric.product_name == product_name)
            
            total = query.count()
            
            if total == 0:
                return 0.0
            
            cache_hits = query.filter(ExecutionMetric.cache_hit == True).count()
            
            rate = (cache_hits / total) * 100
            
            logger.debug(f"Cache hit rate: {rate:.2f}% ({cache_hits}/{total})")
            return rate
    
    def get_task_performance(
        self,
        task_name: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Get performance statistics for tasks.
        
        Args:
            task_name: Optional task name to filter by
            
        Returns:
            Dictionary with task performance statistics.
        """
        with self.get_session() as session:
            query = session.query(TaskMetric)
            
            if task_name:
                query = query.filter(TaskMetric.task_name == task_name)
            
            total = query.count()
            
            if total == 0:
                return {
                    "total_executions": 0,
                    "successful_executions": 0,
                    "failed_executions": 0,
                    "success_rate": 0.0,
                    "average_duration": 0.0,
                    "min_duration": 0.0,
                    "max_duration": 0.0,
                }
            
            successful = query.filter(TaskMetric.success == True).count()
            failed = query.filter(TaskMetric.success == False).count()
            
            avg_duration = query.with_entities(
                func.avg(TaskMetric.duration_seconds)
            ).scalar()
            
            min_duration = query.with_entities(
                func.min(TaskMetric.duration_seconds)
            ).scalar()
            
            max_duration = query.with_entities(
                func.max(TaskMetric.duration_seconds)
            ).scalar()
            
            stats = {
                "total_executions": total,
                "successful_executions": successful,
                "failed_executions": failed,
                "success_rate": (successful / total * 100) if total > 0 else 0.0,
                "average_duration": float(avg_duration) if avg_duration else 0.0,
                "min_duration": float(min_duration) if min_duration else 0.0,
                "max_duration": float(max_duration) if max_duration else 0.0,
            }
            
            logger.debug(f"Task performance for '{task_name or 'all'}': {stats}")
            return stats
    
    def get_recent_executions(self, limit: int = 10) -> List[ExecutionMetric]:
        """
        Get recent execution metrics.
        
        Args:
            limit: Maximum number of executions to return
            
        Returns:
            List of execution metric records.
        """
        with self.get_session() as session:
            results = session.query(ExecutionMetric).order_by(
                ExecutionMetric.created_at.desc()
            ).limit(limit).all()
            
            # Expunge all objects
            for obj in results:
                session.expunge(obj)
            
            logger.debug(f"Retrieved {len(results)} recent executions")
            return results
    
    def get_daily_metrics(self, date: Optional[datetime] = None) -> Dict[str, Any]:
        """
        Get metrics for a specific day.
        
        Args:
            date: Date to get metrics for (defaults to today)
            
        Returns:
            Dictionary with daily metrics.
        """
        if date is None:
            date = datetime.now(UTC)
        
        # Set to start of day
        start_date = date.replace(hour=0, minute=0, second=0, microsecond=0)
        end_date = start_date + timedelta(days=1)
        
        with self.get_session() as session:
            executions = session.query(ExecutionMetric).filter(
                ExecutionMetric.created_at >= start_date,
                ExecutionMetric.created_at < end_date
            ).all()
            
            total_executions = len(executions)
            
            if total_executions == 0:
                return {
                    "date": start_date.date(),
                    "total_executions": 0,
                    "successful_executions": 0,
                    "failed_executions": 0,
                    "success_rate": 0.0,
                    "total_duration": 0.0,
                    "average_duration": 0.0,
                    "cache_hits": 0,
                    "cache_hit_rate": 0.0,
                }
            
            successful = sum(1 for e in executions if e.success)
            failed = total_executions - successful
            total_duration = sum(e.total_duration_seconds for e in executions)
            cache_hits = sum(1 for e in executions if e.cache_hit)
            
            metrics = {
                "date": start_date.date(),
                "total_executions": total_executions,
                "successful_executions": successful,
                "failed_executions": failed,
                "success_rate": (successful / total_executions * 100),
                "total_duration": total_duration,
                "average_duration": total_duration / total_executions,
                "cache_hits": cache_hits,
                "cache_hit_rate": (cache_hits / total_executions * 100),
            }
            
            logger.debug(f"Daily metrics for {start_date.date()}: {metrics}")
            return metrics
    
    def get_monthly_metrics(
        self,
        year: Optional[int] = None,
        month: Optional[int] = None,
    ) -> Dict[str, Any]:
        """
        Get metrics for a specific month.
        
        Args:
            year: Year (defaults to current year)
            month: Month (1-12, defaults to current month)
            
        Returns:
            Dictionary with monthly metrics.
            
        Raises:
            ValueError: If month is not between 1 and 12.
        """
        now = datetime.now(UTC)
        year = year or now.year
        month = month or now.month
        
        if not 1 <= month <= 12:
            raise ValueError(f"Month must be between 1 and 12, got {month}")
        
        # Calculate start and end dates for the month
        start_date = datetime(year, month, 1, tzinfo=UTC)
        
        if month == 12:
            end_date = datetime(year + 1, 1, 1, tzinfo=UTC)
        else:
            end_date = datetime(year, month + 1, 1, tzinfo=UTC)
        
        with self.get_session() as session:
            executions = session.query(ExecutionMetric).filter(
                ExecutionMetric.created_at >= start_date,
                ExecutionMetric.created_at < end_date
            ).all()
            
            total_executions = len(executions)
            
            if total_executions == 0:
                return {
                    "year": year,
                    "month": month,
                    "total_executions": 0,
                    "successful_executions": 0,
                    "failed_executions": 0,
                    "success_rate": 0.0,
                    "total_duration": 0.0,
                    "average_duration": 0.0,
                    "cache_hits": 0,
                    "cache_hit_rate": 0.0,
                }
            
            successful = sum(1 for e in executions if e.success)
            failed = total_executions - successful
            total_duration = sum(e.total_duration_seconds for e in executions)
            cache_hits = sum(1 for e in executions if e.cache_hit)
            
            metrics = {
                "year": year,
                "month": month,
                "total_executions": total_executions,
                "successful_executions": successful,
                "failed_executions": failed,
                "success_rate": (successful / total_executions * 100),
                "total_duration": total_duration,
                "average_duration": total_duration / total_executions,
                "cache_hits": cache_hits,
                "cache_hit_rate": (cache_hits / total_executions * 100),
            }
            
            logger.debug(f"Monthly metrics for {year}-{month:02d}: {metrics}")
            return metrics
    
    def get_slowest_executions(self, limit: int = 10) -> List[ExecutionMetric]:
        """
        Get slowest executions by duration.
        
        Args:
            limit: Maximum number of executions to return
            
        Returns:
            List of execution metric records ordered by duration (descending).
        """
        with self.get_session() as session:
            results = session.query(ExecutionMetric).order_by(
                ExecutionMetric.total_duration_seconds.desc()
            ).limit(limit).all()
            
            # Expunge all objects
            for obj in results:
                session.expunge(obj)
            
            logger.debug(f"Retrieved {len(results)} slowest executions")
            return results
    
    def get_fastest_executions(self, limit: int = 10) -> List[ExecutionMetric]:
        """
        Get fastest executions by duration.
        
        Args:
            limit: Maximum number of executions to return
            
        Returns:
            List of execution metric records ordered by duration (ascending).
        """
        with self.get_session() as session:
            results = session.query(ExecutionMetric).order_by(
                ExecutionMetric.total_duration_seconds.asc()
            ).limit(limit).all()
            
            # Expunge all objects
            for obj in results:
                session.expunge(obj)
            
            logger.debug(f"Retrieved {len(results)} fastest executions")
            return results

