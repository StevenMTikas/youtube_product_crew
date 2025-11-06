# Environment Configuration Guide

## Overview

The YouTube Product Crew uses environment variables for API keys and configuration. These are stored in the `.env` file in the project root.

---

## .env File Location

```
youtube_product_crew/
├── .env                    # Environment variables file
├── src/
├── docs/
└── ...
```

---

## Current Configuration

Your `.env` file is already configured with the following API keys:

### ✅ OpenAI API Key
- **Variable:** `OPENAI_API_KEY`
- **Status:** ✅ Configured
- **Used for:**
  - AI agents (GPT-4, GPT-4o-mini)
  - DALL-E image generation
  - Text generation tasks

### ✅ Google API Key
- **Variable:** `GOOGLE_API_KEY`
- **Status:** ✅ Configured
- **Used for:**
  - Gemini research agent
  - Google AI services

### ✅ DeepSeek API Key
- **Variable:** `DEEPSEEK_API_KEY`
- **Status:** ✅ Configured
- **Used for:**
  - DeepSeek research agent

### ✅ Serper API Key
- **Variable:** `SERPER_API_KEY`
- **Status:** ✅ Configured
- **Used for:**
  - Web search functionality
  - Research tools

### ✅ ElevenLabs API Key
- **Variable:** `ELEVENLABS_API_KEY`
- **Status:** ✅ Configured
- **Used for:**
  - Text-to-speech (if implemented)
  - Voice generation

---

## How It Works

### Automatic Loading

The project automatically loads environment variables from the `.env` file when you run:

```bash
# Any of these commands
uv run youtube_product_crew
uv run gui
python -m youtube_product_crew.main
```

### Loading Mechanism

The `.env` file is loaded in these files:
1. **`src/youtube_product_crew/main.py`** - Main entry point
2. **`src/youtube_product_crew/crew_runner.py`** - Crew execution
3. **`src/youtube_product_crew/tools/image_generator.py`** - DALL-E image generation

### Code Implementation

```python
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
env_path = Path(__file__).parent.parent.parent / '.env'
load_dotenv(dotenv_path=env_path)
```

---

## DALL-E Configuration

### API Key Usage

The DALL-E image generator uses the `OPENAI_API_KEY` from your `.env` file:

```python
import os
from openai import OpenAI

# Get API key from environment
api_key = os.getenv('OPENAI_API_KEY')

# Initialize OpenAI client
client = OpenAI(api_key=api_key)
```

### Verification

To verify your API key is loaded correctly:

```bash
python test_api_key.py
```

**Expected output:**
```
✅ OpenAI API key loaded successfully!
   Key: sk-proj-wB...VJAA
   Length: 164 characters
✅ OpenAI client initialized successfully!

🎨 DALL-E is ready to generate images!
```

---

## Testing API Keys

### Test OpenAI API Key

```bash
python test_api_key.py
```

### Test in Python

```python
import os
from dotenv import load_dotenv

load_dotenv()

# Check if key is loaded
api_key = os.getenv('OPENAI_API_KEY')
print(f"API Key loaded: {bool(api_key)}")
print(f"Key length: {len(api_key) if api_key else 0}")
```

---

## Security Best Practices

### ✅ DO:
- Keep `.env` file in project root
- Add `.env` to `.gitignore` (already done)
- Never commit API keys to version control
- Use different keys for development/production
- Rotate keys periodically

### ❌ DON'T:
- Share your `.env` file
- Commit `.env` to Git
- Hardcode API keys in code
- Use production keys in development
- Share API keys in screenshots

---

## .gitignore Configuration

Your `.env` file should be in `.gitignore`:

```gitignore
# Environment variables
.env
.env.local
.env.*.local
```

**Status:** ✅ Already configured (standard Python .gitignore)

---

## Adding New API Keys

To add a new API key:

1. **Edit `.env` file:**
   ```bash
   # Add new line
   NEW_API_KEY=your-key-here
   ```

2. **Access in code:**
   ```python
   import os
   from dotenv import load_dotenv
   
   load_dotenv()
   new_key = os.getenv('NEW_API_KEY')
   ```

3. **Document in this file**

---

## Troubleshooting

### "API key not found"

**Problem:** Environment variables not loading

**Solutions:**

1. **Verify .env file exists:**
   ```bash
   ls .env
   ```

2. **Check file contents:**
   ```bash
   cat .env
   ```

3. **Verify python-dotenv is installed:**
   ```bash
   pip list | grep python-dotenv
   ```

4. **Reinstall dependencies:**
   ```bash
   uv sync
   ```

### "Invalid API key"

**Problem:** API key is incorrect or expired

**Solutions:**

1. **Verify key format:**
   - OpenAI keys start with `sk-proj-` or `sk-`
   - Check for extra spaces or newlines

2. **Test key directly:**
   ```bash
   python test_api_key.py
   ```

3. **Get new key:**
   - OpenAI: https://platform.openai.com/api-keys
   - Google: https://makersuite.google.com/app/apikey
   - DeepSeek: https://platform.deepseek.com/

### "Module 'dotenv' not found"

**Problem:** python-dotenv not installed

**Solution:**
```bash
uv sync
# or
pip install python-dotenv
```

---

## Environment Variables Reference

### Required for Basic Operation

| Variable | Required | Used By |
|----------|----------|---------|
| `OPENAI_API_KEY` | ✅ Yes | All agents, DALL-E |

### Optional (for specific features)

| Variable | Required | Used By |
|----------|----------|---------|
| `GOOGLE_API_KEY` | ⚠️ Optional | Gemini agent |
| `DEEPSEEK_API_KEY` | ⚠️ Optional | DeepSeek agent |
| `SERPER_API_KEY` | ⚠️ Optional | Web search |
| `ELEVENLABS_API_KEY` | ⚠️ Optional | Voice generation |

**Note:** The crew can run with just `OPENAI_API_KEY`, but some agents may be disabled.

---

## API Key Sources

### Where to Get API Keys

1. **OpenAI (Required)**
   - URL: https://platform.openai.com/api-keys
   - Cost: Pay-as-you-go
   - Used for: GPT-4, DALL-E

2. **Google AI (Optional)**
   - URL: https://makersuite.google.com/app/apikey
   - Cost: Free tier available
   - Used for: Gemini

3. **DeepSeek (Optional)**
   - URL: https://platform.deepseek.com/
   - Cost: Pay-as-you-go
   - Used for: DeepSeek models

4. **Serper (Optional)**
   - URL: https://serper.dev/
   - Cost: Free tier available
   - Used for: Web search

5. **ElevenLabs (Optional)**
   - URL: https://elevenlabs.io/
   - Cost: Free tier available
   - Used for: Voice generation

---

## Cost Management

### Monitor Usage

- **OpenAI:** https://platform.openai.com/usage
- **Google:** https://console.cloud.google.com/
- **DeepSeek:** Check your dashboard

### Set Limits

Most platforms allow you to set spending limits:
1. Go to billing settings
2. Set monthly limit
3. Enable usage alerts

---

## Example .env File

```bash
# OpenAI API (Required)
OPENAI_API_KEY=sk-proj-your-key-here

# Google AI (Optional)
GOOGLE_API_KEY=your-google-key-here

# DeepSeek (Optional)
DEEPSEEK_API_KEY=sk-your-deepseek-key-here

# Serper (Optional)
SERPER_API_KEY=your-serper-key-here

# ElevenLabs (Optional)
ELEVENLABS_API_KEY=your-elevenlabs-key-here
```

---

## Verification Checklist

Before running the crew:

- [ ] `.env` file exists in project root
- [ ] `OPENAI_API_KEY` is set
- [ ] API key is valid (test with `test_api_key.py`)
- [ ] `python-dotenv` is installed
- [ ] No extra spaces in API keys
- [ ] `.env` is in `.gitignore`

---

## Summary

✅ **Your configuration is complete!**

- `.env` file is properly configured
- All API keys are set
- DALL-E is ready to use
- Environment loading is automatic

**Test it:**
```bash
python test_api_key.py
```

**Run the crew:**
```bash
uv run youtube_product_crew
```

**Images will be generated automatically!** 🎨

---

## Related Documentation

- **Setup Guide:** [SETUP_GUIDE.md](SETUP_GUIDE.md)
- **DALL-E Guide:** [DALLE_IMAGE_GENERATION.md](DALLE_IMAGE_GENERATION.md)
- **Quick Start:** [QUICK_START.md](QUICK_START.md)

