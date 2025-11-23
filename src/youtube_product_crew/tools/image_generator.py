"""
DALL-E image generation tool for creating product images.
"""

# Standard library imports
import os
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

# Third-party imports
import aiofiles
import aiohttp
import requests
from dotenv import load_dotenv
from openai import APIError, APITimeoutError, AsyncOpenAI, OpenAI, RateLimitError

# Local application imports
try:
    from ..async_utils import run_concurrent
    from ..config_loader import get_config_value
    from ..constants import (
        DEFAULT_IMAGE_MODEL,
        DEFAULT_IMAGE_QUALITY,
        DEFAULT_IMAGE_SIZE,
        ENV_OPENAI_API_KEY,
        MAX_IMAGE_PROMPTS,
        OUTPUT_FILE_IMAGE_PROMPTS,
    )
    from ..logging_config import get_logger
    from ..utils import get_output_dir
except ImportError:
    # Fallback for direct script execution
    sys.path.insert(0, str(Path(__file__).parent.parent))
    from async_utils import run_concurrent
    from config_loader import get_config_value
    from constants import (
        DEFAULT_IMAGE_MODEL,
        DEFAULT_IMAGE_QUALITY,
        DEFAULT_IMAGE_SIZE,
        ENV_OPENAI_API_KEY,
        MAX_IMAGE_PROMPTS,
        OUTPUT_FILE_IMAGE_PROMPTS,
    )
    from logging_config import get_logger
    from utils import get_output_dir

# Load environment variables from .env file
load_dotenv()

logger = get_logger(__name__)


def sanitize_filename(text: str) -> str:
    """
    Sanitize text to create a valid filename.

    Args:
        text: Text to sanitize

    Returns:
        Sanitized filename-safe string
    """
    # Remove or replace invalid characters
    text = re.sub(r'[<>:"/\\|?*]', "", text)
    # Replace spaces with underscores
    text = text.replace(" ", "_")
    # Remove multiple underscores
    text = re.sub(r"_+", "_", text)
    # Limit length
    return text[:100].strip("_")


def extract_prompts_from_markdown(markdown_content: str) -> List[str]:
    """
    Extract image prompts from the markdown output.

    Args:
        markdown_content: Content of the image_prompts.md file

    Returns:
        List of extracted prompts
        
    Raises:
        ValueError: When markdown content is empty or invalid.
    """
    if not markdown_content or not markdown_content.strip():
        logger.warning("Empty markdown content provided for prompt extraction")
        return []
    
    prompts = []

    # Try to find prompts in various formats
    # Look for numbered prompts or sections
    lines = markdown_content.split("\n")
    current_prompt = []
    in_prompt = False

    for line in lines:
        line_stripped = line.strip()
        
        # Skip empty lines when not in a prompt
        if not line_stripped:
            if in_prompt and current_prompt:
                # Empty line might indicate end of current prompt
                continue
            else:
                continue

        # Check if this is a prompt header (e.g., "1.", "Prompt 1:", "## Prompt 1")
        if re.match(r"^(#{1,3}\s*)?(Prompt\s+)?\d+[.:]?\s*", line_stripped, re.IGNORECASE):
            # Save previous prompt if exists
            if current_prompt:
                prompt_text = " ".join(current_prompt).strip()
                if len(prompt_text) >= 10:  # Only add substantial prompts (minimum 10 chars)
                    prompts.append(prompt_text)
                current_prompt = []

            # Start new prompt, remove the number/header
            cleaned = re.sub(r"^(#{1,3}\s*)?(Prompt\s+)?\d+[.:]?\s*", "", line_stripped, flags=re.IGNORECASE)
            if cleaned:
                current_prompt.append(cleaned)
            in_prompt = True

        elif in_prompt and line_stripped:
            # Continue building current prompt
            # Stop if we hit a new section marker
            if line_stripped.startswith("#") and not re.match(r"^#{1,3}\s*(Prompt\s+)?\d+", line_stripped, re.IGNORECASE):
                # Regular header (not a prompt header) - finish current prompt
                if current_prompt:
                    prompt_text = " ".join(current_prompt).strip()
                    if len(prompt_text) >= 10:
                        prompts.append(prompt_text)
                    current_prompt = []
                in_prompt = False
            elif line_stripped.startswith("**") or line_stripped.startswith("---"):
                # Section marker - finish current prompt
                if current_prompt:
                    prompt_text = " ".join(current_prompt).strip()
                    if len(prompt_text) >= 10:
                        prompts.append(prompt_text)
                    current_prompt = []
                in_prompt = False
            else:
                current_prompt.append(line_stripped)

    # Add last prompt
    if current_prompt:
        prompt_text = " ".join(current_prompt).strip()
        if len(prompt_text) >= 10:
            prompts.append(prompt_text)

    # If we didn't find prompts in structured format, try to split by double newlines
    if len(prompts) < 2:
        # Only use fallback if we truly found no structured prompts
        # (not if we found some but they were filtered out)
        fallback_prompts = []
        sections = markdown_content.split("\n\n")
        for section in sections:
            section = section.strip()
            # Look for substantial text blocks that look like prompts
            # Lower threshold for double newline format (10 chars minimum)
            if len(section) >= 10 and not section.startswith("#") and not section.startswith("**"):
                # Clean up the section (remove any leading numbers)
                section = re.sub(r"^(Prompt\s+)?\d+[.:]?\s*", "", section, flags=re.IGNORECASE)
                if len(section) >= 10:
                    fallback_prompts.append(section)
        # Only use fallback if we found prompts there and didn't find any structured ones
        if fallback_prompts and len(prompts) == 0:
            prompts = fallback_prompts

    return prompts[:MAX_IMAGE_PROMPTS]


def generate_images_from_prompts(
    product_name: str,
    prompts: List[str],
    output_dir: Optional[str] = None,
    model: str = DEFAULT_IMAGE_MODEL,
    size: str = DEFAULT_IMAGE_SIZE,
    quality: str = DEFAULT_IMAGE_QUALITY,
    start_index: int = 1,
) -> Dict[str, Any]:
    # Use absolute path from project root if not specified
    if output_dir is None:
        output_dir = get_output_dir("images")
    """
    Generate images using DALL-E based on prompts.

    Args:
        product_name: Name of the product for filename generation
        prompts: List of image generation prompts
        output_dir: Directory to save images
        model: DALL-E model to use (dall-e-2 or dall-e-3)
        size: Image size (1024x1024, 1792x1024, or 1024x1792 for dall-e-3)
        quality: Image quality (standard or hd for dall-e-3)
        start_index: Starting index for image numbering (default: 1)

    Returns:
        Dictionary with generation results
    """
    # Create output directory
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    # Initialize OpenAI client (automatically uses OPENAI_API_KEY from environment)
    api_key = os.getenv(ENV_OPENAI_API_KEY)
    if not api_key:
        raise ValueError(
            "OPENAI_API_KEY not found in environment variables. "
            "Please set it in your .env file or environment."
        )

    client = OpenAI(api_key=api_key)

    # Sanitize product name for filenames
    safe_product_name = sanitize_filename(product_name)

    results = {"success": [], "failed": [], "total_prompts": len(prompts), "images_generated": 0}

    for idx, prompt in enumerate(prompts, start_index):
        try:
            logger.info(
                f"Generating image {idx}/{start_index + len(prompts) - 1} for {product_name}..."
            )

            # Generate image with DALL-E
            try:
                # Get timeout from config, fallback to default
                openai_timeout = get_config_value("api", "openai_timeout", 60)
                response = client.images.generate(
                    model=model, prompt=prompt, size=size, quality=quality, n=1, timeout=openai_timeout
                )
            except RateLimitError as e:
                error_msg = f"OpenAI API rate limit exceeded: {e}"
                logger.error(f"Rate limit error generating image {idx}: {error_msg}")
                results["failed"].append(
                    {
                        "index": idx,
                        "prompt": prompt[:100] + "..." if len(prompt) > 100 else prompt,
                        "error": error_msg,
                    }
                )
                continue
            except APITimeoutError as e:
                error_msg = f"OpenAI API request timed out: {e}"
                logger.error(f"Timeout error generating image {idx}: {error_msg}")
                results["failed"].append(
                    {
                        "index": idx,
                        "prompt": prompt[:100] + "..." if len(prompt) > 100 else prompt,
                        "error": error_msg,
                    }
                )
                continue
            except APIError as e:
                error_msg = f"OpenAI API error: {e}"
                logger.error(f"API error generating image {idx}: {error_msg}")
                results["failed"].append(
                    {
                        "index": idx,
                        "prompt": prompt[:100] + "..." if len(prompt) > 100 else prompt,
                        "error": error_msg,
                    }
                )
                continue

            # Validate response
            if not response or not response.data or len(response.data) == 0:
                error_msg = "OpenAI API returned empty response"
                logger.error(f"Empty response from OpenAI API for image {idx}")
                results["failed"].append(
                    {
                        "index": idx,
                        "prompt": prompt[:100] + "..." if len(prompt) > 100 else prompt,
                        "error": error_msg,
                    }
                )
                continue

            # Get image URL
            image_url = response.data[0].url
            if not image_url:
                error_msg = "No image URL in OpenAI API response"
                logger.error(f"No image URL in response for image {idx}")
                results["failed"].append(
                    {
                        "index": idx,
                        "prompt": prompt[:100] + "..." if len(prompt) > 100 else prompt,
                        "error": error_msg,
                    }
                )
                continue

            # Download image with error handling
            try:
                # Get timeout from config, fallback to default
                download_timeout = get_config_value("api", "image_download_timeout", 30)
                image_response = requests.get(image_url, timeout=download_timeout)
                image_response.raise_for_status()
            except requests.exceptions.Timeout as e:
                error_msg = f"Timeout downloading image from URL: {e}"
                logger.error(f"Timeout downloading image {idx}: {error_msg}")
                results["failed"].append(
                    {
                        "index": idx,
                        "prompt": prompt[:100] + "..." if len(prompt) > 100 else prompt,
                        "error": error_msg,
                    }
                )
                continue
            except requests.exceptions.ConnectionError as e:
                error_msg = f"Network error downloading image: {e}"
                logger.error(f"Connection error downloading image {idx}: {error_msg}")
                results["failed"].append(
                    {
                        "index": idx,
                        "prompt": prompt[:100] + "..." if len(prompt) > 100 else prompt,
                        "error": error_msg,
                    }
                )
                continue
            except requests.exceptions.HTTPError as e:
                error_msg = f"HTTP error downloading image: {e.response.status_code} - {e}"
                logger.error(f"HTTP error downloading image {idx}: {error_msg}")
                results["failed"].append(
                    {
                        "index": idx,
                        "prompt": prompt[:100] + "..." if len(prompt) > 100 else prompt,
                        "error": error_msg,
                    }
                )
                continue
            except requests.exceptions.RequestException as e:
                error_msg = f"Request error downloading image: {e}"
                logger.error(f"Request error downloading image {idx}: {error_msg}")
                results["failed"].append(
                    {
                        "index": idx,
                        "prompt": prompt[:100] + "..." if len(prompt) > 100 else prompt,
                        "error": error_msg,
                    }
                )
                continue

            # Save image with error handling
            filename = f"{safe_product_name}_{idx}.png"
            filepath = output_path / filename

            try:
                with open(filepath, "wb") as f:
                    f.write(image_response.content)
            except PermissionError as e:
                error_msg = f"Permission denied writing image file '{filepath}': {e}"
                logger.error(f"Permission error saving image {idx}: {error_msg}")
                results["failed"].append(
                    {
                        "index": idx,
                        "prompt": prompt[:100] + "..." if len(prompt) > 100 else prompt,
                        "error": error_msg,
                    }
                )
                continue
            except OSError as e:
                error_msg = f"OS error writing image file '{filepath}': {e}"
                logger.error(f"OS error saving image {idx}: {error_msg}")
                results["failed"].append(
                    {
                        "index": idx,
                        "prompt": prompt[:100] + "..." if len(prompt) > 100 else prompt,
                        "error": error_msg,
                    }
                )
                continue

            results["success"].append(
                {
                    "index": idx,
                    "filename": filename,
                    "filepath": str(filepath),
                    "prompt": prompt[:100] + "..." if len(prompt) > 100 else prompt,
                }
            )
            results["images_generated"] += 1

            logger.info(f"✅ Saved: {filename}")

        except Exception as e:
            error_msg = f"Unexpected error generating image {idx}: {e}"
            logger.error(error_msg)
            results["failed"].append(
                {
                    "index": idx,
                    "prompt": prompt[:100] + "..." if len(prompt) > 100 else prompt,
                    "error": error_msg,
                }
            )

    return results


def generate_images_from_file(
    product_name: str,
    prompts_file: Optional[str] = None,
    output_dir: Optional[str] = None,
    model: str = DEFAULT_IMAGE_MODEL,
    size: str = DEFAULT_IMAGE_SIZE,
    quality: str = DEFAULT_IMAGE_QUALITY,
) -> Dict[str, Any]:
    # Use absolute paths from project root if not specified
    if prompts_file is None:
        prompts_file = str(Path(get_output_dir()) / OUTPUT_FILE_IMAGE_PROMPTS)
    if output_dir is None:
        output_dir = get_output_dir("images")
    """
    Generate images from a prompts markdown file.
    
    Args:
        product_name: Name of the product
        prompts_file: Path to the markdown file containing prompts
        output_dir: Directory to save images
        model: DALL-E model to use
        size: Image size
        quality: Image quality
        
    Returns:
        Dictionary with generation results
    """
    # Read prompts file with comprehensive error handling
    try:
        with open(prompts_file, "r", encoding="utf-8") as f:
            markdown_content = f.read()
    except FileNotFoundError:
        logger.error(f"Prompts file not found: {prompts_file}")
        return {
            "success": [],
            "failed": [],
            "total_prompts": 0,
            "images_generated": 0,
            "error": f"Prompts file not found: {prompts_file}",
        }
    except PermissionError as e:
        error_msg = f"Permission denied reading prompts file '{prompts_file}': {e}"
        logger.error(error_msg)
        return {
            "success": [],
            "failed": [],
            "total_prompts": 0,
            "images_generated": 0,
            "error": error_msg,
        }
    except UnicodeDecodeError as e:
        error_msg = f"Unicode decode error reading prompts file '{prompts_file}': {e}"
        logger.error(error_msg)
        return {
            "success": [],
            "failed": [],
            "total_prompts": 0,
            "images_generated": 0,
            "error": error_msg,
        }
    except OSError as e:
        error_msg = f"OS error reading prompts file '{prompts_file}': {e}"
        logger.error(error_msg)
        return {
            "success": [],
            "failed": [],
            "total_prompts": 0,
            "images_generated": 0,
            "error": error_msg,
        }

    # Extract prompts with error handling for malformed content
    try:
        prompts = extract_prompts_from_markdown(markdown_content)
    except ValueError as e:
        error_msg = f"Error extracting prompts from markdown: {e}"
        logger.error(error_msg)
        return {
            "success": [],
            "failed": [],
            "total_prompts": 0,
            "images_generated": 0,
            "error": error_msg,
        }
    except Exception as e:
        error_msg = f"Unexpected error parsing markdown content: {e}"
        logger.error(error_msg)
        return {
            "success": [],
            "failed": [],
            "total_prompts": 0,
            "images_generated": 0,
            "error": error_msg,
        }

    if not prompts:
        logger.warning("No prompts found in the file")
        return {
            "success": [],
            "failed": [],
            "total_prompts": 0,
            "images_generated": 0,
            "error": "No prompts found in the file",
        }

    logger.info(f"Found {len(prompts)} prompts in {prompts_file}")

    # Generate images
    return generate_images_from_prompts(
        product_name=product_name,
        prompts=prompts,
        output_dir=output_dir,
        model=model,
        size=size,
        quality=quality,
    )


async def generate_single_image_async(
    client: AsyncOpenAI,
    prompt: str,
    filepath: Path,
    model: str,
    size: str,
    quality: str,
) -> Dict[str, Any]:
    """
    Generate a single image asynchronously using the OpenAI Images API.

    Args:
        client: Async OpenAI client instance.
        prompt: Image generation prompt.
        filepath: Target file path for the image.
        model: DALL-E model identifier.
        size: Output image size.
        quality: Output image quality parameter.

    Returns:
        Dictionary indicating success status and file path or error message.
    """
    try:
        response = await client.images.generate(
            model=model,
            prompt=prompt,
            size=size,
            quality=quality,
            n=1,
        )

        if not response or not response.data:
            error_msg = "OpenAI API returned empty response"
            logger.error(error_msg)
            return {"success": False, "error": error_msg}

        image_url = response.data[0].url
        if not image_url:
            error_msg = "No image URL in OpenAI API response"
            logger.error(error_msg)
            return {"success": False, "error": error_msg}

        async with aiohttp.ClientSession() as session:
            async with session.get(image_url) as resp:
                if resp.status != 200:
                    error_msg = f"HTTP error downloading image: {resp.status}"
                    logger.error(error_msg)
                    return {"success": False, "error": error_msg}
                content = await resp.read()

        output_path = filepath.parent
        output_path.mkdir(parents=True, exist_ok=True)

        async with aiofiles.open(filepath, "wb") as file_handle:
            await file_handle.write(content)

        return {"success": True, "filepath": str(filepath), "prompt": prompt}
    except Exception as exc:
        logger.error(f"Async image generation failed for prompt '{prompt[:30]}...': {exc}")
        return {"success": False, "error": str(exc), "prompt": prompt}


async def generate_images_from_prompts_async(
    product_name: str,
    prompts: List[str],
    output_dir: str,
    model: str = DEFAULT_IMAGE_MODEL,
    size: str = DEFAULT_IMAGE_SIZE,
    quality: str = DEFAULT_IMAGE_QUALITY,
    max_concurrent: int = 3,
) -> Dict[str, Any]:
    """
    Generate multiple images concurrently using asynchronous API calls.

    Args:
        product_name: Name of the product used for filenames.
        prompts: Collection of prompts to render.
        output_dir: Directory for saving generated images.
        model: DALL-E model identifier.
        size: Output image size.
        quality: Output image quality parameter.
        max_concurrent: Maximum number of parallel API calls.

    Returns:
        Dictionary summarizing generation success, failures, and counts.
    """
    api_key = os.getenv(ENV_OPENAI_API_KEY)
    if not api_key:
        error_msg = "OPENAI_API_KEY not found in environment variables"
        logger.error(error_msg)
        return {"success": [], "failed": [], "total_prompts": 0, "images_generated": 0, "error": error_msg}

    if not prompts:
        logger.warning("generate_images_from_prompts_async called with no prompts")
        return {"success": [], "failed": [], "total_prompts": 0, "images_generated": 0}

    async_client = AsyncOpenAI(api_key=api_key)
    safe_name = sanitize_filename(product_name)

    tasks = []
    base_path = Path(output_dir)

    for index, prompt in enumerate(prompts, start=1):
        image_path = base_path / f"{safe_name}_{index}.png"
        tasks.append(generate_single_image_async(async_client, prompt, image_path, model, size, quality))

    results = await run_concurrent(tasks, max_concurrent=max_concurrent)

    successes = [result for result in results if result.get("success")]
    failures = [result for result in results if not result.get("success")]

    return {
        "success": successes,
        "failed": failures,
        "total_prompts": len(prompts),
        "images_generated": len(successes),
        "images_output_dir": str(base_path),
    }
