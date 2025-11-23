"""
GUI handler functions for API cost tracking and display.

This module provides Gradio interface handlers for displaying and managing
API cost information, including execution costs, monthly totals, and budget alerts.
"""

# Standard library imports
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

# Local application imports
from .cost_database import CostDBManager
from .logging_config import get_logger

logger = get_logger(__name__)


def _format_cost(cost: float) -> str:
    """
    Format cost value for display.
    
    Args:
        cost: Cost in USD
        
    Returns:
        Formatted cost string with currency symbol.
    """
    return f"${cost:.4f}"


def _format_percentage(value: float) -> str:
    """
    Format percentage value for display.
    
    Args:
        value: Percentage value (0-100)
        
    Returns:
        Formatted percentage string.
    """
    return f"{value:.1f}%"


def get_execution_cost_interface(execution_id: str) -> str:
    """
    Get cost breakdown for a specific execution.
    
    Args:
        execution_id: Unique identifier for the crew execution
        
    Returns:
        Formatted string with cost breakdown.
    """
    try:
        if not execution_id or not execution_id.strip():
            return "❌ Error: Please enter an execution ID"
        
        db_manager = CostDBManager()
        
        # Get total cost
        total_cost = db_manager.get_execution_cost(execution_id)
        
        if total_cost == 0:
            return f"ℹ️ No cost records found for execution: {execution_id}"
        
        # Get cost records
        records = db_manager.get_execution_records(execution_id)
        
        # Get breakdowns
        cost_by_agent = db_manager.get_cost_by_agent(execution_id)
        cost_by_model = db_manager.get_cost_by_model(execution_id)
        cost_by_provider = db_manager.get_cost_by_provider(execution_id)
        
        # Build result string
        result = f"💰 **Cost Report for Execution: {execution_id}**\n\n"
        result += f"**Total Cost:** {_format_cost(total_cost)}\n"
        result += f"**Total API Calls:** {len(records)}\n\n"
        
        # Cost by provider
        result += "**Cost by Provider:**\n"
        for provider, cost in sorted(cost_by_provider.items()):
            percentage = (cost / total_cost * 100) if total_cost > 0 else 0
            result += f"  - {provider.title()}: {_format_cost(cost)} ({_format_percentage(percentage)})\n"
        result += "\n"
        
        # Cost by agent
        result += "**Cost by Agent:**\n"
        for agent, cost in sorted(cost_by_agent.items()):
            percentage = (cost / total_cost * 100) if total_cost > 0 else 0
            result += f"  - {agent}: {_format_cost(cost)} ({_format_percentage(percentage)})\n"
        result += "\n"
        
        # Cost by model
        result += "**Cost by Model:**\n"
        for model, cost in sorted(cost_by_model.items()):
            percentage = (cost / total_cost * 100) if total_cost > 0 else 0
            result += f"  - {model}: {_format_cost(cost)} ({_format_percentage(percentage)})\n"
        
        logger.info(f"Retrieved cost report for execution {execution_id}: {_format_cost(total_cost)}")
        return result
        
    except Exception as e:
        error_msg = f"❌ Error retrieving execution cost: {e}"
        logger.error(f"Error in get_execution_cost_interface: {e}")
        return error_msg


def get_monthly_costs_interface(year: Optional[int] = None, month: Optional[int] = None) -> str:
    """
    Get monthly cost summary.
    
    Args:
        year: Year (defaults to current year)
        month: Month (1-12, defaults to current month)
        
    Returns:
        Formatted string with monthly cost summary.
    """
    try:
        now = datetime.now(UTC)
        year = year or now.year
        month = month or now.month
        
        db_manager = CostDBManager()
        
        # Get monthly cost
        monthly_cost = db_manager.get_monthly_cost(year, month)
        
        # Get daily cost (for today)
        daily_cost = db_manager.get_daily_cost()
        
        # Get total cost
        total_cost = db_manager.get_total_cost()
        
        # Build result string
        result = f"📊 **Monthly Cost Summary**\n\n"
        result += f"**Month:** {year}-{month:02d}\n"
        result += f"**Monthly Total:** {_format_cost(monthly_cost)}\n"
        result += f"**Today's Cost:** {_format_cost(daily_cost)}\n"
        result += f"**All-Time Total:** {_format_cost(total_cost)}\n"
        
        logger.info(f"Retrieved monthly costs for {year}-{month:02d}: {_format_cost(monthly_cost)}")
        return result
        
    except ValueError as e:
        error_msg = f"❌ Invalid month or year: {e}"
        logger.error(f"ValueError in get_monthly_costs_interface: {e}")
        return error_msg
    except Exception as e:
        error_msg = f"❌ Error retrieving monthly costs: {e}"
        logger.error(f"Error in get_monthly_costs_interface: {e}")
        return error_msg


def get_recent_executions_interface(limit: int = 10) -> str:
    """
    Get summary of recent executions with costs.
    
    Args:
        limit: Maximum number of executions to show
        
    Returns:
        Formatted string with recent executions.
    """
    try:
        if limit < 1:
            limit = 10
        elif limit > 100:
            limit = 100
        
        db_manager = CostDBManager()
        executions = db_manager.get_recent_executions(limit)
        
        if not executions:
            return "ℹ️ No executions found"
        
        result = f"📋 **Recent Executions (Last {len(executions)})**\n\n"
        
        for i, exec_data in enumerate(executions, 1):
            exec_id = exec_data["execution_id"]
            product = exec_data["product_name"]
            cost = exec_data["total_cost"]
            api_calls = exec_data["api_calls"]
            start_time = exec_data["start_time"]
            
            # Format timestamp
            time_str = start_time.strftime("%Y-%m-%d %H:%M:%S")
            
            result += f"{i}. **{product}**\n"
            result += f"   - ID: `{exec_id}`\n"
            result += f"   - Cost: {_format_cost(cost)} ({api_calls} API calls)\n"
            result += f"   - Time: {time_str}\n\n"
        
        logger.info(f"Retrieved {len(executions)} recent executions")
        return result
        
    except Exception as e:
        error_msg = f"❌ Error retrieving recent executions: {e}"
        logger.error(f"Error in get_recent_executions_interface: {e}")
        return error_msg


def check_budget_alert_interface(
    budget_limit: float,
    period: str = "monthly"
) -> Tuple[str, str]:
    """
    Check budget status and return alert.
    
    Args:
        budget_limit: Budget limit in USD
        period: Time period ('daily', 'monthly', 'total')
        
    Returns:
        Tuple of (alert_message, alert_color_html)
    """
    try:
        if budget_limit <= 0:
            return "❌ Error: Budget limit must be positive", "red"
        
        if period not in ["daily", "monthly", "total"]:
            return "❌ Error: Period must be 'daily', 'monthly', or 'total'", "red"
        
        db_manager = CostDBManager()
        alert = db_manager.check_budget_alert(budget_limit, period)
        
        # Determine emoji and color based on alert level
        alert_level = alert["alert_level"]
        message = alert["message"]
        percentage = alert["percentage"]
        
        if alert_level == "critical":
            emoji = "🚨"
            color = "red"
        elif alert_level == "warning":
            emoji = "⚠️"
            color = "orange"
        elif alert_level == "caution":
            emoji = "⚡"
            color = "yellow"
        else:
            emoji = "✅"
            color = "green"
        
        result = f"{emoji} **Budget Alert ({period.title()})**\n\n"
        result += f"{message}\n\n"
        result += f"**Status:** {alert_level.upper()}\n"
        result += f"**Period:** {period.title()}\n"
        
        logger.info(f"Budget check ({period}): {alert_level} at {percentage:.1f}%")
        
        return result, color
        
    except ValueError as e:
        error_msg = f"❌ Invalid input: {e}"
        logger.error(f"ValueError in check_budget_alert_interface: {e}")
        return error_msg, "red"
    except Exception as e:
        error_msg = f"❌ Error checking budget: {e}"
        logger.error(f"Error in check_budget_alert_interface: {e}")
        return error_msg, "red"


def get_cost_statistics_interface() -> str:
    """
    Get overall cost statistics.
    
    Returns:
        Formatted string with cost statistics.
    """
    try:
        db_manager = CostDBManager()
        
        # Get various statistics
        total_cost = db_manager.get_total_cost()
        monthly_cost = db_manager.get_monthly_cost()
        daily_cost = db_manager.get_daily_cost()
        recent_executions = db_manager.get_recent_executions(5)
        
        result = "📈 **Cost Statistics**\n\n"
        
        result += "**Overview:**\n"
        result += f"  - All-Time Total: {_format_cost(total_cost)}\n"
        result += f"  - This Month: {_format_cost(monthly_cost)}\n"
        result += f"  - Today: {_format_cost(daily_cost)}\n"
        result += f"  - Total Executions: {len(recent_executions)}\n\n"
        
        if recent_executions:
            # Calculate average cost per execution
            total_exec_cost = sum(e["total_cost"] for e in recent_executions)
            avg_cost = total_exec_cost / len(recent_executions)
            
            result += "**Recent Averages (Last 5 Executions):**\n"
            result += f"  - Average Cost per Execution: {_format_cost(avg_cost)}\n"
            
            # Find most expensive execution
            most_expensive = max(recent_executions, key=lambda x: x["total_cost"])
            result += f"  - Highest Cost: {_format_cost(most_expensive['total_cost'])} "
            result += f"({most_expensive['product_name']})\n"
        
        logger.info("Retrieved cost statistics")
        return result
        
    except Exception as e:
        error_msg = f"❌ Error retrieving statistics: {e}"
        logger.error(f"Error in get_cost_statistics_interface: {e}")
        return error_msg


def export_cost_data_interface(
    output_format: str = "csv",
    execution_id: Optional[str] = None
) -> str:
    """
    Export cost data to CSV or JSON.
    
    Args:
        output_format: Output format ('csv' or 'json')
        execution_id: Optional execution ID to filter by
        
    Returns:
        Success or error message with file path.
    """
    try:
        import csv
        import json
        
        db_manager = CostDBManager()
        
        # Get records
        if execution_id and execution_id.strip():
            records = db_manager.get_execution_records(execution_id.strip())
            filename_prefix = f"cost_data_{execution_id}"
        else:
            records = db_manager.get_all(active_only=False)
            filename_prefix = "cost_data_all"
        
        if not records:
            return "ℹ️ No cost records found to export"
        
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
                    "ID", "Execution ID", "Product Name", "Agent", "Model",
                    "Provider", "Input Tokens", "Output Tokens", "Images",
                    "Image Size", "Image Quality", "Cost USD", "Created At"
                ])
                
                # Write data
                for record in records:
                    writer.writerow([
                        record.id,
                        record.execution_id,
                        record.product_name,
                        record.agent_name or "",
                        record.model_name,
                        record.model_provider,
                        record.tokens_input,
                        record.tokens_output,
                        record.images_generated,
                        record.image_size or "",
                        record.image_quality or "",
                        f"{record.cost_usd:.6f}",
                        record.created_at.isoformat(),
                    ])
            
            result = f"✅ Exported {len(records)} records to CSV:\n{filepath}"
            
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
                    "agent_name": record.agent_name,
                    "model_name": record.model_name,
                    "model_provider": record.model_provider,
                    "tokens_input": record.tokens_input,
                    "tokens_output": record.tokens_output,
                    "images_generated": record.images_generated,
                    "image_size": record.image_size,
                    "image_quality": record.image_quality,
                    "cost_usd": record.cost_usd,
                    "created_at": record.created_at.isoformat(),
                })
            
            with open(filepath, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
            
            result = f"✅ Exported {len(records)} records to JSON:\n{filepath}"
            
        else:
            return f"❌ Invalid format: {output_format}. Use 'csv' or 'json'"
        
        logger.info(f"Exported {len(records)} cost records to {filepath}")
        return result
        
    except Exception as e:
        error_msg = f"❌ Error exporting cost data: {e}"
        logger.error(f"Error in export_cost_data_interface: {e}")
        return error_msg

