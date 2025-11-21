"""
CrewAI tool for DALL-E image generation.
"""

# Standard library imports
from pathlib import Path
from typing import Optional, Type

# Third-party imports
from crewai.tools import BaseTool
from pydantic import BaseModel, Field

# Local application imports
from ..constants import (
    DEFAULT_IMAGE_MODEL,
    DEFAULT_IMAGE_QUALITY,
    DEFAULT_IMAGE_SIZE,
    OUTPUT_FILE_IMAGE_PROMPTS,
)
from ..utils import get_output_dir
from .image_generator import generate_images_from_file


class DalleImageGeneratorInput(BaseModel):
    """Input schema for DALL-E image generator."""

    product_name: str = Field(..., description="Name of the product to generate images for")
    prompts_file: Optional[str] = Field(
        default=None,
        description="Path to the markdown file containing image prompts (defaults to output/image_prompts.md)",
    )
    output_dir: Optional[str] = Field(
        default=None, description="Directory to save generated images (defaults to output/images)"
    )
    model: str = Field(
        default=DEFAULT_IMAGE_MODEL, description="DALL-E model to use (dall-e-2 or dall-e-3)"
    )
    size: str = Field(
        default=DEFAULT_IMAGE_SIZE,
        description="Image size (1024x1024, 1792x1024, or 1024x1792 for dall-e-3)",
    )
    quality: str = Field(
        default=DEFAULT_IMAGE_QUALITY, description="Image quality (standard or hd for dall-e-3)"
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
        prompts_file: Optional[str] = None,
        output_dir: Optional[str] = None,
        model: str = DEFAULT_IMAGE_MODEL,
        size: str = DEFAULT_IMAGE_SIZE,
        quality: str = DEFAULT_IMAGE_QUALITY,
    ) -> str:
        """
        Generate images using DALL-E based on prompts from a markdown file.
        
        Reads image prompts from the specified file (or default location),
        generates images using OpenAI's DALL-E API, and saves them to the
        output directory. Returns a formatted summary of the generation results.
        
        Args:
            product_name: Name of the product to generate images for.
                Used for filename generation and result reporting.
            prompts_file: Optional path to the markdown file containing image prompts.
                If None, defaults to output/image_prompts.md.
            output_dir: Optional directory to save generated images.
                If None, defaults to output/images.
            model: DALL-E model to use. Valid values: "dall-e-2" or "dall-e-3".
                Defaults to DEFAULT_IMAGE_MODEL.
            size: Image size in format "WIDTHxHEIGHT". For dall-e-3: "1024x1024",
                "1792x1024", or "1024x1792". Defaults to DEFAULT_IMAGE_SIZE.
            quality: Image quality. For dall-e-3: "standard" or "hd".
                Defaults to DEFAULT_IMAGE_QUALITY.
            
        Returns:
            Formatted string summary containing:
            - Total prompts processed
            - Number of images successfully generated
            - Number of failed generations
            - List of successfully generated images with filenames and prompts
            - List of failed generations with error messages
            - Output directory path
            
        Raises:
            FileNotFoundError: When prompts_file doesn't exist.
            ValueError: When OPENAI_API_KEY is not found in environment.
            Exception: Any error during image generation is caught and included
                in the returned summary.
        """
        # Use absolute paths from project root
        if prompts_file is None:
            prompts_file = str(Path(get_output_dir()) / OUTPUT_FILE_IMAGE_PROMPTS)
        if output_dir is None:
            output_dir = get_output_dir("images")
        results = generate_images_from_file(
            product_name=product_name,
            prompts_file=prompts_file,
            output_dir=output_dir,
            model=model,
            size=size,
            quality=quality,
        )

        # Format results as a readable string
        if "error" in results:
            return f"❌ Error: {results['error']}"

        summary = []
        summary.append(f"🎨 DALL-E Image Generation Results for '{product_name}'")
        summary.append(f"=" * 60)
        summary.append(f"Total prompts processed: {results['total_prompts']}")
        summary.append(f"Images successfully generated: {results['images_generated']}")
        summary.append(f"Failed generations: {len(results['failed'])}")
        summary.append("")

        if results["success"]:
            summary.append("✅ Successfully Generated Images:")
            for item in results["success"]:
                summary.append(f"  {item['index']}. {item['filename']}")
                summary.append(f"     Prompt: {item['prompt']}")
            summary.append("")

        if results["failed"]:
            summary.append("❌ Failed Generations:")
            for item in results["failed"]:
                summary.append(f"  {item['index']}. Error: {item['error']}")
                summary.append(f"     Prompt: {item['prompt']}")
            summary.append("")

        summary.append(f"Images saved to: {output_dir}")

        return "\n".join(summary)
