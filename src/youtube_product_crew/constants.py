"""
Application-wide constants and configuration values.

This module centralizes all application constants. For configurable values that
can be changed via config file, see config_loader.py and config/app_config.yaml.

Constants defined here are typically:
- Fixed values that don't change (file names, environment variable names)
- Enum-like values (content types, image size options)
- Defaults that can be overridden by config file
"""

# Image Generation Constants
# Note: These are defaults that can be overridden by config/app_config.yaml
DEFAULT_IMAGE_MODEL = "dall-e-3"
DEFAULT_IMAGE_SIZE = "1024x1024"
DEFAULT_IMAGE_QUALITY = "standard"
MAX_IMAGE_PROMPTS = 8

# Image Size Options for DALL-E
IMAGE_SIZE_OPTIONS_DALLE3 = ["1024x1024", "1792x1024", "1024x1792"]
IMAGE_SIZE_OPTIONS_DALLE2 = ["256x256", "512x512", "1024x1024"]

# Image Quality Options
IMAGE_QUALITY_OPTIONS = ["standard", "hd"]

# Database Constants
DEFAULT_DB_NAME = "content_urls.db"
AFFILIATE_DB_NAME = "affiliate_links.db"
COST_DB_NAME = "api_costs.db"
METRICS_DB_NAME = "execution_metrics.db"

# Server Configuration
DEFAULT_PORT = 7860
DEFAULT_HOST = "127.0.0.1"
EXTERNAL_HOST = "0.0.0.0"

# Content Types
CONTENT_TYPE_YOUTUBE = "youtube"
CONTENT_TYPE_SOCIAL = "social"
CONTENT_TYPE_OTHER = "other"
CONTENT_TYPES = [CONTENT_TYPE_YOUTUBE, CONTENT_TYPE_SOCIAL, CONTENT_TYPE_OTHER]

# Search and Limits
MAX_SEARCH_RESULTS = 100
MAX_URLS_PER_PRODUCT = 3
MAX_KEYWORD_LENGTH = 200
MAX_TITLE_LENGTH = 200
MAX_URL_LENGTH = 500
MAX_DESCRIPTION_LENGTH = 5000
MAX_CATEGORY_LENGTH = 100
MAX_SEARCH_TERM_LENGTH = 200
MIN_PRODUCT_NAME_LENGTH = 2
MIN_TITLE_LENGTH = 2
MIN_CATEGORY_LENGTH = 2
MAX_INDIVIDUAL_KEYWORD_LENGTH = 50

# Database Field Lengths
DB_STRING_LENGTH_SHORT = 50
DB_STRING_LENGTH_MEDIUM = 100
DB_STRING_LENGTH_LONG = 200
DB_STRING_LENGTH_URL = 500
DB_TEXT_LENGTH = None  # Unlimited for Text fields

# File Paths (relative to project root)
OUTPUT_DIR = "output"
IMAGES_SUBDIR = "images"
CONFIG_DIR = "config"

# Logging
DEFAULT_LOG_LEVEL = "INFO"
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
LOG_DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

# Environment Variable Names
ENV_OPENAI_API_KEY = "OPENAI_API_KEY"
ENV_PORT = "PORT"
ENV_DEBUG = "DEBUG"

# Output File Names
OUTPUT_FILE_OPENAI_RESEARCH = "openai_research.md"
OUTPUT_FILE_DEEPSEEK_RESEARCH = "deepseek_research.md"
OUTPUT_FILE_GEMINI_RESEARCH = "gemini_research.md"
OUTPUT_FILE_FINAL_REPORT = "final_report.md"
OUTPUT_FILE_SCRIPT = "script.md"
OUTPUT_FILE_KEYWORDS = "keywords.md"
OUTPUT_FILE_TITLE = "title.md"
OUTPUT_FILE_DESCRIPTION = "description.md"
OUTPUT_FILE_IMAGE_PROMPTS = "image_prompts.md"
OUTPUT_FILE_IMAGE_GENERATION_REPORT = "image_generation_report.md"

# Background Compilation
BACKGROUND_DIR = "background"
BACKGROUND_FILE_SUFFIX = "_background.md"
BACKGROUND_SECTIONS = [
    ("openai_research", "OpenAI Research", OUTPUT_FILE_OPENAI_RESEARCH),
    ("deepseek_research", "DeepSeek Research", OUTPUT_FILE_DEEPSEEK_RESEARCH),
    ("gemini_research", "Gemini Research", OUTPUT_FILE_GEMINI_RESEARCH),
    ("final_report", "Final Report", OUTPUT_FILE_FINAL_REPORT),
    ("image_prompts", "Image Prompts", OUTPUT_FILE_IMAGE_PROMPTS),
    ("image_generation_report", "Image Generation Report", OUTPUT_FILE_IMAGE_GENERATION_REPORT),
]

DELIVERABLE_DIR = "output"
DELIVERABLE_FILE_SUFFIX = "_deliverable.md"
DELIVERABLE_SECTIONS = [
    ("title", "Title", OUTPUT_FILE_TITLE),
    ("keywords", "Keywords", OUTPUT_FILE_KEYWORDS),
    ("description", "Description", OUTPUT_FILE_DESCRIPTION),
    ("script", "Script", OUTPUT_FILE_SCRIPT),
]
