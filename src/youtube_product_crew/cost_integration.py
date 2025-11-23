"""
Integration module for cost tracking during crew execution.

This module provides utilities to track API costs during crew execution,
including automatic tracking for image generation and manual recording for
other API calls.
"""

# Standard library imports
import uuid
from datetime import UTC, datetime
from typing import Any, Dict, Optional

# Local application imports
from .cost_database import CostDBManager
from .cost_tracker import CostTracker
from .logging_config import get_logger

logger = get_logger(__name__)


class ExecutionCostContext:
    """
    Context manager for tracking costs during a crew execution.
    
    This class manages a single execution session and records all API costs
    associated with that execution.
    """
    
    def __init__(self, product_name: str) -> None:
        """
        Initialize execution cost context.
        
        Args:
            product_name: Name of the product being processed
        """
        self.execution_id = self._generate_execution_id()
        self.product_name = product_name
        self.tracker = CostTracker()
        self.db_manager = CostDBManager()
        self.start_time = datetime.now(UTC)
        self.total_cost = 0.0
        
        logger.info(f"Started cost tracking for execution {self.execution_id}")
    
    @staticmethod
    def _generate_execution_id() -> str:
        """
        Generate a unique execution ID.
        
        Returns:
            Unique execution ID string.
        """
        timestamp = datetime.now(UTC).strftime("%Y%m%d_%H%M%S")
        unique_id = str(uuid.uuid4())[:8]
        return f"exec_{timestamp}_{unique_id}"
    
    def record_text_generation(
        self,
        model: str,
        tokens_input: int,
        tokens_output: int,
        agent_name: Optional[str] = None,
    ) -> float:
        """
        Record cost for a text generation API call.
        
        Args:
            model: Model name (e.g., 'gpt-4', 'deepseek-chat')
            tokens_input: Number of input tokens
            tokens_output: Number of output tokens
            agent_name: Optional name of the agent making the call
            
        Returns:
            Cost in USD for this API call.
        """
        try:
            cost = self.tracker.calculate_text_cost(model, tokens_input, tokens_output)
            provider = self.tracker.get_model_provider(model)
            
            # Create cost record
            record_data = self.tracker.create_cost_record(
                execution_id=self.execution_id,
                product_name=self.product_name,
                model_name=model,
                model_provider=provider,
                cost_usd=cost,
                agent_name=agent_name,
                tokens_input=tokens_input,
                tokens_output=tokens_output,
            )
            
            # Save to database
            self.db_manager.add_cost_record(**record_data)
            
            self.total_cost += cost
            logger.info(
                f"Recorded text generation cost: {model} - "
                f"${cost:.6f} (total: ${self.total_cost:.6f})"
            )
            
            return cost
            
        except Exception as e:
            logger.error(f"Error recording text generation cost: {e}")
            return 0.0
    
    def record_image_generation(
        self,
        model: str,
        count: int = 1,
        size: str = "1024x1024",
        quality: str = "standard",
        agent_name: Optional[str] = None,
    ) -> float:
        """
        Record cost for image generation API call.
        
        Args:
            model: Model name (e.g., 'dall-e-3')
            count: Number of images generated
            size: Image size (e.g., '1024x1024')
            quality: Image quality ('standard' or 'hd')
            agent_name: Optional name of the agent making the call
            
        Returns:
            Cost in USD for this API call.
        """
        try:
            cost = self.tracker.calculate_image_cost(model, count, size, quality)
            provider = self.tracker.get_model_provider(model)
            
            # Create cost record
            record_data = self.tracker.create_cost_record(
                execution_id=self.execution_id,
                product_name=self.product_name,
                model_name=model,
                model_provider=provider,
                cost_usd=cost,
                agent_name=agent_name,
                images_generated=count,
                image_size=size,
                image_quality=quality,
            )
            
            # Save to database
            self.db_manager.add_cost_record(**record_data)
            
            self.total_cost += cost
            logger.info(
                f"Recorded image generation cost: {model} ({size}, {quality}) x {count} - "
                f"${cost:.6f} (total: ${self.total_cost:.6f})"
            )
            
            return cost
            
        except Exception as e:
            logger.error(f"Error recording image generation cost: {e}")
            return 0.0
    
    def get_execution_summary(self) -> Dict[str, Any]:
        """
        Get summary of costs for this execution.
        
        Returns:
            Dictionary with execution cost summary.
        """
        execution_time = (datetime.now(UTC) - self.start_time).total_seconds()
        
        # Get breakdowns from database
        cost_by_agent = self.db_manager.get_cost_by_agent(self.execution_id)
        cost_by_model = self.db_manager.get_cost_by_model(self.execution_id)
        cost_by_provider = self.db_manager.get_cost_by_provider(self.execution_id)
        
        summary = {
            "execution_id": self.execution_id,
            "product_name": self.product_name,
            "total_cost": self.total_cost,
            "execution_time_seconds": execution_time,
            "cost_by_agent": cost_by_agent,
            "cost_by_model": cost_by_model,
            "cost_by_provider": cost_by_provider,
            "start_time": self.start_time.isoformat(),
        }
        
        logger.info(f"Execution summary: {self.execution_id} - ${self.total_cost:.6f}")
        
        return summary
    
    def __enter__(self) -> "ExecutionCostContext":
        """Enter context manager."""
        return self
    
    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        """Exit context manager and log summary."""
        summary = self.get_execution_summary()
        logger.info(
            f"Completed execution {self.execution_id}: "
            f"${summary['total_cost']:.6f} in {summary['execution_time_seconds']:.1f}s"
        )


def estimate_execution_cost(
    product_name: str,
    has_images: bool = True,
    num_images: int = 8,
    model_type: str = "gpt-4"
) -> Dict[str, Any]:
    """
    Estimate cost for a typical crew execution.
    
    This provides a cost estimate based on typical usage patterns.
    Actual costs may vary based on content length and complexity.
    
    Args:
        product_name: Name of the product
        has_images: Whether image generation is included
        num_images: Number of images to generate
        model_type: Primary text model to use
        
    Returns:
        Dictionary with cost estimates.
    """
    tracker = CostTracker()
    
    # Estimate token usage for typical execution
    # These are rough estimates based on typical usage
    estimates = {
        "research_tokens_in": 5000,  # Research prompts
        "research_tokens_out": 15000,  # 3 research reports
        "content_tokens_in": 10000,  # Content generation prompts
        "content_tokens_out": 5000,  # Script, title, description, keywords
    }
    
    # Calculate text generation costs
    text_cost = 0.0
    
    # Research phase (3 agents: OpenAI, DeepSeek, Gemini)
    if "gpt" in model_type.lower():
        research_cost = tracker.calculate_text_cost(
            model_type,
            estimates["research_tokens_in"],
            estimates["research_tokens_out"]
        )
        text_cost += research_cost
    
    # Content generation phase
    content_cost = tracker.calculate_text_cost(
        model_type,
        estimates["content_tokens_in"],
        estimates["content_tokens_out"]
    )
    text_cost += content_cost
    
    # Image generation costs
    image_cost = 0.0
    if has_images and num_images > 0:
        image_cost = tracker.calculate_image_cost(
            "dall-e-3",
            count=num_images,
            size="1024x1024",
            quality="standard"
        )
    
    total_cost = text_cost + image_cost
    
    estimate = {
        "product_name": product_name,
        "text_cost": text_cost,
        "image_cost": image_cost,
        "total_cost": total_cost,
        "breakdown": {
            "research": research_cost if "gpt" in model_type.lower() else 0.0,
            "content": content_cost,
            "images": image_cost,
        },
        "num_images": num_images,
        "model_type": model_type,
    }
    
    logger.info(
        f"Cost estimate for '{product_name}': ${total_cost:.4f} "
        f"(text: ${text_cost:.4f}, images: ${image_cost:.4f})"
    )
    
    return estimate


def create_manual_cost_record(
    product_name: str,
    model: str,
    tokens_input: int = 0,
    tokens_output: int = 0,
    images_generated: int = 0,
    image_size: Optional[str] = None,
    image_quality: Optional[str] = None,
    agent_name: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Manually create and save a cost record.
    
    This function is useful for recording costs when automatic tracking
    is not available or for correcting/adding missing records.
    
    Args:
        product_name: Name of the product
        model: Model name
        tokens_input: Number of input tokens (for text models)
        tokens_output: Number of output tokens (for text models)
        images_generated: Number of images generated
        image_size: Size of images (if applicable)
        image_quality: Quality of images (if applicable)
        agent_name: Optional agent name
        
    Returns:
        Dictionary with the created cost record information.
        
    Raises:
        ValueError: If invalid parameters are provided.
    """
    tracker = CostTracker()
    db_manager = CostDBManager()
    
    # Calculate cost based on what was provided
    if images_generated > 0:
        if not image_size:
            image_size = "1024x1024"
        if not image_quality:
            image_quality = "standard"
        
        cost = tracker.calculate_image_cost(
            model, images_generated, image_size, image_quality
        )
    else:
        cost = tracker.calculate_text_cost(model, tokens_input, tokens_output)
    
    # Generate execution ID
    execution_id = ExecutionCostContext._generate_execution_id()
    provider = tracker.get_model_provider(model)
    
    # Create record
    record_data = tracker.create_cost_record(
        execution_id=execution_id,
        product_name=product_name,
        model_name=model,
        model_provider=provider,
        cost_usd=cost,
        agent_name=agent_name,
        tokens_input=tokens_input,
        tokens_output=tokens_output,
        images_generated=images_generated,
        image_size=image_size,
        image_quality=image_quality,
    )
    
    # Save to database
    saved_record = db_manager.add_cost_record(**record_data)
    
    result = {
        "success": True,
        "execution_id": execution_id,
        "cost": cost,
        "record_id": saved_record.id,
    }
    
    logger.info(
        f"Manually created cost record: {model} for '{product_name}' - ${cost:.6f}"
    )
    
    return result

