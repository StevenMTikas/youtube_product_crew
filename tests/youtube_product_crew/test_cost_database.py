"""
Tests for the cost database module.

This module tests the CostDBManager class and database operations
for API cost tracking.
"""

# Standard library imports
import tempfile
from datetime import UTC, datetime, timedelta
from pathlib import Path

# Third-party imports
import pytest
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

# Local application imports
from src.youtube_product_crew.cost_database import CostDBManager


class TestCostDBManagerInitialization:
    """Test suite for CostDBManager initialization."""
    
    def test_initialization_with_path(self, tmp_path):
        """Test initialization with explicit database path."""
        db_path = tmp_path / "test_costs.db"
        db_manager = CostDBManager(db_path)
        
        assert db_path.exists()
        assert db_manager.model_class.__name__ == "APICostRecord"
    
    def test_initialization_default_path(self):
        """Test initialization with default path."""
        db_manager = CostDBManager()
        assert db_manager.model_class.__name__ == "APICostRecord"


class TestCostDBManagerCRUD:
    """Test suite for basic CRUD operations."""
    
    @pytest.fixture
    def db_manager(self, tmp_path):
        """Create a temporary database manager for testing."""
        db_path = tmp_path / "test_costs.db"
        return CostDBManager(db_path)
    
    def test_add_cost_record(self, db_manager):
        """Test adding a cost record."""
        record = db_manager.add_cost_record(
            execution_id="exec_test_001",
            product_name="Test Product",
            model_name="gpt-4",
            model_provider="openai",
            cost_usd=0.15,
            agent_name="Researcher",
            tokens_input=1000,
            tokens_output=2000,
        )
        
        assert record.id is not None
        assert record.execution_id == "exec_test_001"
        assert record.product_name == "Test Product"
        assert record.model_name == "gpt-4"
        assert record.model_provider == "openai"
        assert record.cost_usd == 0.15
        assert record.agent_name == "Researcher"
        assert record.tokens_input == 1000
        assert record.tokens_output == 2000
        assert record.images_generated == 0
    
    def test_add_image_cost_record(self, db_manager):
        """Test adding an image generation cost record."""
        record = db_manager.add_cost_record(
            execution_id="exec_test_002",
            product_name="Test Product",
            model_name="dall-e-3",
            model_provider="openai",
            cost_usd=0.32,
            images_generated=4,
            image_size="1024x1024",
            image_quality="hd",
        )
        
        assert record.images_generated == 4
        assert record.image_size == "1024x1024"
        assert record.image_quality == "hd"
    
    def test_get_execution_cost_single(self, db_manager):
        """Test getting cost for a single execution."""
        db_manager.add_cost_record(
            execution_id="exec_test_003",
            product_name="Test Product",
            model_name="gpt-4",
            model_provider="openai",
            cost_usd=0.10,
        )
        
        total_cost = db_manager.get_execution_cost("exec_test_003")
        assert abs(total_cost - 0.10) < 0.0001
    
    def test_get_execution_cost_multiple(self, db_manager):
        """Test getting cost for execution with multiple records."""
        execution_id = "exec_test_004"
        
        db_manager.add_cost_record(
            execution_id=execution_id,
            product_name="Test Product",
            model_name="gpt-4",
            model_provider="openai",
            cost_usd=0.10,
        )
        
        db_manager.add_cost_record(
            execution_id=execution_id,
            product_name="Test Product",
            model_name="dall-e-3",
            model_provider="openai",
            cost_usd=0.32,
        )
        
        total_cost = db_manager.get_execution_cost(execution_id)
        assert abs(total_cost - 0.42) < 0.0001
    
    def test_get_execution_cost_nonexistent(self, db_manager):
        """Test getting cost for nonexistent execution."""
        total_cost = db_manager.get_execution_cost("nonexistent")
        assert total_cost == 0.0
    
    def test_get_execution_records(self, db_manager):
        """Test getting all records for an execution."""
        execution_id = "exec_test_005"
        
        db_manager.add_cost_record(
            execution_id=execution_id,
            product_name="Test Product",
            model_name="gpt-4",
            model_provider="openai",
            cost_usd=0.10,
        )
        
        db_manager.add_cost_record(
            execution_id=execution_id,
            product_name="Test Product",
            model_name="gpt-4",
            model_provider="openai",
            cost_usd=0.20,
        )
        
        records = db_manager.get_execution_records(execution_id)
        assert len(records) == 2
        assert all(r.execution_id == execution_id for r in records)
    
    def test_get_product_cost(self, db_manager):
        """Test getting total cost for a product."""
        product_name = "Test Product Alpha"
        
        db_manager.add_cost_record(
            execution_id="exec_test_006",
            product_name=product_name,
            model_name="gpt-4",
            model_provider="openai",
            cost_usd=0.10,
        )
        
        db_manager.add_cost_record(
            execution_id="exec_test_007",
            product_name=product_name,
            model_name="gpt-4",
            model_provider="openai",
            cost_usd=0.15,
        )
        
        total_cost = db_manager.get_product_cost(product_name)
        assert abs(total_cost - 0.25) < 0.0001


class TestCostDBManagerBreakdowns:
    """Test suite for cost breakdown operations."""
    
    @pytest.fixture
    def db_manager_with_data(self, tmp_path):
        """Create a database manager with test data."""
        db_path = tmp_path / "test_costs.db"
        db_manager = CostDBManager(db_path)
        
        execution_id = "exec_breakdown_test"
        
        # Add multiple records with different agents and models
        db_manager.add_cost_record(
            execution_id=execution_id,
            product_name="Test Product",
            model_name="gpt-4",
            model_provider="openai",
            cost_usd=0.10,
            agent_name="Researcher",
        )
        
        db_manager.add_cost_record(
            execution_id=execution_id,
            product_name="Test Product",
            model_name="gpt-4",
            model_provider="openai",
            cost_usd=0.15,
            agent_name="Writer",
        )
        
        db_manager.add_cost_record(
            execution_id=execution_id,
            product_name="Test Product",
            model_name="dall-e-3",
            model_provider="openai",
            cost_usd=0.32,
            agent_name="Designer",
        )
        
        return db_manager, execution_id
    
    def test_get_cost_by_agent(self, db_manager_with_data):
        """Test getting cost breakdown by agent."""
        db_manager, execution_id = db_manager_with_data
        
        breakdown = db_manager.get_cost_by_agent(execution_id)
        
        assert len(breakdown) == 3
        assert abs(breakdown["Researcher"] - 0.10) < 0.0001
        assert abs(breakdown["Writer"] - 0.15) < 0.0001
        assert abs(breakdown["Designer"] - 0.32) < 0.0001
    
    def test_get_cost_by_model(self, db_manager_with_data):
        """Test getting cost breakdown by model."""
        db_manager, execution_id = db_manager_with_data
        
        breakdown = db_manager.get_cost_by_model(execution_id)
        
        assert len(breakdown) == 2
        assert abs(breakdown["gpt-4"] - 0.25) < 0.0001  # 0.10 + 0.15
        assert abs(breakdown["dall-e-3"] - 0.32) < 0.0001
    
    def test_get_cost_by_provider(self, db_manager_with_data):
        """Test getting cost breakdown by provider."""
        db_manager, execution_id = db_manager_with_data
        
        breakdown = db_manager.get_cost_by_provider(execution_id)
        
        assert len(breakdown) == 1
        assert abs(breakdown["openai"] - 0.57) < 0.0001  # 0.10 + 0.15 + 0.32


class TestCostDBManagerTimeBasedQueries:
    """Test suite for time-based cost queries."""
    
    @pytest.fixture
    def db_manager(self, tmp_path):
        """Create a temporary database manager for testing."""
        db_path = tmp_path / "test_costs.db"
        return CostDBManager(db_path)
    
    def test_get_monthly_cost_current(self, db_manager):
        """Test getting cost for current month."""
        now = datetime.now(UTC)
        
        db_manager.add_cost_record(
            execution_id="exec_monthly_test",
            product_name="Test Product",
            model_name="gpt-4",
            model_provider="openai",
            cost_usd=0.50,
        )
        
        monthly_cost = db_manager.get_monthly_cost(now.year, now.month)
        assert abs(monthly_cost - 0.50) < 0.0001
    
    def test_get_monthly_cost_invalid_month(self, db_manager):
        """Test that invalid month raises ValueError."""
        with pytest.raises(ValueError, match="Month must be between 1 and 12"):
            db_manager.get_monthly_cost(2024, 13)
        
        with pytest.raises(ValueError, match="Month must be between 1 and 12"):
            db_manager.get_monthly_cost(2024, -1)
    
    def test_get_daily_cost(self, db_manager):
        """Test getting cost for current day."""
        db_manager.add_cost_record(
            execution_id="exec_daily_test",
            product_name="Test Product",
            model_name="gpt-4",
            model_provider="openai",
            cost_usd=0.75,
        )
        
        daily_cost = db_manager.get_daily_cost()
        assert abs(daily_cost - 0.75) < 0.0001
    
    def test_get_recent_executions(self, db_manager):
        """Test getting recent execution summaries."""
        for i in range(15):
            db_manager.add_cost_record(
                execution_id=f"exec_recent_{i:03d}",
                product_name=f"Product {i}",
                model_name="gpt-4",
                model_provider="openai",
                cost_usd=0.10 * (i + 1),
            )
        
        # Get last 10
        executions = db_manager.get_recent_executions(limit=10)
        assert len(executions) == 10
        
        # Check that they're in reverse chronological order
        for i in range(len(executions) - 1):
            assert executions[i]["start_time"] >= executions[i + 1]["start_time"]
    
    def test_get_total_cost(self, db_manager):
        """Test getting total cost across all executions."""
        db_manager.add_cost_record(
            execution_id="exec_total_1",
            product_name="Product 1",
            model_name="gpt-4",
            model_provider="openai",
            cost_usd=0.10,
        )
        
        db_manager.add_cost_record(
            execution_id="exec_total_2",
            product_name="Product 2",
            model_name="gpt-4",
            model_provider="openai",
            cost_usd=0.20,
        )
        
        total_cost = db_manager.get_total_cost()
        assert abs(total_cost - 0.30) < 0.0001


class TestCostDBManagerBudgetAlerts:
    """Test suite for budget alert functionality."""
    
    @pytest.fixture
    def db_manager(self, tmp_path):
        """Create a temporary database manager for testing."""
        db_path = tmp_path / "test_costs.db"
        return CostDBManager(db_path)
    
    def test_budget_alert_ok(self, db_manager):
        """Test budget alert when under budget."""
        db_manager.add_cost_record(
            execution_id="exec_budget_ok",
            product_name="Test Product",
            model_name="gpt-4",
            model_provider="openai",
            cost_usd=5.00,
        )
        
        alert = db_manager.check_budget_alert(budget_limit=100.0, period="total")
        
        assert alert["alert_level"] == "ok"
        assert alert["percentage"] < 75
        assert alert["current_cost"] == 5.00
        assert alert["budget_limit"] == 100.0
    
    def test_budget_alert_caution(self, db_manager):
        """Test budget alert at caution level (75-90%)."""
        db_manager.add_cost_record(
            execution_id="exec_budget_caution",
            product_name="Test Product",
            model_name="gpt-4",
            model_provider="openai",
            cost_usd=80.00,
        )
        
        alert = db_manager.check_budget_alert(budget_limit=100.0, period="total")
        
        assert alert["alert_level"] == "caution"
        assert 75 <= alert["percentage"] < 90
    
    def test_budget_alert_warning(self, db_manager):
        """Test budget alert at warning level (90-100%)."""
        db_manager.add_cost_record(
            execution_id="exec_budget_warning",
            product_name="Test Product",
            model_name="gpt-4",
            model_provider="openai",
            cost_usd=95.00,
        )
        
        alert = db_manager.check_budget_alert(budget_limit=100.0, period="total")
        
        assert alert["alert_level"] == "warning"
        assert 90 <= alert["percentage"] < 100
    
    def test_budget_alert_critical(self, db_manager):
        """Test budget alert at critical level (>=100%)."""
        db_manager.add_cost_record(
            execution_id="exec_budget_critical",
            product_name="Test Product",
            model_name="gpt-4",
            model_provider="openai",
            cost_usd=150.00,
        )
        
        alert = db_manager.check_budget_alert(budget_limit=100.0, period="total")
        
        assert alert["alert_level"] == "critical"
        assert alert["percentage"] >= 100
    
    def test_budget_alert_invalid_period(self, db_manager):
        """Test that invalid period raises ValueError."""
        with pytest.raises(ValueError, match="Invalid period"):
            db_manager.check_budget_alert(budget_limit=100.0, period="invalid")


class TestCostDBManagerEdgeCases:
    """Test edge cases and error conditions."""
    
    def test_empty_database_queries(self, tmp_path):
        """Test queries on empty database."""
        db_path = tmp_path / "test_empty.db"
        db_manager = CostDBManager(db_path)
        
        assert db_manager.get_execution_cost("nonexistent") == 0.0
        assert db_manager.get_product_cost("nonexistent") == 0.0
        assert db_manager.get_monthly_cost() == 0.0
        assert db_manager.get_daily_cost() == 0.0
        assert db_manager.get_total_cost() == 0.0
        assert db_manager.get_recent_executions() == []
        assert db_manager.get_cost_by_agent("nonexistent") == {}
        assert db_manager.get_cost_by_model("nonexistent") == {}
        assert db_manager.get_cost_by_provider("nonexistent") == {}
    
    def test_large_number_of_records(self, tmp_path):
        """Test performance with large number of records."""
        db_path = tmp_path / "test_large.db"
        db_manager = CostDBManager(db_path)
        
        # Add 1000 records
        for i in range(1000):
            db_manager.add_cost_record(
                execution_id=f"exec_{i:04d}",
                product_name=f"Product {i % 10}",
                model_name="gpt-4",
                model_provider="openai",
                cost_usd=0.01 * (i + 1),
            )
        
        total_cost = db_manager.get_total_cost()
        assert total_cost > 0
        
        recent = db_manager.get_recent_executions(limit=10)
        assert len(recent) == 10

