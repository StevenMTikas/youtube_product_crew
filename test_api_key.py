"""
Test script to verify OpenAI API key is loaded from .env file
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent / "src"))

# Load .env file
env_path = Path(".env")
load_dotenv(dotenv_path=env_path)

from youtube_product_crew.logging_config import get_logger

logger = get_logger(__name__)

# Check if API key is loaded
api_key = os.getenv("OPENAI_API_KEY")

if api_key:
    # Mask the key for security (show first 10 and last 4 characters)
    masked_key = f"{api_key[:10]}...{api_key[-4:]}"
    logger.info("✅ OpenAI API key loaded successfully!")
    logger.info(f"   Key: {masked_key}")
    logger.info(f"   Length: {len(api_key)} characters")

    # Test OpenAI client initialization
    try:
        from openai import OpenAI

        client = OpenAI(api_key=api_key)
        logger.info("✅ OpenAI client initialized successfully!")
        logger.info("🎨 DALL-E is ready to generate images!")

    except Exception as e:
        logger.error(f"Error initializing OpenAI client: {e}")
else:
    logger.error("OpenAI API key NOT found in environment!")
    logger.error(f"   Please check your .env file")
    logger.error(f"   Expected location: {env_path.absolute()}")
