#!/usr/bin/env python3
"""
Setup script for YouTube Product Crew
This script helps you set up the required API keys for the crew to work properly.
"""

import os
import sys
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent / "src"))

from youtube_product_crew.logging_config import get_logger

logger = get_logger(__name__)


def setup_environment():
    """Setup environment variables for API keys"""

    logger.info("YouTube Product Crew Setup")
    logger.info("=" * 50)
    logger.info("")
    logger.info("This crew uses multiple AI models and requires API keys:")
    logger.info("1. OpenAI (for GPT models)")
    logger.info("2. DeepSeek (for DeepSeek models)")
    logger.info("3. Google (for Gemini models)")
    logger.info("")

    # Check current environment
    openai_key = os.environ.get("OPENAI_API_KEY")
    deepseek_key = os.environ.get("DEEPSEEK_API_KEY")
    google_key = os.environ.get("GOOGLE_API_KEY")

    logger.info("Current API Key Status:")
    logger.info(f"  OpenAI API Key: {'Set' if openai_key else 'Not Set'}")
    logger.info(f"  DeepSeek API Key: {'Set' if deepseek_key else 'Not Set'}")
    logger.info(f"  Google API Key: {'Set' if google_key else 'Not Set'}")
    logger.info("")

    if not any([openai_key, deepseek_key, google_key]):
        logger.warning("WARNING: No API keys found!")
        logger.info("")
        logger.info("To get API keys:")
        logger.info("1. OpenAI: https://platform.openai.com/api-keys")
        logger.info("2. DeepSeek: https://platform.deepseek.com/api_keys")
        logger.info("3. Google: https://aistudio.google.com/app/apikey")
        logger.info("")
        logger.info("Set them as environment variables:")
        logger.info("  Windows (PowerShell):")
        logger.info("    $env:OPENAI_API_KEY='your-key-here'")
        logger.info("    $env:DEEPSEEK_API_KEY='your-key-here'")
        logger.info("    $env:GOOGLE_API_KEY='your-key-here'")
        logger.info("")
        logger.info("  Windows (Command Prompt):")
        logger.info("    set OPENAI_API_KEY=your-key-here")
        logger.info("    set DEEPSEEK_API_KEY=your-key-here")
        logger.info("    set GOOGLE_API_KEY=your-key-here")
        logger.info("")
        logger.info("  Linux/Mac:")
        logger.info("    export OPENAI_API_KEY='your-key-here'")
        logger.info("    export DEEPSEEK_API_KEY='your-key-here'")
        logger.info("    export GOOGLE_API_KEY='your-key-here'")
    else:
        logger.info("Some API keys are set. The crew should work with available models.")

    logger.info("")
    logger.info("After setting API keys, run:")
    logger.info("  python -m src.youtube_product_crew.main")
    logger.info("")
    logger.info("Or use the run_crew command:")
    logger.info("  run_crew")


if __name__ == "__main__":
    setup_environment()
