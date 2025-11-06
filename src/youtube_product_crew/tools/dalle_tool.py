"""
CrewAI tool for DALL-E image generation.
"""
from crewai.tools import BaseTool
from typing import Type, Optional
from pydantic import BaseModel, Field
from .image_generator import generate_images_from_file
from ..utils import get_output_dir
import os


class DalleImageGeneratorInput(BaseModel):
    """Input schema for DALL-E image generator."""
    product_name: str = Field(..., description="Name of the product to generate images for")
    prompts_file: str = Field(
        default=None,
        description="Path to the markdown file containing image prompts (defaults to output/image_prompts.md)"
    )
    output_dir: str = Field(
        default=None,
        description="Directory to save generated images (defaults to output/images)"
    )
    model: str = Field(
        default="dall-e-3",
        description="DALL-E model to use (dall-e-2 or dall-e-3)"
    )
    size: str = Field(
        default="1024x1024",
        description="Image size (1024x1024, 1792x1024, or 1024x1792 for dall-e-3)"
    )
    quality: str = Field(
        default="standard",
        description="Image quality (standard or hd for dall-e-3)"
    )


class DalleImageGeneratorTool(BaseTool):
    name: str = "DALL-E Image Generator"
    description: str = (
        "Generates product images using OpenAI's DALL-E based on prompts from a markdown file. "
        "Reads prompts from the specified file, generates images, and saves them with numbered filenames. "
        "Returns a summary of successful and failed image generations."
    )
    args_schema: Type[BaseModel] = DalleImageGeneratorInput
    
    def _run(
        self,
        product_name: str,
        prompts_file: str = None,
        output_dir: str = None,
        model: str = "dall-e-3",
        size: str = "1024x1024",
        quality: str = "standard"
    ) -> str:
        # Use absolute paths from project root
        if prompts_file is None:
            prompts_file = os.path.join(get_output_dir(), 'image_prompts.md')
        if output_dir is None:
            output_dir = get_output_dir('images')
        """
        Generate images using DALL-E.
        
        Args:
            product_name: Name of the product
            prompts_file: Path to prompts file
            output_dir: Output directory for images
            model: DALL-E model
            size: Image size
            quality: Image quality
            
        Returns:
            Summary of image generation results
        """
        results = generate_images_from_file(
            product_name=product_name,
            prompts_file=prompts_file,
            output_dir=output_dir,
            model=model,
            size=size,
            quality=quality
        )
        
        # Format results as a readable string
        if 'error' in results:
            return f"❌ Error: {results['error']}"
        
        summary = []
        summary.append(f"🎨 DALL-E Image Generation Results for '{product_name}'")
        summary.append(f"=" * 60)
        summary.append(f"Total prompts processed: {results['total_prompts']}")
        summary.append(f"Images successfully generated: {results['images_generated']}")
        summary.append(f"Failed generations: {len(results['failed'])}")
        summary.append("")
        
        if results['success']:
            summary.append("✅ Successfully Generated Images:")
            for item in results['success']:
                summary.append(f"  {item['index']}. {item['filename']}")
                summary.append(f"     Prompt: {item['prompt']}")
            summary.append("")
        
        if results['failed']:
            summary.append("❌ Failed Generations:")
            for item in results['failed']:
                summary.append(f"  {item['index']}. Error: {item['error']}")
                summary.append(f"     Prompt: {item['prompt']}")
            summary.append("")
        
        summary.append(f"Images saved to: {output_dir}")
        
        return "\n".join(summary)

