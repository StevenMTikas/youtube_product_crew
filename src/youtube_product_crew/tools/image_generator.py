"""
DALL-E image generation tool for creating product images.
"""
import os
import re
from pathlib import Path
from typing import List, Dict
import requests
from openai import OpenAI
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Import utility function - will be imported when needed
try:
    from ..utils import get_output_dir
except ImportError:
    # Fallback for direct script execution
    import sys
    sys.path.insert(0, str(Path(__file__).parent.parent))
    from utils import get_output_dir


def sanitize_filename(text: str) -> str:
    """
    Sanitize text to create a valid filename.
    
    Args:
        text: Text to sanitize
        
    Returns:
        Sanitized filename-safe string
    """
    # Remove or replace invalid characters
    text = re.sub(r'[<>:"/\\|?*]', '', text)
    # Replace spaces with underscores
    text = text.replace(' ', '_')
    # Remove multiple underscores
    text = re.sub(r'_+', '_', text)
    # Limit length
    return text[:100].strip('_')


def extract_prompts_from_markdown(markdown_content: str) -> List[str]:
    """
    Extract image prompts from the markdown output.
    
    Args:
        markdown_content: Content of the image_prompts.md file
        
    Returns:
        List of extracted prompts
    """
    prompts = []
    
    # Try to find prompts in various formats
    # Look for numbered prompts or sections
    lines = markdown_content.split('\n')
    current_prompt = []
    in_prompt = False
    
    for line in lines:
        line = line.strip()
        
        # Check if this is a prompt header (e.g., "1.", "Prompt 1:", "## Prompt 1")
        if re.match(r'^(#{1,3}\s*)?(Prompt\s+)?\d+[.:]?\s*', line, re.IGNORECASE):
            # Save previous prompt if exists
            if current_prompt:
                prompt_text = ' '.join(current_prompt).strip()
                if len(prompt_text) > 20:  # Only add substantial prompts
                    prompts.append(prompt_text)
                current_prompt = []
            
            # Start new prompt, remove the number/header
            cleaned = re.sub(r'^(#{1,3}\s*)?(Prompt\s+)?\d+[.:]?\s*', '', line, flags=re.IGNORECASE)
            if cleaned:
                current_prompt.append(cleaned)
            in_prompt = True
            
        elif in_prompt and line:
            # Continue building current prompt
            # Stop if we hit a new section or empty line followed by header
            if line.startswith('#') or line.startswith('**') or line.startswith('---'):
                if current_prompt:
                    prompt_text = ' '.join(current_prompt).strip()
                    if len(prompt_text) > 20:
                        prompts.append(prompt_text)
                    current_prompt = []
                in_prompt = False
            else:
                current_prompt.append(line)
    
    # Add last prompt
    if current_prompt:
        prompt_text = ' '.join(current_prompt).strip()
        if len(prompt_text) > 20:
            prompts.append(prompt_text)
    
    # If we didn't find prompts in structured format, try to split by double newlines
    if len(prompts) < 3:
        prompts = []
        sections = markdown_content.split('\n\n')
        for section in sections:
            section = section.strip()
            # Look for substantial text blocks that look like prompts
            if len(section) > 50 and not section.startswith('#') and not section.startswith('**'):
                # Clean up the section
                section = re.sub(r'^(Prompt\s+)?\d+[.:]?\s*', '', section, flags=re.IGNORECASE)
                if len(section) > 20:
                    prompts.append(section)
    
    return prompts[:8]  # Return max 8 prompts


def generate_images_from_prompts(
    product_name: str,
    prompts: List[str],
    output_dir: str = None,
    model: str = "dall-e-3",
    size: str = "1024x1024",
    quality: str = "standard",
    start_index: int = 1
) -> Dict[str, any]:
    # Use absolute path from project root if not specified
    if output_dir is None:
        output_dir = get_output_dir('images')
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
    api_key = os.getenv('OPENAI_API_KEY')
    if not api_key:
        raise ValueError(
            "OPENAI_API_KEY not found in environment variables. "
            "Please set it in your .env file or environment."
        )

    client = OpenAI(api_key=api_key)
    
    # Sanitize product name for filenames
    safe_product_name = sanitize_filename(product_name)
    
    results = {
        'success': [],
        'failed': [],
        'total_prompts': len(prompts),
        'images_generated': 0
    }
    
    for idx, prompt in enumerate(prompts, start_index):
        try:
            print(f"Generating image {idx}/{start_index + len(prompts) - 1} for {product_name}...")

            # Generate image with DALL-E
            response = client.images.generate(
                model=model,
                prompt=prompt,
                size=size,
                quality=quality,
                n=1
            )

            # Get image URL
            image_url = response.data[0].url

            # Download image
            image_response = requests.get(image_url)
            image_response.raise_for_status()

            # Save image
            filename = f"{safe_product_name}_{idx}.png"
            filepath = output_path / filename
            
            with open(filepath, 'wb') as f:
                f.write(image_response.content)
            
            results['success'].append({
                'index': idx,
                'filename': filename,
                'filepath': str(filepath),
                'prompt': prompt[:100] + '...' if len(prompt) > 100 else prompt
            })
            results['images_generated'] += 1
            
            print(f"✅ Saved: {filename}")
            
        except Exception as e:
            error_msg = str(e)
            results['failed'].append({
                'index': idx,
                'prompt': prompt[:100] + '...' if len(prompt) > 100 else prompt,
                'error': error_msg
            })
            print(f"❌ Failed to generate image {idx}: {error_msg}")
    
    return results


def generate_images_from_file(
    product_name: str,
    prompts_file: str = None,
    output_dir: str = None,
    model: str = "dall-e-3",
    size: str = "1024x1024",
    quality: str = "standard"
) -> Dict[str, any]:
    # Use absolute paths from project root if not specified
    if prompts_file is None:
        prompts_file = os.path.join(get_output_dir(), 'image_prompts.md')
    if output_dir is None:
        output_dir = get_output_dir('images')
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
    # Read prompts file
    try:
        with open(prompts_file, 'r', encoding='utf-8') as f:
            markdown_content = f.read()
    except FileNotFoundError:
        return {
            'success': [],
            'failed': [],
            'total_prompts': 0,
            'images_generated': 0,
            'error': f"Prompts file not found: {prompts_file}"
        }
    
    # Extract prompts
    prompts = extract_prompts_from_markdown(markdown_content)
    
    if not prompts:
        return {
            'success': [],
            'failed': [],
            'total_prompts': 0,
            'images_generated': 0,
            'error': "No prompts found in the file"
        }
    
    print(f"Found {len(prompts)} prompts in {prompts_file}")
    
    # Generate images
    return generate_images_from_prompts(
        product_name=product_name,
        prompts=prompts,
        output_dir=output_dir,
        model=model,
        size=size,
        quality=quality
    )

