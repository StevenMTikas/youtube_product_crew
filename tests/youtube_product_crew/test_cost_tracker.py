"""
Tests for the cost tracker module.

This module tests the CostTracker class functionality including cost calculations
for text generation and image generation across different AI models.
"""

# Standard library imports
import pytest

# Local application imports
from src.youtube_product_crew.cost_tracker import (
    APICostRecord,
    CostTracker,
    MODEL_COSTS,
)


class TestCostTracker:
    """Test suite for CostTracker class."""
    
    def test_initialization(self):
        """Test CostTracker initialization."""
        tracker = CostTracker()
        assert tracker.COSTS == MODEL_COSTS
    
    def test_calculate_text_cost_gpt4(self):
        """Test cost calculation for GPT-4."""
        tracker = CostTracker()
        
        # 1000 input tokens, 2000 output tokens
        cost = tracker.calculate_text_cost("gpt-4", 1000, 2000)
        
        # Expected: (1000/1M * 30.0) + (2000/1M * 60.0) = 0.03 + 0.12 = 0.15
        expected = 0.15
        assert abs(cost - expected) < 0.0001
    
    def test_calculate_text_cost_gpt35_turbo(self):
        """Test cost calculation for GPT-3.5 Turbo."""
        tracker = CostTracker()
        
        # 10000 input tokens, 5000 output tokens
        cost = tracker.calculate_text_cost("gpt-3.5-turbo", 10000, 5000)
        
        # Expected: (10000/1M * 0.5) + (5000/1M * 1.5) = 0.005 + 0.0075 = 0.0125
        expected = 0.0125
        assert abs(cost - expected) < 0.0001
    
    def test_calculate_text_cost_deepseek(self):
        """Test cost calculation for DeepSeek."""
        tracker = CostTracker()
        
        # 5000 input tokens, 5000 output tokens
        cost = tracker.calculate_text_cost("deepseek-chat", 5000, 5000)
        
        # Expected: (5000/1M * 0.14) + (5000/1M * 0.28) = 0.0007 + 0.0014 = 0.0021
        expected = 0.0021
        assert abs(cost - expected) < 0.0001
    
    def test_calculate_text_cost_gemini(self):
        """Test cost calculation for Gemini Pro."""
        tracker = CostTracker()
        
        # 8000 input tokens, 3000 output tokens
        cost = tracker.calculate_text_cost("gemini-pro", 8000, 3000)
        
        # Expected: (8000/1M * 0.5) + (3000/1M * 1.5) = 0.004 + 0.0045 = 0.0085
        expected = 0.0085
        assert abs(cost - expected) < 0.0001
    
    def test_calculate_text_cost_zero_tokens(self):
        """Test cost calculation with zero tokens."""
        tracker = CostTracker()
        cost = tracker.calculate_text_cost("gpt-4", 0, 0)
        assert cost == 0.0
    
    def test_calculate_text_cost_negative_tokens(self):
        """Test that negative tokens raise ValueError."""
        tracker = CostTracker()
        
        with pytest.raises(ValueError, match="Token counts cannot be negative"):
            tracker.calculate_text_cost("gpt-4", -100, 1000)
        
        with pytest.raises(ValueError, match="Token counts cannot be negative"):
            tracker.calculate_text_cost("gpt-4", 1000, -100)
    
    def test_calculate_text_cost_unknown_model_fallback(self):
        """Test that unknown models fall back to gpt-3.5-turbo pricing."""
        tracker = CostTracker()
        
        # Should use gpt-3.5-turbo pricing as fallback
        cost = tracker.calculate_text_cost("unknown-model", 10000, 5000)
        expected = 0.0125  # Same as gpt-3.5-turbo
        assert abs(cost - expected) < 0.0001
    
    def test_calculate_image_cost_dalle3_standard(self):
        """Test image cost calculation for DALL-E 3 standard quality."""
        tracker = CostTracker()
        
        # 1 image, 1024x1024, standard
        cost = tracker.calculate_image_cost("dall-e-3", 1, "1024x1024", "standard")
        assert cost == 0.040
        
        # 5 images
        cost = tracker.calculate_image_cost("dall-e-3", 5, "1024x1024", "standard")
        assert cost == 0.200
    
    def test_calculate_image_cost_dalle3_hd(self):
        """Test image cost calculation for DALL-E 3 HD quality."""
        tracker = CostTracker()
        
        # 1 image, 1024x1024, hd
        cost = tracker.calculate_image_cost("dall-e-3", 1, "1024x1024", "hd")
        assert cost == 0.080
        
        # 1 image, 1792x1024, hd
        cost = tracker.calculate_image_cost("dall-e-3", 1, "1792x1024", "hd")
        assert cost == 0.120
    
    def test_calculate_image_cost_dalle2(self):
        """Test image cost calculation for DALL-E 2."""
        tracker = CostTracker()
        
        # 1024x1024
        cost = tracker.calculate_image_cost("dall-e-2", 1, "1024x1024")
        assert cost == 0.020
        
        # 512x512
        cost = tracker.calculate_image_cost("dall-e-2", 1, "512x512")
        assert cost == 0.018
        
        # 256x256
        cost = tracker.calculate_image_cost("dall-e-2", 1, "256x256")
        assert cost == 0.016
    
    def test_calculate_image_cost_zero_images(self):
        """Test image cost with zero images."""
        tracker = CostTracker()
        cost = tracker.calculate_image_cost("dall-e-3", 0, "1024x1024", "standard")
        assert cost == 0.0
    
    def test_calculate_image_cost_negative_count(self):
        """Test that negative image count raises ValueError."""
        tracker = CostTracker()
        
        with pytest.raises(ValueError, match="Image count cannot be negative"):
            tracker.calculate_image_cost("dall-e-3", -1, "1024x1024", "standard")
    
    def test_calculate_image_cost_invalid_model(self):
        """Test that invalid image model raises ValueError."""
        tracker = CostTracker()
        
        with pytest.raises(ValueError, match="not found in pricing database"):
            tracker.calculate_image_cost("invalid-model", 1, "1024x1024", "standard")
    
    def test_calculate_image_cost_invalid_size(self):
        """Test that invalid size raises ValueError."""
        tracker = CostTracker()
        
        with pytest.raises(ValueError, match="Invalid size"):
            tracker.calculate_image_cost("dall-e-3", 1, "9999x9999", "standard")
    
    def test_calculate_image_cost_invalid_quality(self):
        """Test that invalid quality raises ValueError."""
        tracker = CostTracker()
        
        with pytest.raises(ValueError, match="Invalid size/quality combination"):
            tracker.calculate_image_cost("dall-e-3", 1, "1024x1024", "ultra")
    
    def test_create_cost_record_valid(self):
        """Test creating a valid cost record."""
        tracker = CostTracker()
        
        record = tracker.create_cost_record(
            execution_id="exec_123",
            product_name="Test Product",
            model_name="gpt-4",
            model_provider="openai",
            cost_usd=0.15,
            agent_name="Researcher",
            tokens_input=1000,
            tokens_output=2000,
        )
        
        assert record["execution_id"] == "exec_123"
        assert record["product_name"] == "Test Product"
        assert record["model_name"] == "gpt-4"
        assert record["model_provider"] == "openai"
        assert record["cost_usd"] == 0.15
        assert record["agent_name"] == "Researcher"
        assert record["tokens_input"] == 1000
        assert record["tokens_output"] == 2000
        assert record["images_generated"] == 0
        assert record["image_size"] is None
        assert record["image_quality"] is None
    
    def test_create_cost_record_image(self):
        """Test creating a cost record for image generation."""
        tracker = CostTracker()
        
        record = tracker.create_cost_record(
            execution_id="exec_456",
            product_name="Test Product",
            model_name="dall-e-3",
            model_provider="openai",
            cost_usd=0.32,
            images_generated=4,
            image_size="1024x1024",
            image_quality="hd",
        )
        
        assert record["execution_id"] == "exec_456"
        assert record["images_generated"] == 4
        assert record["image_size"] == "1024x1024"
        assert record["image_quality"] == "hd"
        assert record["tokens_input"] == 0
        assert record["tokens_output"] == 0
    
    def test_create_cost_record_empty_fields(self):
        """Test that empty required fields raise ValueError."""
        tracker = CostTracker()
        
        with pytest.raises(ValueError, match="execution_id cannot be empty"):
            tracker.create_cost_record(
                execution_id="",
                product_name="Test",
                model_name="gpt-4",
                model_provider="openai",
                cost_usd=0.1,
            )
        
        with pytest.raises(ValueError, match="product_name cannot be empty"):
            tracker.create_cost_record(
                execution_id="exec_123",
                product_name="",
                model_name="gpt-4",
                model_provider="openai",
                cost_usd=0.1,
            )
        
        with pytest.raises(ValueError, match="model_name cannot be empty"):
            tracker.create_cost_record(
                execution_id="exec_123",
                product_name="Test",
                model_name="",
                model_provider="openai",
                cost_usd=0.1,
            )
    
    def test_create_cost_record_negative_cost(self):
        """Test that negative cost raises ValueError."""
        tracker = CostTracker()
        
        with pytest.raises(ValueError, match="cost_usd cannot be negative"):
            tracker.create_cost_record(
                execution_id="exec_123",
                product_name="Test",
                model_name="gpt-4",
                model_provider="openai",
                cost_usd=-0.1,
            )
    
    def test_get_model_provider_openai(self):
        """Test provider detection for OpenAI models."""
        assert CostTracker.get_model_provider("gpt-4") == "openai"
        assert CostTracker.get_model_provider("gpt-3.5-turbo") == "openai"
        assert CostTracker.get_model_provider("dall-e-3") == "openai"
        assert CostTracker.get_model_provider("GPT-4-TURBO") == "openai"
    
    def test_get_model_provider_deepseek(self):
        """Test provider detection for DeepSeek models."""
        assert CostTracker.get_model_provider("deepseek-chat") == "deepseek"
        assert CostTracker.get_model_provider("deepseek-coder") == "deepseek"
        assert CostTracker.get_model_provider("DeepSeek-Chat") == "deepseek"
    
    def test_get_model_provider_gemini(self):
        """Test provider detection for Gemini models."""
        assert CostTracker.get_model_provider("gemini-pro") == "gemini"
        assert CostTracker.get_model_provider("gemini-1.5-pro") == "gemini"
        assert CostTracker.get_model_provider("Gemini-Pro-Vision") == "gemini"
    
    def test_get_model_provider_unknown(self):
        """Test provider detection for unknown models."""
        assert CostTracker.get_model_provider("unknown-model") == "unknown"
        assert CostTracker.get_model_provider("claude-3") == "unknown"


class TestAPICostRecord:
    """Test suite for APICostRecord SQLAlchemy model."""
    
    def test_repr(self):
        """Test string representation of APICostRecord."""
        record = APICostRecord(
            id=1,
            execution_id="exec_123",
            product_name="Test Product",
            model_name="gpt-4",
            model_provider="openai",
            cost_usd=0.15,
        )
        
        repr_str = repr(record)
        assert "APICostRecord" in repr_str
        assert "exec_123" in repr_str
        assert "Test Product" in repr_str
        assert "gpt-4" in repr_str
        assert "0.15" in repr_str


class TestCostCalculationEdgeCases:
    """Test edge cases and boundary conditions for cost calculations."""
    
    def test_very_large_token_count(self):
        """Test cost calculation with very large token counts."""
        tracker = CostTracker()
        
        # 10 million tokens (extreme case)
        cost = tracker.calculate_text_cost("gpt-4", 10_000_000, 10_000_000)
        expected = (10 * 30.0) + (10 * 60.0)  # 900
        assert abs(cost - expected) < 0.01
    
    def test_very_small_token_count(self):
        """Test cost calculation with very small token counts."""
        tracker = CostTracker()
        
        # 1 token each
        cost = tracker.calculate_text_cost("gpt-4", 1, 1)
        expected = (1 / 1_000_000 * 30.0) + (1 / 1_000_000 * 60.0)
        assert abs(cost - expected) < 0.000001
    
    def test_multiple_images_performance(self):
        """Test performance with large number of images."""
        tracker = CostTracker()
        
        # 100 images
        cost = tracker.calculate_image_cost("dall-e-3", 100, "1024x1024", "standard")
        assert cost == 4.0  # 100 * 0.04
    
    def test_mixed_case_model_names(self):
        """Test that model names are case-insensitive."""
        tracker = CostTracker()
        
        cost1 = tracker.calculate_text_cost("gpt-4", 1000, 1000)
        cost2 = tracker.calculate_text_cost("GPT-4", 1000, 1000)
        cost3 = tracker.calculate_text_cost("Gpt-4", 1000, 1000)
        
        assert cost1 == cost2 == cost3
    
    def test_whitespace_handling(self):
        """Test that whitespace in model names is handled."""
        tracker = CostTracker()
        
        cost1 = tracker.calculate_text_cost("gpt-4", 1000, 1000)
        cost2 = tracker.calculate_text_cost("  gpt-4  ", 1000, 1000)
        
        assert cost1 == cost2

