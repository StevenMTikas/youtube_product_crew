"""
Tests for the GUI cost handlers module.

This module tests the Gradio interface handlers for cost tracking
and display functionality.
"""

# Standard library imports
from datetime import UTC, datetime
from pathlib import Path

# Third-party imports
import pytest

# Local application imports
from src.youtube_product_crew.cost_database import CostDBManager
from src.youtube_product_crew.gui_cost_handlers import (
    check_budget_alert_interface,
    export_cost_data_interface,
    get_cost_statistics_interface,
    get_execution_cost_interface,
    get_monthly_costs_interface,
    get_recent_executions_interface,
)


class TestExecutionCostInterface:
    """Test suite for execution cost interface handler."""
    
    @pytest.fixture
    def db_with_data(self, tmp_path):
        """Create a database with test data."""
        db_path = tmp_path / "test_costs.db"
        db_manager = CostDBManager(db_path)
        
        execution_id = "exec_test_123"
        
        db_manager.add_cost_record(
            execution_id=execution_id,
            product_name="Test Product",
            model_name="gpt-4",
            model_provider="openai",
            cost_usd=0.10,
            agent_name="Researcher",
            tokens_input=1000,
            tokens_output=2000,
        )
        
        db_manager.add_cost_record(
            execution_id=execution_id,
            product_name="Test Product",
            model_name="dall-e-3",
            model_provider="openai",
            cost_usd=0.32,
            agent_name="Designer",
            images_generated=8,
        )
        
        return db_manager, execution_id
    
    def test_get_execution_cost_valid(self, db_with_data, monkeypatch):
        """Test getting cost for valid execution."""
        db_manager, execution_id = db_with_data
        
        # Monkeypatch CostDBManager to use our test database
        monkeypatch.setattr(
            "src.youtube_product_crew.gui_cost_handlers.CostDBManager",
            lambda: db_manager
        )
        
        result = get_execution_cost_interface(execution_id)
        
        assert "💰" in result
        assert "Cost Report for Execution" in result
        assert execution_id in result
        assert "$0.10" in result or "$0.1" in result
        assert "$0.32" in result
        assert "Researcher" in result
        assert "Designer" in result
    
    def test_get_execution_cost_empty_id(self):
        """Test with empty execution ID."""
        result = get_execution_cost_interface("")
        assert "❌" in result
        assert "Please enter an execution ID" in result
    
    def test_get_execution_cost_nonexistent(self, tmp_path, monkeypatch):
        """Test with nonexistent execution ID."""
        db_path = tmp_path / "test_empty.db"
        db_manager = CostDBManager(db_path)
        
        monkeypatch.setattr(
            "src.youtube_product_crew.gui_cost_handlers.CostDBManager",
            lambda: db_manager
        )
        
        result = get_execution_cost_interface("nonexistent_id")
        assert "ℹ️" in result
        assert "No cost records found" in result


class TestMonthlyCostsInterface:
    """Test suite for monthly costs interface handler."""
    
    @pytest.fixture
    def db_with_monthly_data(self, tmp_path):
        """Create a database with monthly test data."""
        db_path = tmp_path / "test_monthly.db"
        db_manager = CostDBManager(db_path)
        
        db_manager.add_cost_record(
            execution_id="exec_monthly_1",
            product_name="Product 1",
            model_name="gpt-4",
            model_provider="openai",
            cost_usd=5.00,
        )
        
        db_manager.add_cost_record(
            execution_id="exec_monthly_2",
            product_name="Product 2",
            model_name="gpt-4",
            model_provider="openai",
            cost_usd=3.00,
        )
        
        return db_manager
    
    def test_get_monthly_costs_current(self, db_with_monthly_data, monkeypatch):
        """Test getting costs for current month."""
        monkeypatch.setattr(
            "src.youtube_product_crew.gui_cost_handlers.CostDBManager",
            lambda: db_with_monthly_data
        )
        
        result = get_monthly_costs_interface()
        
        assert "📊" in result
        assert "Monthly Cost Summary" in result
        assert "Monthly Total:" in result
        assert "Today's Cost:" in result
        assert "All-Time Total:" in result
    
    def test_get_monthly_costs_specific_month(self, db_with_monthly_data, monkeypatch):
        """Test getting costs for specific month."""
        now = datetime.now(UTC)
        
        monkeypatch.setattr(
            "src.youtube_product_crew.gui_cost_handlers.CostDBManager",
            lambda: db_with_monthly_data
        )
        
        result = get_monthly_costs_interface(year=now.year, month=now.month)
        
        assert "Monthly Cost Summary" in result
        assert f"{now.year}-{now.month:02d}" in result
    
    def test_get_monthly_costs_invalid_month(self, tmp_path, monkeypatch):
        """Test with invalid month."""
        db_path = tmp_path / "test.db"
        db_manager = CostDBManager(db_path)
        
        monkeypatch.setattr(
            "src.youtube_product_crew.gui_cost_handlers.CostDBManager",
            lambda: db_manager
        )
        
        result = get_monthly_costs_interface(year=2024, month=13)
        assert "❌" in result
        assert "Invalid month" in result


class TestRecentExecutionsInterface:
    """Test suite for recent executions interface handler."""
    
    @pytest.fixture
    def db_with_executions(self, tmp_path):
        """Create a database with multiple executions."""
        db_path = tmp_path / "test_executions.db"
        db_manager = CostDBManager(db_path)
        
        for i in range(15):
            db_manager.add_cost_record(
                execution_id=f"exec_{i:03d}",
                product_name=f"Product {i}",
                model_name="gpt-4",
                model_provider="openai",
                cost_usd=0.10 * (i + 1),
            )
        
        return db_manager
    
    def test_get_recent_executions_default_limit(self, db_with_executions, monkeypatch):
        """Test getting recent executions with default limit."""
        monkeypatch.setattr(
            "src.youtube_product_crew.gui_cost_handlers.CostDBManager",
            lambda: db_with_executions
        )
        
        result = get_recent_executions_interface()
        
        assert "📋" in result
        assert "Recent Executions" in result
        assert "Product" in result
        assert "Cost:" in result
    
    def test_get_recent_executions_custom_limit(self, db_with_executions, monkeypatch):
        """Test with custom limit."""
        monkeypatch.setattr(
            "src.youtube_product_crew.gui_cost_handlers.CostDBManager",
            lambda: db_with_executions
        )
        
        result = get_recent_executions_interface(limit=5)
        assert "Recent Executions" in result
    
    def test_get_recent_executions_empty_db(self, tmp_path, monkeypatch):
        """Test with empty database."""
        db_path = tmp_path / "test_empty.db"
        db_manager = CostDBManager(db_path)
        
        monkeypatch.setattr(
            "src.youtube_product_crew.gui_cost_handlers.CostDBManager",
            lambda: db_manager
        )
        
        result = get_recent_executions_interface()
        assert "ℹ️" in result
        assert "No executions found" in result
    
    def test_get_recent_executions_limit_validation(self, db_with_executions, monkeypatch):
        """Test limit validation."""
        monkeypatch.setattr(
            "src.youtube_product_crew.gui_cost_handlers.CostDBManager",
            lambda: db_with_executions
        )
        
        # Limit too small should use default
        result = get_recent_executions_interface(limit=0)
        assert "Recent Executions" in result
        
        # Limit too large should be capped
        result = get_recent_executions_interface(limit=200)
        assert "Recent Executions" in result


class TestBudgetAlertInterface:
    """Test suite for budget alert interface handler."""
    
    @pytest.fixture
    def db_with_costs(self, tmp_path):
        """Create a database with cost data."""
        db_path = tmp_path / "test_budget.db"
        db_manager = CostDBManager(db_path)
        
        db_manager.add_cost_record(
            execution_id="exec_budget_1",
            product_name="Product 1",
            model_name="gpt-4",
            model_provider="openai",
            cost_usd=75.00,
        )
        
        return db_manager
    
    def test_budget_alert_ok(self, db_with_costs, monkeypatch):
        """Test budget alert in OK state."""
        monkeypatch.setattr(
            "src.youtube_product_crew.gui_cost_handlers.CostDBManager",
            lambda: db_with_costs
        )
        
        result, color = check_budget_alert_interface(budget_limit=1000.0, period="total")
        
        assert "✅" in result
        assert "Budget Alert" in result
        assert color == "green"
    
    def test_budget_alert_caution(self, db_with_costs, monkeypatch):
        """Test budget alert in caution state."""
        monkeypatch.setattr(
            "src.youtube_product_crew.gui_cost_handlers.CostDBManager",
            lambda: db_with_costs
        )
        
        result, color = check_budget_alert_interface(budget_limit=100.0, period="total")
        
        assert "⚡" in result
        assert color == "yellow"
    
    def test_budget_alert_warning(self, db_with_costs, monkeypatch):
        """Test budget alert in warning state."""
        monkeypatch.setattr(
            "src.youtube_product_crew.gui_cost_handlers.CostDBManager",
            lambda: db_with_costs
        )
        
        result, color = check_budget_alert_interface(budget_limit=80.0, period="total")
        
        assert "⚠️" in result
        assert color == "orange"
    
    def test_budget_alert_critical(self, db_with_costs, monkeypatch):
        """Test budget alert in critical state."""
        monkeypatch.setattr(
            "src.youtube_product_crew.gui_cost_handlers.CostDBManager",
            lambda: db_with_costs
        )
        
        result, color = check_budget_alert_interface(budget_limit=50.0, period="total")
        
        assert "🚨" in result
        assert color == "red"
    
    def test_budget_alert_invalid_limit(self, tmp_path, monkeypatch):
        """Test with invalid budget limit."""
        db_path = tmp_path / "test.db"
        db_manager = CostDBManager(db_path)
        
        monkeypatch.setattr(
            "src.youtube_product_crew.gui_cost_handlers.CostDBManager",
            lambda: db_manager
        )
        
        result, color = check_budget_alert_interface(budget_limit=0.0, period="total")
        
        assert "❌" in result
        assert color == "red"
    
    def test_budget_alert_invalid_period(self, tmp_path, monkeypatch):
        """Test with invalid period."""
        db_path = tmp_path / "test.db"
        db_manager = CostDBManager(db_path)
        
        monkeypatch.setattr(
            "src.youtube_product_crew.gui_cost_handlers.CostDBManager",
            lambda: db_manager
        )
        
        result, color = check_budget_alert_interface(budget_limit=100.0, period="invalid")
        
        assert "❌" in result
        assert color == "red"


class TestCostStatisticsInterface:
    """Test suite for cost statistics interface handler."""
    
    @pytest.fixture
    def db_with_stats_data(self, tmp_path):
        """Create a database with statistics data."""
        db_path = tmp_path / "test_stats.db"
        db_manager = CostDBManager(db_path)
        
        for i in range(10):
            db_manager.add_cost_record(
                execution_id=f"exec_stats_{i:03d}",
                product_name=f"Product {i}",
                model_name="gpt-4",
                model_provider="openai",
                cost_usd=1.00 + (i * 0.10),
            )
        
        return db_manager
    
    def test_get_cost_statistics(self, db_with_stats_data, monkeypatch):
        """Test getting cost statistics."""
        monkeypatch.setattr(
            "src.youtube_product_crew.gui_cost_handlers.CostDBManager",
            lambda: db_with_stats_data
        )
        
        result = get_cost_statistics_interface()
        
        assert "📈" in result
        assert "Cost Statistics" in result
        assert "Overview:" in result
        assert "All-Time Total:" in result
        assert "This Month:" in result
        assert "Today:" in result
    
    def test_get_cost_statistics_empty_db(self, tmp_path, monkeypatch):
        """Test statistics with empty database."""
        db_path = tmp_path / "test_empty.db"
        db_manager = CostDBManager(db_path)
        
        monkeypatch.setattr(
            "src.youtube_product_crew.gui_cost_handlers.CostDBManager",
            lambda: db_manager
        )
        
        result = get_cost_statistics_interface()
        assert "Cost Statistics" in result
        assert "$0.0" in result


class TestExportCostDataInterface:
    """Test suite for cost data export interface handler."""
    
    @pytest.fixture
    def db_with_export_data(self, tmp_path):
        """Create a database with export data."""
        db_path = tmp_path / "test_export.db"
        db_manager = CostDBManager(db_path)
        
        db_manager.add_cost_record(
            execution_id="exec_export_1",
            product_name="Product 1",
            model_name="gpt-4",
            model_provider="openai",
            cost_usd=1.00,
        )
        
        db_manager.add_cost_record(
            execution_id="exec_export_2",
            product_name="Product 2",
            model_name="dall-e-3",
            model_provider="openai",
            cost_usd=0.32,
        )
        
        return db_manager
    
    def test_export_cost_data_csv(self, db_with_export_data, monkeypatch):
        """Test exporting cost data to CSV."""
        monkeypatch.setattr(
            "src.youtube_product_crew.gui_cost_handlers.CostDBManager",
            lambda: db_with_export_data
        )
        
        result = export_cost_data_interface(output_format="csv")
        
        assert "✅" in result
        assert "Exported" in result
        assert "CSV" in result or ".csv" in result
    
    def test_export_cost_data_json(self, db_with_export_data, monkeypatch):
        """Test exporting cost data to JSON."""
        monkeypatch.setattr(
            "src.youtube_product_crew.gui_cost_handlers.CostDBManager",
            lambda: db_with_export_data
        )
        
        result = export_cost_data_interface(output_format="json")
        
        assert "✅" in result
        assert "Exported" in result
        assert "JSON" in result or ".json" in result
    
    def test_export_cost_data_filtered(self, db_with_export_data, monkeypatch):
        """Test exporting filtered cost data."""
        monkeypatch.setattr(
            "src.youtube_product_crew.gui_cost_handlers.CostDBManager",
            lambda: db_with_export_data
        )
        
        result = export_cost_data_interface(
            output_format="csv",
            execution_id="exec_export_1"
        )
        
        assert "✅" in result or "ℹ️" in result
    
    def test_export_cost_data_invalid_format(self, tmp_path, monkeypatch):
        """Test with invalid export format."""
        db_path = tmp_path / "test.db"
        db_manager = CostDBManager(db_path)
        
        # Add a record first so we're testing format validation, not empty database
        db_manager.add_cost_record(
            execution_id="exec_test",
            product_name="Test",
            model_name="gpt-4",
            model_provider="openai",
            cost_usd=1.0,
        )
        
        monkeypatch.setattr(
            "src.youtube_product_crew.gui_cost_handlers.CostDBManager",
            lambda: db_manager
        )
        
        result = export_cost_data_interface(output_format="invalid")
        
        assert "❌" in result
        assert "Invalid format" in result
    
    def test_export_cost_data_empty_db(self, tmp_path, monkeypatch):
        """Test exporting from empty database."""
        db_path = tmp_path / "test_empty.db"
        db_manager = CostDBManager(db_path)
        
        monkeypatch.setattr(
            "src.youtube_product_crew.gui_cost_handlers.CostDBManager",
            lambda: db_manager
        )
        
        result = export_cost_data_interface(output_format="csv")
        
        assert "ℹ️" in result
        assert "No cost records found" in result


class TestGUICostHandlersEdgeCases:
    """Test edge cases and error handling for GUI handlers."""
    
    def test_handlers_with_none_inputs(self):
        """Test handlers with None inputs."""
        # These should handle None gracefully
        result = get_monthly_costs_interface(None, None)
        assert "Monthly Cost Summary" in result
    
    def test_handlers_with_special_characters(self, tmp_path, monkeypatch):
        """Test handlers with special characters in inputs."""
        db_path = tmp_path / "test.db"
        db_manager = CostDBManager(db_path)
        
        monkeypatch.setattr(
            "src.youtube_product_crew.gui_cost_handlers.CostDBManager",
            lambda: db_manager
        )
        
        # Special characters in execution ID
        result = get_execution_cost_interface("exec_<script>alert('xss')</script>")
        assert "❌" in result or "ℹ️" in result
    
    def test_handlers_performance_with_large_data(self, tmp_path, monkeypatch):
        """Test handler performance with large datasets."""
        db_path = tmp_path / "test_large.db"
        db_manager = CostDBManager(db_path)
        
        # Add many records
        for i in range(100):
            db_manager.add_cost_record(
                execution_id=f"exec_{i:04d}",
                product_name=f"Product {i}",
                model_name="gpt-4",
                model_provider="openai",
                cost_usd=0.01 * (i + 1),
            )
        
        monkeypatch.setattr(
            "src.youtube_product_crew.gui_cost_handlers.CostDBManager",
            lambda: db_manager
        )
        
        # Should handle large datasets without errors
        result = get_recent_executions_interface(limit=50)
        assert "Recent Executions" in result
        
        result = get_cost_statistics_interface()
        assert "Cost Statistics" in result

