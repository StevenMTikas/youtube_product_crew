#!/usr/bin/env python3
"""
Setup script for YouTube Product Crew
This script helps you set up the required API keys for the crew to work properly.
"""

import os
import sys

def setup_environment():
    """Setup environment variables for API keys"""
    
    print("YouTube Product Crew Setup")
    print("=" * 50)
    print()
    print("This crew uses multiple AI models and requires API keys:")
    print("1. OpenAI (for GPT models)")
    print("2. DeepSeek (for DeepSeek models)")  
    print("3. Google (for Gemini models)")
    print()
    
    # Check current environment
    openai_key = os.environ.get('OPENAI_API_KEY')
    deepseek_key = os.environ.get('DEEPSEEK_API_KEY')
    google_key = os.environ.get('GOOGLE_API_KEY')
    
    print("Current API Key Status:")
    print(f"  OpenAI API Key: {'Set' if openai_key else 'Not Set'}")
    print(f"  DeepSeek API Key: {'Set' if deepseek_key else 'Not Set'}")
    print(f"  Google API Key: {'Set' if google_key else 'Not Set'}")
    print()
    
    if not any([openai_key, deepseek_key, google_key]):
        print("WARNING: No API keys found!")
        print()
        print("To get API keys:")
        print("1. OpenAI: https://platform.openai.com/api-keys")
        print("2. DeepSeek: https://platform.deepseek.com/api_keys")
        print("3. Google: https://aistudio.google.com/app/apikey")
        print()
        print("Set them as environment variables:")
        print("  Windows (PowerShell):")
        print("    $env:OPENAI_API_KEY='your-key-here'")
        print("    $env:DEEPSEEK_API_KEY='your-key-here'")
        print("    $env:GOOGLE_API_KEY='your-key-here'")
        print()
        print("  Windows (Command Prompt):")
        print("    set OPENAI_API_KEY=your-key-here")
        print("    set DEEPSEEK_API_KEY=your-key-here")
        print("    set GOOGLE_API_KEY=your-key-here")
        print()
        print("  Linux/Mac:")
        print("    export OPENAI_API_KEY='your-key-here'")
        print("    export DEEPSEEK_API_KEY='your-key-here'")
        print("    export GOOGLE_API_KEY='your-key-here'")
    else:
        print("Some API keys are set. The crew should work with available models.")
    
    print()
    print("After setting API keys, run:")
    print("  python -m src.youtube_product_crew.main")
    print()
    print("Or use the run_crew command:")
    print("  run_crew")

if __name__ == "__main__":
    setup_environment()
