"""
Test script to verify OpenAI API key is loaded from .env file
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env file
env_path = Path('.env')
load_dotenv(dotenv_path=env_path)

# Check if API key is loaded
api_key = os.getenv('OPENAI_API_KEY')

if api_key:
    # Mask the key for security (show first 10 and last 4 characters)
    masked_key = f"{api_key[:10]}...{api_key[-4:]}"
    print(f"✅ OpenAI API key loaded successfully!")
    print(f"   Key: {masked_key}")
    print(f"   Length: {len(api_key)} characters")
    
    # Test OpenAI client initialization
    try:
        from openai import OpenAI
        client = OpenAI(api_key=api_key)
        print(f"✅ OpenAI client initialized successfully!")
        print(f"\n🎨 DALL-E is ready to generate images!")
        
    except Exception as e:
        print(f"❌ Error initializing OpenAI client: {e}")
else:
    print(f"❌ OpenAI API key NOT found in environment!")
    print(f"   Please check your .env file")
    print(f"   Expected location: {env_path.absolute()}")

