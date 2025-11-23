"""
GUI handler functions for performance metrics display and management.

This module provides Gradio interface handlers for displaying and analyzing
execution metrics, including timing, success rates, and task performance.
"""

# Standard library imports
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

# Local application imports
from .logging_config import get_logger
from .metrics_database import MetricsDBManager

logger = get_logger(__name__)


def _format_duration(seconds: float) -> str:
    """
    Format duration for display.
    
    Args:
        seconds: Duration in seconds
        
    Returns:
        Formatted duration string.
    """
    if seconds < 60:
        return f"{seconds:.2f}s"
    elif seconds < 3600:
        minutes = seconds / 60
        return f"{minutes:.2f}m"
    else:
        hours = seconds / 3600
        return f"{hours:.2f}h"


def _format_percentage(value: float) -> str:
    """
    Format percentage value for display.
    
    Args:
        value: Percentage value (0-100)
        
    Returns:
        Formatted percentage string.
    """
    return f"{value:.1f}%"


def get_execution_metrics_interface(execution_id: str) -> str:
    """
    Get detailed metrics for a specific execution.
    
    Args:
        execution_id: Unique identifier for the execution
        
    Returns:
        Formatted string with execution metrics.
    """
    try:
        if not execution_id or not execution_id.strip():
            return "❌ Error: Please enter an execution ID"
        
        db_manager = MetricsDBManager()
        
        # Get execution metric
        exec_metric = db_manager.get_execution_metric(execution_id)
        
        if not exec_metric:
            return f"ℹ️ No metrics found for execution: {execution_id}"
        
        # Get task metrics
        task_metrics = db_manager.get_task_metrics(execution_id)
        
        # Build result string
        result = f"📊 **Execution Metrics for: {execution_id}**\n\n"
        
        # Basic info
        result += f"**Product:** {exec_metric.product_name}\n"
        result += f"**Status:** {'✅ Success' if exec_metric.success else '❌ Failed'}\n"
        result += f"**Duration:** {_format_duration(exec_metric.total_duration_seconds)}\n"
        result += f"**Started:** {exec_metric.start_time.strftime('%Y-%m-%d %H:%M:%S')}\n"
        result += f"**Ended:** {exec_metric.end_time.strftime('%Y-%m-%d %H:%M:%S')}\n\n"
        
        # Task summary
        result += "**Task Summary:**\n"
        result += f"  - Total Tasks: {exec_metric.total_tasks}\n"
        result += f"  - Completed: {exec_metric.completed_tasks}\n"
        result += f"  - Failed: {exec_metric.failed_tasks}\n\n"
        
        # Cache metrics
        result += "**Cache Performance:**\n"
        result += f"  - Cache Hit: {'Yes' if exec_metric.cache_hit else 'No'}\n"
        result += f"  - Cache Hit Rate: {_format_percentage(exec_metric.cache_hit_rate)}\n\n"
        
        # Task details
        if task_metrics:
            result += "**Task Details:**\n"
            for task in task_metrics:
                status_icon = "✅" if task.success else "❌"
                result += f"  {status_icon} **{task.task_name}**\n"
                result += f"     Duration: {_format_duration(task.duration_seconds)}\n"
                if task.agent_name:
                    result += f"     Agent: {task.agent_name}\n"
                if not task.success and task.error_message:
                    result += f"     Error: {task.error_message}\n"
            result += "\n"
        
        # Error message if failed
        if not exec_metric.success and exec_metric.error_message:
            result += f"**Error Message:**\n{exec_metric.error_message}\n"
        
        logger.info(f"Retrieved metrics for execution {execution_id}")
        return result
        
    except Exception as e:
        error_msg = f"❌ Error retrieving execution metrics: {e}"
        logger.error(f"Error in get_execution_metrics_interface: {e}")
        return error_msg


def get_performance_summary_interface() -> str:
    """
    Get overall performance summary.
    
    Returns:
        Formatted string with performance summary.
    """
    try:
        db_manager = MetricsDBManager()
        
        # Get recent executions
        recent_executions = db_manager.get_recent_executions(limit=10)
        
        if not recent_executions:
            return "ℹ️ No execution metrics found"
        
        # Calculate statistics
        success_rate = db_manager.get_success_rate()
        avg_duration = db_manager.get_average_duration()
        cache_hit_rate = db_manager.get_cache_hit_rate()
        
        # Build result string
        result = "📈 **Performance Summary**\n\n"
        
        result += "**Overall Statistics:**\n"
        result += f"  - Total Executions: {len(recent_executions)}\n"
        result += f"  - Success Rate: {_format_percentage(success_rate)}\n"
        result += f"  - Average Duration: {_format_duration(avg_duration)}\n"
        result += f"  - Cache Hit Rate: {_format_percentage(cache_hit_rate)}\n\n"
        
        # Recent executions
        result += "**Recent Executions:**\n"
        for i, exec_metric in enumerate(recent_executions[:5], 1):
            status_icon = "✅" if exec_metric.success else "❌"
            result += f"{i}. {status_icon} **{exec_metric.product_name}**\n"
            result += f"   - Duration: {_format_duration(exec_metric.total_duration_seconds)}\n"
            result += f"   - Time: {exec_metric.start_time.strftime('%Y-%m-%d %H:%M:%S')}\n"
            result += f"   - ID: `{exec_metric.execution_id}`\n\n"
        
        logger.info("Retrieved performance summary")
        return result
        
    except Exception as e:
        error_msg = f"❌ Error retrieving performance summary: {e}"
        logger.error(f"Error in get_performance_summary_interface: {e}")
        return error_msg


def get_task_performance_interface(task_name: Optional[str] = None) -> str:
    """
    Get performance statistics for tasks.
    
    Args:
        task_name: Optional task name to filter by
        
    Returns:
        Formatted string with task performance statistics.
    """
    try:
        db_manager = MetricsDBManager()
        
        # Get task performance
        stats = db_manager.get_task_performance(task_name)
        
        if stats["total_executions"] == 0:
            task_desc = f"task '{task_name}'" if task_name else "any tasks"
            return f"ℹ️ No performance data found for {task_desc}"
        
        # Build result string
        task_title = f"'{task_name}'" if task_name else "All Tasks"
        result = f"⚙️ **Task Performance: {task_title}**\n\n"
        
        result += "**Execution Statistics:**\n"
        result += f"  - Total Executions: {stats['total_executions']}\n"
        result += f"  - Successful: {stats['successful_executions']}\n"
        result += f"  - Failed: {stats['failed_executions']}\n"
        result += f"  - Success Rate: {_format_percentage(stats['success_rate'])}\n\n"
        
        result += "**Timing Statistics:**\n"
        result += f"  - Average Duration: {_format_duration(stats['average_duration'])}\n"
        result += f"  - Minimum Duration: {_format_duration(stats['min_duration'])}\n"
        result += f"  - Maximum Duration: {_format_duration(stats['max_duration'])}\n"
        
        logger.info(f"Retrieved task performance for '{task_name or 'all'}'")
        return result
        
    except Exception as e:
        error_msg = f"❌ Error retrieving task performance: {e}"
        logger.error(f"Error in get_task_performance_interface: {e}")
        return error_msg


def get_product_metrics_interface(product_name: str) -> str:
    """
    Get metrics for a specific product.
    
    Args:
        product_name: Name of the product
        
    Returns:
        Formatted string with product metrics.
    """
    try:
        if not product_name or not product_name.strip():
            return "❌ Error: Please enter a product name"
        
        db_manager = MetricsDBManager()
        
        # Get product metrics
        product_metrics = db_manager.get_product_metrics(product_name)
        
        if not product_metrics:
            return f"ℹ️ No metrics found for product: {product_name}"
        
        # Calculate statistics
        total_executions = len(product_metrics)
        successful = sum(1 for m in product_metrics if m.success)
        failed = total_executions - successful
        success_rate = (successful / total_executions * 100) if total_executions > 0 else 0.0
        
        total_duration = sum(m.total_duration_seconds for m in product_metrics)
        avg_duration = total_duration / total_executions
        
        cache_hits = sum(1 for m in product_metrics if m.cache_hit)
        cache_hit_rate = (cache_hits / total_executions * 100) if total_executions > 0 else 0.0
        
        # Build result string
        result = f"📦 **Product Metrics: {product_name}**\n\n"
        
        result += "**Execution Statistics:**\n"
        result += f"  - Total Executions: {total_executions}\n"
        result += f"  - Successful: {successful}\n"
        result += f"  - Failed: {failed}\n"
        result += f"  - Success Rate: {_format_percentage(success_rate)}\n\n"
        
        result += "**Performance:**\n"
        result += f"  - Total Time: {_format_duration(total_duration)}\n"
        result += f"  - Average Duration: {_format_duration(avg_duration)}\n"
        result += f"  - Cache Hit Rate: {_format_percentage(cache_hit_rate)}\n\n"
        
        result += "**Recent Executions:**\n"
        for i, metric in enumerate(product_metrics[:5], 1):
            status_icon = "✅" if metric.success else "❌"
            result += f"{i}. {status_icon} {metric.start_time.strftime('%Y-%m-%d %H:%M:%S')}\n"
            result += f"   - Duration: {_format_duration(metric.total_duration_seconds)}\n"
            result += f"   - ID: `{metric.execution_id}`\n\n"
        
        logger.info(f"Retrieved metrics for product '{product_name}'")
        return result
        
    except Exception as e:
        error_msg = f"❌ Error retrieving product metrics: {e}"
        logger.error(f"Error in get_product_metrics_interface: {e}")
        return error_msg


def get_slowest_executions_interface(limit: int = 10) -> str:
    """
    Get slowest executions.
    
    Args:
        limit: Maximum number of executions to show
        
    Returns:
        Formatted string with slowest executions.
    """
    try:
        if limit < 1:
            limit = 10
        elif limit > 50:
            limit = 50
        
        db_manager = MetricsDBManager()
        executions = db_manager.get_slowest_executions(limit)
        
        if not executions:
            return "ℹ️ No executions found"
        
        result = f"🐌 **Slowest Executions (Top {len(executions)})**\n\n"
        
        for i, exec_metric in enumerate(executions, 1):
            status_icon = "✅" if exec_metric.success else "❌"
            result += f"{i}. {status_icon} **{exec_metric.product_name}**\n"
            result += f"   - Duration: {_format_duration(exec_metric.total_duration_seconds)}\n"
            result += f"   - Time: {exec_metric.start_time.strftime('%Y-%m-%d %H:%M:%S')}\n"
            result += f"   - Tasks: {exec_metric.completed_tasks}/{exec_metric.total_tasks}\n"
            result += f"   - ID: `{exec_metric.execution_id}`\n\n"
        
        logger.info(f"Retrieved {len(executions)} slowest executions")
        return result
        
    except Exception as e:
        error_msg = f"❌ Error retrieving slowest executions: {e}"
        logger.error(f"Error in get_slowest_executions_interface: {e}")
        return error_msg


def get_fastest_executions_interface(limit: int = 10) -> str:
    """
    Get fastest executions.
    
    Args:
        limit: Maximum number of executions to show
        
    Returns:
        Formatted string with fastest executions.
    """
    try:
        if limit < 1:
            limit = 10
        elif limit > 50:
            limit = 50
        
        db_manager = MetricsDBManager()
        executions = db_manager.get_fastest_executions(limit)
        
        if not executions:
            return "ℹ️ No executions found"
        
        result = f"⚡ **Fastest Executions (Top {len(executions)})**\n\n"
        
        for i, exec_metric in enumerate(executions, 1):
            status_icon = "✅" if exec_metric.success else "❌"
            result += f"{i}. {status_icon} **{exec_metric.product_name}**\n"
            result += f"   - Duration: {_format_duration(exec_metric.total_duration_seconds)}\n"
            result += f"   - Time: {exec_metric.start_time.strftime('%Y-%m-%d %H:%M:%S')}\n"
            result += f"   - Tasks: {exec_metric.completed_tasks}/{exec_metric.total_tasks}\n"
            result += f"   - Cache: {'Yes' if exec_metric.cache_hit else 'No'}\n"
            result += f"   - ID: `{exec_metric.execution_id}`\n\n"
        
        logger.info(f"Retrieved {len(executions)} fastest executions")
        return result
        
    except Exception as e:
        error_msg = f"❌ Error retrieving fastest executions: {e}"
        logger.error(f"Error in get_fastest_executions_interface: {e}")
        return error_msg


def get_monthly_metrics_interface(year: Optional[int] = None, month: Optional[int] = None) -> str:
    """
    Get monthly metrics summary.
    
    Args:
        year: Year (defaults to current year)
        month: Month (1-12, defaults to current month)
        
    Returns:
        Formatted string with monthly metrics.
    """
    try:
        now = datetime.now(UTC)
        year = year or now.year
        month = month or now.month
        
        db_manager = MetricsDBManager()
        
        # Get monthly metrics
        metrics = db_manager.get_monthly_metrics(year, month)
        
        # Build result string
        result = f"📅 **Monthly Metrics for {year}-{month:02d}**\n\n"
        
        result += "**Execution Statistics:**\n"
        result += f"  - Total Executions: {metrics['total_executions']}\n"
        result += f"  - Successful: {metrics['successful_executions']}\n"
        result += f"  - Failed: {metrics['failed_executions']}\n"
        result += f"  - Success Rate: {_format_percentage(metrics['success_rate'])}\n\n"
        
        result += "**Performance:**\n"
        result += f"  - Total Time: {_format_duration(metrics['total_duration'])}\n"
        result += f"  - Average Duration: {_format_duration(metrics['average_duration'])}\n\n"
        
        result += "**Cache Performance:**\n"
        result += f"  - Cache Hits: {metrics['cache_hits']}\n"
        result += f"  - Cache Hit Rate: {_format_percentage(metrics['cache_hit_rate'])}\n"
        
        logger.info(f"Retrieved monthly metrics for {year}-{month:02d}")
        return result
        
    except ValueError as e:
        error_msg = f"❌ Invalid month or year: {e}"
        logger.error(f"ValueError in get_monthly_metrics_interface: {e}")
        return error_msg
    except Exception as e:
        error_msg = f"❌ Error retrieving monthly metrics: {e}"
        logger.error(f"Error in get_monthly_metrics_interface: {e}")
        return error_msg


def export_metrics_data_interface(
    output_format: str = "csv",
    product_name: Optional[str] = None
) -> str:
    """
    Export metrics data to CSV or JSON.
    
    Args:
        output_format: Output format ('csv' or 'json')
        product_name: Optional product name to filter by
        
    Returns:
        Success or error message with file path.
    """
    try:
        import csv
        import json
        
        db_manager = MetricsDBManager()
        
        # Get records
        if product_name and product_name.strip():
            records = db_manager.get_product_metrics(product_name.strip())
            filename_prefix = f"metrics_{product_name.strip()}"
        else:
            records = db_manager.get_all(active_only=False)
            filename_prefix = "metrics_all"
        
        if not records:
            return "ℹ️ No metrics found to export"
        
        # Create output directory
        output_dir = Path(__file__).parent.parent.parent / "output"
        output_dir.mkdir(parents=True, exist_ok=True)
        
        timestamp = datetime.now(UTC).strftime("%Y%m%d_%H%M%S")
        
        if output_format.lower() == "csv":
            # Export to CSV
            filename = f"{filename_prefix}_{timestamp}.csv"
            filepath = output_dir / filename
            
            with open(filepath, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                
                # Write header
                writer.writerow([
                    "ID", "Execution ID", "Product Name", "Success", "Duration (s)",
                    "Start Time", "End Time", "Total Tasks", "Completed Tasks",
                    "Failed Tasks", "Cache Hit", "Cache Hit Rate (%)", "Error Message"
                ])
                
                # Write data
                for record in records:
                    writer.writerow([
                        record.id,
                        record.execution_id,
                        record.product_name,
                        "Yes" if record.success else "No",
                        f"{record.total_duration_seconds:.2f}",
                        record.start_time.isoformat(),
                        record.end_time.isoformat(),
                        record.total_tasks,
                        record.completed_tasks,
                        record.failed_tasks,
                        "Yes" if record.cache_hit else "No",
                        f"{record.cache_hit_rate:.2f}",
                        record.error_message or "",
                    ])
            
            result = f"✅ Exported {len(records)} metrics to CSV:\n{filepath}"
            
        elif output_format.lower() == "json":
            # Export to JSON
            filename = f"{filename_prefix}_{timestamp}.json"
            filepath = output_dir / filename
            
            # Convert records to dictionaries
            data = []
            for record in records:
                data.append({
                    "id": record.id,
                    "execution_id": record.execution_id,
                    "product_name": record.product_name,
                    "success": record.success,
                    "duration_seconds": record.total_duration_seconds,
                    "start_time": record.start_time.isoformat(),
                    "end_time": record.end_time.isoformat(),
                    "total_tasks": record.total_tasks,
                    "completed_tasks": record.completed_tasks,
                    "failed_tasks": record.failed_tasks,
                    "cache_hit": record.cache_hit,
                    "cache_hit_rate": record.cache_hit_rate,
                    "error_message": record.error_message,
                    "created_at": record.created_at.isoformat(),
                })
            
            with open(filepath, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
            
            result = f"✅ Exported {len(records)} metrics to JSON:\n{filepath}"
            
        else:
            return f"❌ Invalid format: {output_format}. Use 'csv' or 'json'"
        
        logger.info(f"Exported {len(records)} metrics to {filepath}")
        return result
        
    except Exception as e:
        error_msg = f"❌ Error exporting metrics data: {e}"
        logger.error(f"Error in export_metrics_data_interface: {e}")
        return error_msg

