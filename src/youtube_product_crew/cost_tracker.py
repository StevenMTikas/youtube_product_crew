"""
API cost tracking for OpenAI, DeepSeek, and Gemini models.

This module provides cost calculation and tracking functionality for various AI models
used in the YouTube Product Crew application. It tracks API usage, calculates costs,
and maintains historical data for budgeting and reporting.
"""

# Standard library imports
from datetime import UTC, datetime
from typing import Any, Dict, List, Optional

# Third-party imports
from sqlalchemy import Column, DateTime, Float, Integer, String

# Local application imports
from .base_database import Base
from .logging_config import get_logger

logger = get_logger(__name__)

# API Model Pricing Constants (prices per 1M tokens or per image)
# Prices as of November 2024 - should be updated periodically
MODEL_COSTS = {
    # OpenAI Models
    "gpt-4": {"input": 30.0, "output": 60.0},  # per 1M tokens
    "gpt-4-turbo": {"input": 10.0, "output": 30.0},
    "gpt-4-turbo-preview": {"input": 10.0, "output": 30.0},
    "gpt-3.5-turbo": {"input": 0.5, "output": 1.5},
    "gpt-3.5-turbo-16k": {"input": 3.0, "output": 4.0},
    
    # DALL-E Image Generation
    "dall-e-3": {
        "standard_1024x1024": 0.040,  # per image
        "standard_1792x1024": 0.080,
        "standard_1024x1792": 0.080,
        "hd_1024x1024": 0.080,
        "hd_1792x1024": 0.120,
        "hd_1024x1792": 0.120,
    },
    "dall-e-2": {
        "1024x1024": 0.020,  # per image
        "512x512": 0.018,
        "256x256": 0.016,
    },
    
    # DeepSeek Models (estimated pricing)
    "deepseek-chat": {"input": 0.14, "output": 0.28},  # per 1M tokens
    "deepseek-coder": {"input": 0.14, "output": 0.28},
    
    # Google Gemini Models
    "gemini-pro": {"input": 0.5, "output": 1.5},  # per 1M tokens
    "gemini-pro-vision": {"input": 0.5, "output": 1.5},
    "gemini-1.5-pro": {"input": 3.5, "output": 10.5},
    "gemini-1.5-flash": {"input": 0.35, "output": 1.05},
}


class APICostRecord(Base):
    """SQLAlchemy model for API cost tracking."""
    
    __tablename__ = "api_costs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    execution_id = Column(String(100), nullable=False, index=True)
    product_name = Column(String(200), nullable=False, index=True)
    agent_name = Column(String(100), nullable=True)
    model_name = Column(String(100), nullable=False)
    model_provider = Column(String(50), nullable=False)  # openai, deepseek, gemini
    
    # Token usage
    tokens_input = Column(Integer, default=0)
    tokens_output = Column(Integer, default=0)
    
    # Image generation
    images_generated = Column(Integer, default=0)
    image_size = Column(String(50), nullable=True)
    image_quality = Column(String(20), nullable=True)  # standard, hd
    
    # Cost calculation
    cost_usd = Column(Float, nullable=False)
    
    # Timestamps
    created_at = Column(DateTime, default=lambda: datetime.now(UTC), nullable=False)
    
    def __repr__(self) -> str:
        """String representation of the cost record."""
        return (
            f"<APICostRecord(id={self.id}, execution_id='{self.execution_id}', "
            f"product='{self.product_name}', model='{self.model_name}', "
            f"cost=${self.cost_usd:.4f})>"
        )


class CostTracker:
    """
    Track API costs for OpenAI, DeepSeek, and Gemini models.
    
    This class provides methods to calculate and record costs for various AI model
    API calls, including text generation and image generation.
    
    Attributes:
        COSTS: Dictionary mapping model names to their pricing information.
    """
    
    COSTS = MODEL_COSTS
    
    def __init__(self) -> None:
        """Initialize the cost tracker."""
        logger.debug("CostTracker initialized")
    
    def calculate_text_cost(
        self,
        model: str,
        tokens_in: int,
        tokens_out: int
    ) -> float:
        """
        Calculate cost for a text generation API call.
        
        Args:
            model: Model name (e.g., 'gpt-4', 'deepseek-chat', 'gemini-pro')
            tokens_in: Number of input tokens
            tokens_out: Number of output tokens
            
        Returns:
            Cost in USD for this API call.
            
        Raises:
            ValueError: If model is not found in pricing database or tokens are negative.
        """
        if tokens_in < 0 or tokens_out < 0:
            logger.error(f"Invalid token counts: input={tokens_in}, output={tokens_out}")
            raise ValueError("Token counts cannot be negative")
        
        # Normalize model name (handle variations)
        model_normalized = model.lower().strip()
        
        if model_normalized not in self.COSTS:
            logger.warning(f"Model '{model}' not found in pricing database, using fallback")
            # Use gpt-3.5-turbo as fallback
            model_normalized = "gpt-3.5-turbo"
        
        pricing = self.COSTS[model_normalized]
        
        if "input" not in pricing or "output" not in pricing:
            logger.error(f"Invalid pricing structure for model '{model}'")
            raise ValueError(f"Model '{model}' does not have text pricing")
        
        # Calculate cost (prices are per 1M tokens)
        cost_input = (tokens_in / 1_000_000) * pricing["input"]
        cost_output = (tokens_out / 1_000_000) * pricing["output"]
        total_cost = cost_input + cost_output
        
        logger.debug(
            f"Calculated text cost for {model}: "
            f"${cost_input:.6f} (input) + ${cost_output:.6f} (output) = ${total_cost:.6f}"
        )
        
        return total_cost
    
    def calculate_image_cost(
        self,
        model: str,
        count: int = 1,
        size: str = "1024x1024",
        quality: str = "standard"
    ) -> float:
        """
        Calculate cost for image generation API call.
        
        Args:
            model: Model name (e.g., 'dall-e-3', 'dall-e-2')
            count: Number of images generated
            size: Image size (e.g., '1024x1024', '1792x1024')
            quality: Image quality ('standard' or 'hd')
            
        Returns:
            Cost in USD for this API call.
            
        Raises:
            ValueError: If model, size, or quality is invalid, or if count is negative.
        """
        if count < 0:
            logger.error(f"Invalid image count: {count}")
            raise ValueError("Image count cannot be negative")
        
        if count == 0:
            return 0.0
        
        model_normalized = model.lower().strip()
        
        if model_normalized not in self.COSTS:
            logger.error(f"Image model '{model}' not found in pricing database")
            raise ValueError(f"Image model '{model}' not found in pricing database")
        
        pricing = self.COSTS[model_normalized]
        
        # Build pricing key
        if model_normalized == "dall-e-3":
            quality_normalized = quality.lower().strip()
            size_normalized = size.strip()
            pricing_key = f"{quality_normalized}_{size_normalized}"
            
            if pricing_key not in pricing:
                logger.error(f"Invalid DALL-E 3 pricing key: {pricing_key}")
                raise ValueError(
                    f"Invalid size/quality combination: {size}/{quality} for {model}"
                )
        else:  # dall-e-2
            size_normalized = size.strip()
            if size_normalized not in pricing:
                logger.error(f"Invalid DALL-E 2 size: {size_normalized}")
                raise ValueError(f"Invalid size '{size}' for {model}")
            pricing_key = size_normalized
        
        cost_per_image = pricing[pricing_key]
        total_cost = cost_per_image * count
        
        logger.debug(
            f"Calculated image cost for {model} ({size}, {quality}): "
            f"${cost_per_image:.4f} x {count} = ${total_cost:.4f}"
        )
        
        return total_cost
    
    def create_cost_record(
        self,
        execution_id: str,
        product_name: str,
        model_name: str,
        model_provider: str,
        cost_usd: float,
        agent_name: Optional[str] = None,
        tokens_input: int = 0,
        tokens_output: int = 0,
        images_generated: int = 0,
        image_size: Optional[str] = None,
        image_quality: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Create a cost record dictionary for database storage.
        
        Args:
            execution_id: Unique identifier for the crew execution
            product_name: Name of the product being processed
            model_name: Name of the AI model used
            model_provider: Provider of the model (openai, deepseek, gemini)
            cost_usd: Calculated cost in USD
            agent_name: Optional name of the agent making the API call
            tokens_input: Number of input tokens used
            tokens_output: Number of output tokens generated
            images_generated: Number of images generated
            image_size: Size of images generated (if applicable)
            image_quality: Quality of images (if applicable)
            
        Returns:
            Dictionary containing cost record data ready for database insertion.
            
        Raises:
            ValueError: If required fields are missing or invalid.
        """
        if not execution_id or not execution_id.strip():
            raise ValueError("execution_id cannot be empty")
        
        if not product_name or not product_name.strip():
            raise ValueError("product_name cannot be empty")
        
        if not model_name or not model_name.strip():
            raise ValueError("model_name cannot be empty")
        
        if not model_provider or not model_provider.strip():
            raise ValueError("model_provider cannot be empty")
        
        if cost_usd < 0:
            raise ValueError("cost_usd cannot be negative")
        
        record = {
            "execution_id": execution_id.strip(),
            "product_name": product_name.strip(),
            "model_name": model_name.strip(),
            "model_provider": model_provider.strip().lower(),
            "cost_usd": cost_usd,
            "agent_name": agent_name.strip() if agent_name and agent_name.strip() else None,
            "tokens_input": max(0, tokens_input),
            "tokens_output": max(0, tokens_output),
            "images_generated": max(0, images_generated),
            "image_size": image_size.strip() if image_size and image_size.strip() else None,
            "image_quality": image_quality.strip() if image_quality and image_quality.strip() else None,
        }
        
        logger.debug(f"Created cost record for execution {execution_id}: ${cost_usd:.6f}")
        
        return record
    
    @staticmethod
    def get_model_provider(model_name: str) -> str:
        """
        Determine the provider from the model name.
        
        Args:
            model_name: Name of the model
            
        Returns:
            Provider name (openai, deepseek, gemini, or unknown)
        """
        model_lower = model_name.lower()
        
        if "gpt" in model_lower or "dall-e" in model_lower:
            return "openai"
        elif "deepseek" in model_lower:
            return "deepseek"
        elif "gemini" in model_lower:
            return "gemini"
        else:
            logger.warning(f"Unknown provider for model: {model_name}")
            return "unknown"

