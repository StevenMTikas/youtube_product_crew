"""
Database manager for API cost tracking.

This module provides database operations for storing and retrieving API cost records,
including aggregations by execution, product, agent, and time period.
"""

# Standard library imports
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional

# Third-party imports
from sqlalchemy import func

# Local application imports
from .base_database import BaseDBManager
from .cost_tracker import APICostRecord
from .logging_config import get_logger

logger = get_logger(__name__)

# Cost database file name
COST_DB_NAME = "api_costs.db"


class CostDBManager(BaseDBManager[APICostRecord]):
    """Database manager for API cost records."""
    
    def __init__(self, database_path: Optional[Path] = None) -> None:
        """
        Initialize the cost database manager.
        
        Args:
            database_path: Optional path to database file. If None, uses default location.
            
        Raises:
            ValueError: When database_path is invalid.
            SQLAlchemyError: When database connection fails.
        """
        if database_path is None:
            # Default to src directory
            database_path = Path(__file__).parent / COST_DB_NAME
        
        database_url = f"sqlite:///{database_path}"
        super().__init__(database_url, APICostRecord)
        logger.info(f"Cost database initialized at: {database_path}")
    
    def add_cost_record(
        self,
        execution_id: str,
        product_name: str,
        model_name: str,
        model_provider: str,
        cost_usd: float,
        **kwargs: Any,
    ) -> APICostRecord:
        """
        Add a new cost record to the database.
        
        Args:
            execution_id: Unique identifier for the crew execution
            product_name: Name of the product being processed
            model_name: Name of the AI model used
            model_provider: Provider of the model (openai, deepseek, gemini)
            cost_usd: Calculated cost in USD
            **kwargs: Additional fields (agent_name, tokens_input, tokens_output, etc.)
            
        Returns:
            The newly created cost record.
            
        Raises:
            ValueError: If required fields are invalid.
            IntegrityError: If database constraint is violated.
            SQLAlchemyError: If database operation fails.
        """
        logger.debug(f"Adding cost record for execution {execution_id}: ${cost_usd:.6f}")
        
        return self.add(
            execution_id=execution_id,
            product_name=product_name,
            model_name=model_name,
            model_provider=model_provider,
            cost_usd=cost_usd,
            **kwargs,
        )
    
    def get_execution_cost(self, execution_id: str) -> float:
        """
        Get total cost for a specific execution.
        
        Args:
            execution_id: Unique identifier for the crew execution
            
        Returns:
            Total cost in USD for this execution.
        """
        with self.get_session() as session:
            result = session.query(func.sum(APICostRecord.cost_usd)).filter(
                APICostRecord.execution_id == execution_id
            ).scalar()
            
            total_cost = result if result is not None else 0.0
            logger.debug(f"Total cost for execution {execution_id}: ${total_cost:.6f}")
            return total_cost
    
    def get_execution_records(self, execution_id: str) -> List[APICostRecord]:
        """
        Get all cost records for a specific execution.
        
        Args:
            execution_id: Unique identifier for the crew execution
            
        Returns:
            List of cost records for this execution.
        """
        with self.get_session() as session:
            results = session.query(APICostRecord).filter(
                APICostRecord.execution_id == execution_id
            ).order_by(APICostRecord.created_at.asc()).all()
            
            # Expunge all objects
            for obj in results:
                session.expunge(obj)
            
            logger.debug(f"Found {len(results)} cost records for execution {execution_id}")
            return results
    
    def get_product_cost(self, product_name: str) -> float:
        """
        Get total cost for all executions of a specific product.
        
        Args:
            product_name: Name of the product
            
        Returns:
            Total cost in USD for this product across all executions.
        """
        with self.get_session() as session:
            result = session.query(func.sum(APICostRecord.cost_usd)).filter(
                APICostRecord.product_name == product_name
            ).scalar()
            
            total_cost = result if result is not None else 0.0
            logger.debug(f"Total cost for product '{product_name}': ${total_cost:.6f}")
            return total_cost
    
    def get_cost_by_agent(self, execution_id: str) -> Dict[str, float]:
        """
        Get cost breakdown by agent for a specific execution.
        
        Args:
            execution_id: Unique identifier for the crew execution
            
        Returns:
            Dictionary mapping agent names to their total costs.
        """
        with self.get_session() as session:
            results = session.query(
                APICostRecord.agent_name,
                func.sum(APICostRecord.cost_usd).label("total_cost")
            ).filter(
                APICostRecord.execution_id == execution_id
            ).group_by(
                APICostRecord.agent_name
            ).all()
            
            cost_breakdown = {
                agent_name or "Unknown": float(total_cost)
                for agent_name, total_cost in results
            }
            
            logger.debug(f"Cost breakdown by agent for {execution_id}: {cost_breakdown}")
            return cost_breakdown
    
    def get_cost_by_model(self, execution_id: str) -> Dict[str, float]:
        """
        Get cost breakdown by model for a specific execution.
        
        Args:
            execution_id: Unique identifier for the crew execution
            
        Returns:
            Dictionary mapping model names to their total costs.
        """
        with self.get_session() as session:
            results = session.query(
                APICostRecord.model_name,
                func.sum(APICostRecord.cost_usd).label("total_cost")
            ).filter(
                APICostRecord.execution_id == execution_id
            ).group_by(
                APICostRecord.model_name
            ).all()
            
            cost_breakdown = {
                model_name: float(total_cost)
                for model_name, total_cost in results
            }
            
            logger.debug(f"Cost breakdown by model for {execution_id}: {cost_breakdown}")
            return cost_breakdown
    
    def get_cost_by_provider(self, execution_id: str) -> Dict[str, float]:
        """
        Get cost breakdown by provider for a specific execution.
        
        Args:
            execution_id: Unique identifier for the crew execution
            
        Returns:
            Dictionary mapping provider names to their total costs.
        """
        with self.get_session() as session:
            results = session.query(
                APICostRecord.model_provider,
                func.sum(APICostRecord.cost_usd).label("total_cost")
            ).filter(
                APICostRecord.execution_id == execution_id
            ).group_by(
                APICostRecord.model_provider
            ).all()
            
            cost_breakdown = {
                provider: float(total_cost)
                for provider, total_cost in results
            }
            
            logger.debug(f"Cost breakdown by provider for {execution_id}: {cost_breakdown}")
            return cost_breakdown
    
    def get_monthly_cost(self, year: Optional[int] = None, month: Optional[int] = None) -> float:
        """
        Get total cost for a specific month.
        
        Args:
            year: Year (defaults to current year)
            month: Month (1-12, defaults to current month)
            
        Returns:
            Total cost in USD for the specified month.
            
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
            result = session.query(func.sum(APICostRecord.cost_usd)).filter(
                APICostRecord.created_at >= start_date,
                APICostRecord.created_at < end_date
            ).scalar()
            
            total_cost = result if result is not None else 0.0
            logger.debug(f"Total cost for {year}-{month:02d}: ${total_cost:.6f}")
            return total_cost
    
    def get_daily_cost(self, date: Optional[datetime] = None) -> float:
        """
        Get total cost for a specific day.
        
        Args:
            date: Date to get costs for (defaults to today)
            
        Returns:
            Total cost in USD for the specified day.
        """
        if date is None:
            date = datetime.now(UTC)
        
        # Set to start of day
        start_date = date.replace(hour=0, minute=0, second=0, microsecond=0)
        end_date = start_date + timedelta(days=1)
        
        with self.get_session() as session:
            result = session.query(func.sum(APICostRecord.cost_usd)).filter(
                APICostRecord.created_at >= start_date,
                APICostRecord.created_at < end_date
            ).scalar()
            
            total_cost = result if result is not None else 0.0
            logger.debug(f"Total cost for {start_date.date()}: ${total_cost:.6f}")
            return total_cost
    
    def get_recent_executions(self, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Get summary of recent executions with their costs.
        
        Args:
            limit: Maximum number of executions to return
            
        Returns:
            List of dictionaries containing execution summaries.
        """
        with self.get_session() as session:
            results = session.query(
                APICostRecord.execution_id,
                APICostRecord.product_name,
                func.min(APICostRecord.created_at).label("start_time"),
                func.sum(APICostRecord.cost_usd).label("total_cost"),
                func.count(APICostRecord.id).label("api_calls")
            ).group_by(
                APICostRecord.execution_id,
                APICostRecord.product_name
            ).order_by(
                func.min(APICostRecord.created_at).desc()
            ).limit(limit).all()
            
            executions = [
                {
                    "execution_id": execution_id,
                    "product_name": product_name,
                    "start_time": start_time,
                    "total_cost": float(total_cost),
                    "api_calls": api_calls,
                }
                for execution_id, product_name, start_time, total_cost, api_calls in results
            ]
            
            logger.debug(f"Retrieved {len(executions)} recent executions")
            return executions
    
    def get_total_cost(self) -> float:
        """
        Get total cost across all executions.
        
        Returns:
            Total cost in USD across all recorded API calls.
        """
        with self.get_session() as session:
            result = session.query(func.sum(APICostRecord.cost_usd)).scalar()
            
            total_cost = result if result is not None else 0.0
            logger.debug(f"Total cost across all executions: ${total_cost:.6f}")
            return total_cost
    
    def check_budget_alert(
        self,
        budget_limit: float,
        period: str = "monthly"
    ) -> Dict[str, Any]:
        """
        Check if current spending exceeds or approaches budget limit.
        
        Args:
            budget_limit: Budget limit in USD
            period: Time period to check ('daily', 'monthly', 'total')
            
        Returns:
            Dictionary with alert status and details.
            
        Raises:
            ValueError: If period is invalid.
        """
        if period == "daily":
            current_cost = self.get_daily_cost()
        elif period == "monthly":
            current_cost = self.get_monthly_cost()
        elif period == "total":
            current_cost = self.get_total_cost()
        else:
            raise ValueError(f"Invalid period: {period}. Must be 'daily', 'monthly', or 'total'")
        
        percentage = (current_cost / budget_limit * 100) if budget_limit > 0 else 0
        
        # Determine alert level
        if percentage >= 100:
            alert_level = "critical"
            message = f"Budget exceeded! ${current_cost:.2f} / ${budget_limit:.2f}"
        elif percentage >= 90:
            alert_level = "warning"
            message = f"Budget at {percentage:.1f}%: ${current_cost:.2f} / ${budget_limit:.2f}"
        elif percentage >= 75:
            alert_level = "caution"
            message = f"Budget at {percentage:.1f}%: ${current_cost:.2f} / ${budget_limit:.2f}"
        else:
            alert_level = "ok"
            message = f"Budget OK: ${current_cost:.2f} / ${budget_limit:.2f} ({percentage:.1f}%)"
        
        alert = {
            "alert_level": alert_level,
            "current_cost": current_cost,
            "budget_limit": budget_limit,
            "percentage": percentage,
            "message": message,
            "period": period,
        }
        
        logger.info(f"Budget check ({period}): {message}")
        
        return alert

