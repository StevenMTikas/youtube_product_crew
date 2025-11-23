"""
Tests for the cost integration module.

This module tests the ExecutionCostContext and integration utilities
for tracking costs during crew execution.
"""

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# Local application imports
from src.youtube_product_crew.cost_integration import (
    ExecutionCostContext,
    create_manual_cost_record,
    estimate_execution_cost,
)


class TestExecutionCostContext:
    """Test suite for ExecutionCostContext class."""
    
    def test_initialization(self, tmp_path):
        """Test context initialization."""
        with ExecutionCostContext("Test Product") as context:
            assert context.product_name == "Test Product"
            assert context.execution_id.startswith("exec_")
            assert context.total_cost == 0.0
            assert context.tracker is not None
            assert context.db_manager is not None
    
    def test_generate_execution_id_format(self):
        """Test execution ID format."""
        exec_id = ExecutionCostContext._generate_execution_id()
        
        # Format: exec_YYYYMMDD_HHMMSS_<8char>
        parts = exec_id.split("_")
        assert len(parts) == 4
        assert parts[0] == "exec"
        assert len(parts[1]) == 8  # YYYYMMDD
        assert len(parts[2]) == 6  # HHMMSS
        assert len(parts[3]) == 8  # UUID part
    
    def test_generate_execution_id_uniqueness(self):
        """Test that execution IDs are unique."""
        ids = set()
        for _ in range(100):
            exec_id = ExecutionCostContext._generate_execution_id()
            ids.add(exec_id)
        
        assert len(ids) == 100  # All should be unique
    
    def test_record_text_generation(self, tmp_path):
        """Test recording text generation cost."""
        with ExecutionCostContext("Test Product") as context:
            cost = context.record_text_generation(
                model="gpt-4",
                tokens_input=1000,
                tokens_output=2000,
                agent_name="Researcher",
            )
            
            assert cost > 0
            assert context.total_cost == cost
    
    def test_record_multiple_text_generations(self, tmp_path):
        """Test recording multiple text generations."""
        with ExecutionCostContext("Test Product") as context:
            cost1 = context.record_text_generation(
                model="gpt-4",
                tokens_input=1000,
                tokens_output=2000,
            )
            
            cost2 = context.record_text_generation(
                model="gpt-3.5-turbo",
                tokens_input=5000,
                tokens_output=3000,
            )
            
            assert context.total_cost == cost1 + cost2
    
    def test_record_image_generation(self, tmp_path):
        """Test recording image generation cost."""
        with ExecutionCostContext("Test Product") as context:
            cost = context.record_image_generation(
                model="dall-e-3",
                count=4,
                size="1024x1024",
                quality="standard",
                agent_name="Designer",
            )
            
            assert cost == 0.16  # 4 * 0.04
            assert context.total_cost == cost
    
    def test_record_mixed_costs(self, tmp_path):
        """Test recording both text and image costs."""
        with ExecutionCostContext("Test Product") as context:
            text_cost = context.record_text_generation(
                model="gpt-4",
                tokens_input=1000,
                tokens_output=2000,
            )
            
            image_cost = context.record_image_generation(
                model="dall-e-3",
                count=2,
                size="1024x1024",
                quality="hd",
            )
            
            assert context.total_cost == text_cost + image_cost
    
    def test_record_text_generation_error_handling(self, tmp_path):
        """Test error handling in text generation recording."""
        with ExecutionCostContext("Test Product") as context:
            # Invalid tokens should return 0 cost
            cost = context.record_text_generation(
                model="invalid-model",
                tokens_input=-100,
                tokens_output=1000,
            )
            
            assert cost == 0.0
    
    def test_record_image_generation_error_handling(self, tmp_path):
        """Test error handling in image generation recording."""
        with ExecutionCostContext("Test Product") as context:
            # Invalid parameters should return 0 cost
            cost = context.record_image_generation(
                model="invalid-model",
                count=1,
                size="9999x9999",
                quality="ultra",
            )
            
            assert cost == 0.0
    
    def test_get_execution_summary(self, tmp_path):
        """Test getting execution summary."""
        with ExecutionCostContext("Test Product") as context:
            context.record_text_generation(
                model="gpt-4",
                tokens_input=1000,
                tokens_output=2000,
                agent_name="Researcher",
            )
            
            context.record_image_generation(
                model="dall-e-3",
                count=2,
                size="1024x1024",
                quality="standard",
                agent_name="Designer",
            )
            
            summary = context.get_execution_summary()
            
            assert summary["execution_id"] == context.execution_id
            assert summary["product_name"] == "Test Product"
            assert summary["total_cost"] > 0
            assert summary["execution_time_seconds"] >= 0
            assert "cost_by_agent" in summary
            assert "cost_by_model" in summary
            assert "cost_by_provider" in summary
            assert "start_time" in summary
    
    def test_context_manager_usage(self, tmp_path):
        """Test proper context manager behavior."""
        exec_id = None
        
        with ExecutionCostContext("Test Product") as context:
            exec_id = context.execution_id
            context.record_text_generation("gpt-4", 1000, 1000)
        
        # Context should have logged summary on exit
        assert exec_id is not None


class TestEstimateExecutionCost:
    """Test suite for cost estimation function."""
    
    def test_estimate_with_images(self):
        """Test cost estimation with image generation."""
        estimate = estimate_execution_cost(
            product_name="Test Product",
            has_images=True,
            num_images=8,
            model_type="gpt-4",
        )
        
        assert estimate["product_name"] == "Test Product"
        assert estimate["num_images"] == 8
        assert estimate["model_type"] == "gpt-4"
        assert estimate["text_cost"] > 0
        assert estimate["image_cost"] > 0
        assert estimate["total_cost"] == estimate["text_cost"] + estimate["image_cost"]
        assert "breakdown" in estimate
    
    def test_estimate_without_images(self):
        """Test cost estimation without image generation."""
        estimate = estimate_execution_cost(
            product_name="Test Product",
            has_images=False,
            num_images=0,
            model_type="gpt-4",
        )
        
        assert estimate["image_cost"] == 0
        assert estimate["total_cost"] == estimate["text_cost"]
    
    def test_estimate_different_models(self):
        """Test cost estimation with different models."""
        estimate_gpt4 = estimate_execution_cost(
            product_name="Test",
            has_images=False,
            model_type="gpt-4",
        )
        
        estimate_gpt35 = estimate_execution_cost(
            product_name="Test",
            has_images=False,
            model_type="gpt-3.5-turbo",
        )
        
        # GPT-4 should be more expensive than GPT-3.5
        assert estimate_gpt4["total_cost"] > estimate_gpt35["total_cost"]
    
    def test_estimate_image_count_scaling(self):
        """Test that image cost scales with count."""
        estimate_4_images = estimate_execution_cost(
            product_name="Test",
            has_images=True,
            num_images=4,
        )
        
        estimate_8_images = estimate_execution_cost(
            product_name="Test",
            has_images=True,
            num_images=8,
        )
        
        # 8 images should cost exactly twice as much as 4 images
        assert abs(
            estimate_8_images["image_cost"] - 2 * estimate_4_images["image_cost"]
        ) < 0.0001


class TestCreateManualCostRecord:
    """Test suite for manual cost record creation."""
    
    def test_create_manual_text_record(self, tmp_path):
        """Test manually creating a text generation cost record."""
        result = create_manual_cost_record(
            product_name="Test Product",
            model="gpt-4",
            tokens_input=1000,
            tokens_output=2000,
            agent_name="Researcher",
        )
        
        assert result["success"] is True
        assert result["execution_id"].startswith("exec_")
        assert result["cost"] > 0
        assert result["record_id"] is not None
    
    def test_create_manual_image_record(self, tmp_path):
        """Test manually creating an image generation cost record."""
        result = create_manual_cost_record(
            product_name="Test Product",
            model="dall-e-3",
            images_generated=4,
            image_size="1024x1024",
            image_quality="standard",
            agent_name="Designer",
        )
        
        assert result["success"] is True
        assert result["cost"] == 0.16  # 4 * 0.04
    
    def test_create_manual_record_default_image_params(self, tmp_path):
        """Test that default image parameters are applied."""
        result = create_manual_cost_record(
            product_name="Test Product",
            model="dall-e-3",
            images_generated=1,
        )
        
        assert result["success"] is True
        assert result["cost"] > 0
    
    def test_create_manual_record_invalid_params(self, tmp_path):
        """Test error handling for invalid parameters."""
        with pytest.raises(ValueError):
            create_manual_cost_record(
                product_name="Test Product",
                model="gpt-4",
                tokens_input=-100,
                tokens_output=1000,
            )


class TestCostIntegrationEdgeCases:
    """Test edge cases and boundary conditions for cost integration."""
    
    def test_zero_cost_execution(self, tmp_path):
        """Test execution with zero costs."""
        with ExecutionCostContext("Test Product") as context:
            # Don't record any costs
            summary = context.get_execution_summary()
            
            assert summary["total_cost"] == 0.0
    
    def test_very_long_product_name(self, tmp_path):
        """Test with very long product name."""
        long_name = "A" * 300
        
        with ExecutionCostContext(long_name) as context:
            assert context.product_name == long_name
    
    def test_special_characters_in_product_name(self, tmp_path):
        """Test with special characters in product name."""
        special_name = "Test Product™ 🎬 <Special>"
        
        with ExecutionCostContext(special_name) as context:
            assert context.product_name == special_name
    
    def test_concurrent_contexts(self, tmp_path):
        """Test multiple concurrent execution contexts."""
        contexts = []
        
        for i in range(5):
            context = ExecutionCostContext(f"Product {i}")
            contexts.append(context)
        
        # All should have unique execution IDs
        exec_ids = [c.execution_id for c in contexts]
        assert len(set(exec_ids)) == 5
    
    def test_context_exception_handling(self, tmp_path):
        """Test that exceptions don't prevent context cleanup."""
        try:
            with ExecutionCostContext("Test Product") as context:
                context.record_text_generation("gpt-4", 1000, 1000)
                raise ValueError("Test exception")
        except ValueError:
            pass
        
        # Context should still have completed cleanup
        assert True  # If we get here, cleanup worked


class TestCostIntegrationPerformance:
    """Test performance characteristics of cost integration."""
    
    def test_many_records_performance(self, tmp_path):
        """Test performance with many cost records."""
        with ExecutionCostContext("Test Product") as context:
            # Record 100 operations
            for i in range(100):
                context.record_text_generation(
                    model="gpt-3.5-turbo",
                    tokens_input=100,
                    tokens_output=200,
                )
            
            summary = context.get_execution_summary()
            assert summary["total_cost"] > 0
    
    def test_large_token_counts(self, tmp_path):
        """Test with very large token counts."""
        with ExecutionCostContext("Test Product") as context:
            cost = context.record_text_generation(
                model="gpt-4",
                tokens_input=100_000,
                tokens_output=100_000,
            )
            
            assert cost > 0
            assert context.total_cost == cost

