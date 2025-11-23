# Code Style and Consistency Rules

> **Note:** For Cursor AI assistance, see `.cursorrules`. This document provides detailed examples and explanations for human reference, code reviews, and team onboarding.

This document outlines the coding standards and consistency rules for the YouTube Product Crew project. All code should adhere to these guidelines to ensure maintainability and readability.

## Table of Contents

1. [Import Organization](#1-import-organization)
2. [Docstring Style](#2-docstring-style)
3. [Type Hints](#3-type-hints)
4. [Path Handling](#4-path-handling)
5. [Error Handling and Logging](#5-error-handling-and-logging)
6. [String Formatting](#6-string-formatting)
7. [Database Session Management](#7-database-session-management)
8. [Function Naming](#8-function-naming)
9. [Constants and Configuration](#9-constants-and-configuration)
10. [File Structure](#10-file-structure)
11. [Environment Variable Handling](#11-environment-variable-handling)
12. [Return Value Consistency](#12-return-value-consistency)
13. [Boolean Handling](#13-boolean-handling)
14. [Code Comments](#14-code-comments)
15. [Configuration Management](#15-configuration-management)

---

## 1. Import Organization

**Rule:** Use a consistent import order with clear sections separated by blank lines.

### Standard Import Order:
1. Standard library imports
2. Third-party imports
3. Local application imports

### Example:
```python
# Standard library imports
import os
import sys
from pathlib import Path
from typing import Optional, List, Dict
from datetime import datetime

# Third-party imports
from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task
from sqlalchemy import Column, Integer, String
import gradio as gr
import yaml

# Local application imports
from .database import db_manager
from .utils import get_output_dir
from .logging_config import get_logger
from .tools.dalle_tool import DalleImageGeneratorTool
```

### Guidelines:
- Group imports by category with blank lines between groups
- Sort imports alphabetically within each group
- Use absolute imports for local modules (prefer `from .module import` over `from module import`)
- Avoid wildcard imports (`from module import *`)
- Use `import` for standard library and third-party, use `from` for local modules

---

## 2. Docstring Style

**Rule:** Use Google-style docstrings for all public functions, classes, and modules.

### Module-Level Docstrings:
```python
"""
Module-level docstring explaining the module's purpose.

This module provides functionality for [description].
"""
```

### Function Docstrings:
```python
def function_name(param: str, optional_param: int = 10) -> str:
    """
    Brief one-line description of the function.
    
    More detailed description if needed. Explain what the function does,
    any important behavior, or edge cases.
    
    Args:
        param: Description of parameter. Include type info if not obvious.
        optional_param: Description of optional parameter. Defaults to 10.
        
    Returns:
        Description of return value. Include type if not obvious.
        
    Raises:
        ValueError: When parameter is invalid or missing.
        FileNotFoundError: When required file doesn't exist.
        
    Example:
        >>> result = function_name("test", optional_param=5)
        >>> print(result)
        "test_result"
    """
```

### Class Docstrings:
```python
class MyClass:
    """
    Brief description of the class.
    
    More detailed description of the class purpose and usage.
    
    Attributes:
        attribute_name: Description of attribute.
        another_attr: Description of another attribute.
    """
```

### Guidelines:
- All public functions must have docstrings
- Private functions (starting with `_`) should have docstrings if non-trivial
- Include type information in docstrings if not clear from type hints
- Document all parameters, return values, and exceptions
- Use examples for complex functions

---

## 3. Type Hints

**Rule:** All function parameters and return values must have type hints.

### Basic Type Hints:
```python
def get_urls(content_type: str = None, active_only: bool = True) -> List[ContentURL]:
    """Get URLs from the database."""
    pass
```

### Using Optional:
```python
from typing import Optional, List, Dict, Any

def process_data(
    data: Optional[Dict[str, Any]] = None,
    items: List[str] = None
) -> Optional[str]:
    """Process data with optional parameters."""
    pass
```

### Type Hints for Classes:
```python
class DatabaseManager:
    def __init__(self, database_url: str = None) -> None:
        """Initialize database manager."""
        pass
    
    def get_by_id(self, record_id: int) -> Optional[ContentURL]:
        """Get record by ID."""
        pass
```

### Guidelines:
- Use `Optional[T]` instead of `T = None` for nullable types
- Use specific types instead of `Any` when possible
- Use `List[T]`, `Dict[K, V]` from `typing` module
- Add type hints to class attributes when appropriate
- Use `-> None` for functions that don't return values

---

## 4. Path Handling

**Rule:** Use `pathlib.Path` instead of `os.path.join` for all path operations.

### Good Examples:
```python
from pathlib import Path

# Get project root
project_root = Path(__file__).parent.parent.parent

# Join paths
output_path = project_root / "output" / "images"
env_path = Path(__file__).parent.parent.parent / '.env'

# Create directories
output_path.mkdir(parents=True, exist_ok=True)

# Check existence
if env_path.exists():
    load_dotenv(dotenv_path=env_path)
```

### Avoid:
```python
import os

# ❌ Don't use os.path.join
output_path = os.path.join(os.path.dirname(__file__), "output")
db_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'database.db')
```

### Guidelines:
- Always use `pathlib.Path` for path operations
- Use `/` operator for joining paths (e.g., `path / "subdir" / "file.txt"`)
- Use `.mkdir(parents=True, exist_ok=True)` for creating directories
- Convert to string only when necessary (e.g., for SQLAlchemy URLs: `str(path)`)

---

## 5. Error Handling and Logging

**Rule:** Always use the centralized logger and handle exceptions consistently.

### Logger Setup:
```python
from .logging_config import get_logger

logger = get_logger(__name__)
```

### Error Handling Pattern:
```python
def process_data(data: Dict[str, Any]) -> Optional[str]:
    """
    Process data with proper error handling.
    
    Args:
        data: Data dictionary to process
        
    Returns:
        Processed result or None on error
        
    Raises:
        ValueError: When data is invalid
    """
    try:
        logger.info(f"Processing data: {data.get('key', 'unknown')}")
        
        # Validate input
        if not data:
            raise ValueError("Data cannot be empty")
        
        # Process data
        result = perform_operation(data)
        logger.info("Data processed successfully")
        return result
        
    except ValueError as e:
        logger.error(f"Invalid data provided: {e}")
        raise
    except FileNotFoundError as e:
        logger.error(f"Required file not found: {e}")
        raise
    except Exception as e:
        logger.error(f"Unexpected error processing data: {e}")
        raise
```

### Guidelines:
- Always use `get_logger(__name__)` at module level
- Log at appropriate levels:
  - `DEBUG`: Detailed information for debugging
  - `INFO`: General informational messages
  - `WARNING`: Warning messages for potential issues
  - `ERROR`: Error messages for failures
  - `CRITICAL`: Critical errors that may stop execution
- Catch specific exceptions when possible, not generic `Exception`
- Re-raise exceptions after logging unless you're handling them
- Include context in error messages (what operation failed, why)

---

## 6. String Formatting

**Rule:** Use f-strings for all string formatting (Python 3.10+).

### Good Examples:
```python
# Simple formatting
message = f"Found {count} items for {product_name}"

# With expressions
result = f"Total: {sum(items)} items"

# Multi-line f-strings
message = (
    f"Processing {len(items)} items:\n"
    f"  - Success: {success_count}\n"
    f"  - Failed: {failed_count}"
)

# With format specifiers
price = f"${amount:.2f}"
percentage = f"{ratio:.1%}"
```

### Avoid:
```python
# ❌ Don't use .format()
message = "Found {} items for {}".format(count, product_name)

# ❌ Don't use % formatting
message = "Found %d items for %s" % (count, product_name)

# ❌ Don't use string concatenation for complex formatting
message = "Found " + str(count) + " items for " + product_name
```

### Guidelines:
- Always use f-strings for string interpolation
- Use parentheses for multi-line f-strings
- Use format specifiers when needed (`.2f`, `.1%`, etc.)
- Keep f-strings readable; extract complex expressions to variables if needed

---

## 7. Database Session Management

**Rule:** Always use context managers for database sessions.

### Pattern (Already Implemented):
```python
def get_record(self, record_id: int) -> Optional[ContentURL]:
    """Get record by ID using context manager."""
    with self.get_session() as session:
        result = session.query(ContentURL).filter(
            ContentURL.id == record_id
        ).first()
        
        if result:
            session.expunge(result)
        
        return result
```

### Guidelines:
- Always use `with self.get_session() as session:` pattern
- Expunge objects from session before returning them
- Never keep session objects outside the context manager
- Handle exceptions within the context manager when appropriate

---

## 8. Function Naming

**Rule:** Use descriptive, snake_case names for functions and variables.

### Good Examples:
```python
def get_affiliate_link_by_product(product_name: str) -> Optional[AffiliateLink]:
    """Get affiliate link for a product."""
    pass

def normalize_keywords(keywords: str) -> str:
    """Normalize keywords string."""
    pass

def validate_required_fields(fields: dict, required: list) -> tuple[bool, str]:
    """Validate required fields."""
    pass
```

### Avoid:
```python
# ❌ Too short or unclear
def getLink(pn: str):
    pass

# ❌ Not descriptive
def process(d):
    pass

# ❌ Wrong naming convention
def GetURL():
    pass
```

### Guidelines:
- Use snake_case for functions and variables
- Use descriptive names that explain purpose
- Use verbs for functions (get, set, create, delete, update, validate)
- Use nouns for variables and classes
- Avoid abbreviations unless widely understood
- Boolean functions should sound like questions: `is_active()`, `has_permission()`

---

## 9. Constants and Configuration

**Rule:** Define constants at module level, use UPPER_CASE with underscores.

### Module-Level Constants:
```python
# Image generation defaults
DEFAULT_IMAGE_SIZE = "1024x1024"
DEFAULT_IMAGE_QUALITY = "standard"
DEFAULT_IMAGE_MODEL = "dall-e-3"
MAX_IMAGE_PROMPTS = 8

# Database defaults
DEFAULT_DB_PATH = "content_urls.db"
MAX_SEARCH_RESULTS = 100

# Server defaults
DEFAULT_PORT = 7860
DEFAULT_HOST = "127.0.0.1"

# Content types
CONTENT_TYPE_YOUTUBE = "youtube"
CONTENT_TYPE_SOCIAL = "social"
CONTENT_TYPE_OTHER = "other"
```

### Usage:
```python
def generate_image(
    size: str = DEFAULT_IMAGE_SIZE,
    quality: str = DEFAULT_IMAGE_QUALITY
) -> str:
    """Generate image with defaults."""
    pass
```

### Guidelines:
- Define constants at module level
- Use UPPER_CASE with underscores
- Group related constants together
- Document constants with comments if not self-explanatory
- Avoid magic numbers and strings in code
- Consider creating a `constants.py` module for shared constants

---

## 10. File Structure

**Rule:** Each module should have a clear single responsibility and module-level docstring.

### Standard File Structure:
```python
"""
Module-level docstring explaining the module's purpose.

This module provides [description of functionality].
"""

# Standard library imports
import os
from pathlib import Path
from typing import Optional, List

# Third-party imports
from sqlalchemy import Column, Integer

# Local application imports
from .base_database import Base, BaseDBManager
from .logging_config import get_logger

# Module-level constants
DEFAULT_VALUE = 10

# Logger setup
logger = get_logger(__name__)

# Classes
class MyClass:
    """Class docstring."""
    pass

# Functions
def public_function() -> None:
    """Function docstring."""
    pass

def _private_function() -> None:
    """Private function docstring."""
    pass

# Module-level code (if any)
if __name__ == "__main__":
    # Code for direct execution
    pass
```

### Guidelines:
- Start with module docstring
- Organize imports as specified in rule #1
- Define constants after imports
- Set up logger after imports
- Define classes, then functions
- Keep files focused on a single responsibility
- Split large files (>500 lines) into smaller modules
- Use `if __name__ == "__main__":` for executable scripts

---

## 11. Environment Variable Handling

**Rule:** Load environment variables at module level, validate required ones early.

### Pattern:
```python
"""
Module for handling environment configuration.
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
env_path = Path(__file__).parent.parent.parent / '.env'
load_dotenv(dotenv_path=env_path)

# Validate required environment variables
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
if not OPENAI_API_KEY:
    raise ValueError(
        "OPENAI_API_KEY not found in environment variables. "
        "Please set it in your .env file or environment."
    )

# Optional environment variables with defaults
PORT = int(os.getenv('PORT', 7860))
DEBUG = os.getenv('DEBUG', 'False').lower() == 'true'
```

### Guidelines:
- Load `.env` file at module level using consistent path resolution
- Validate required environment variables immediately
- Provide sensible defaults for optional variables
- Use type conversion (e.g., `int()`, `bool()`) for non-string values
- Document required environment variables in module docstring or README

---

## 12. Return Value Consistency

**Rule:** Functions should return consistent types; use `Optional` for nullable returns.

### Good Examples:
```python
from typing import Optional, List

def get_by_id(record_id: int) -> Optional[ContentURL]:
    """
    Get record by ID.
    
    Returns:
        ContentURL if found, None otherwise.
    """
    with self.get_session() as session:
        result = session.query(ContentURL).filter(
            ContentURL.id == record_id
        ).first()
        
        if result:
            session.expunge(result)
            return result
        return None

def get_all(active_only: bool = True) -> List[ContentURL]:
    """
    Get all records.
    
    Returns:
        List of ContentURL objects, empty list if none found.
    """
    # Always return a list, never None
    results = []
    # ... fetch logic
    return results
```

### Avoid:
```python
# ❌ Inconsistent return types
def get_by_id(record_id: int):
    """Returns ContentURL, None, or False."""
    if error:
        return False  # Should raise exception instead
    return result or None  # Should be explicit
```

### Guidelines:
- Use `Optional[T]` for functions that may return `None`
- Always return the same type (don't mix `None`, `False`, empty string, etc.)
- Return empty collections (`[]`, `{}`) instead of `None` when appropriate
- Raise exceptions for error conditions instead of returning error values
- Document return types clearly in docstrings

---

## 13. Boolean Handling

**Rule:** Use explicit boolean checks, avoid truthiness for nullable values.

### Good Examples:
```python
# Explicit None check
if value is not None:
    process(value)

# Explicit empty string check
if value and value.strip():
    process(value)

# Explicit boolean check
if is_active is True:
    enable_feature()

# Check for empty collections
if items:  # OK for collections
    process_items(items)

# Combined checks
if value is not None and value.strip():
    process(value)
```

### Avoid:
```python
# ❌ Truthiness check on nullable value
if value:  # Fails if value is 0, empty string, or None
    process(value)

# ❌ Implicit boolean conversion
if not value:  # Unclear what this checks
    return
```

### Guidelines:
- Use `is None` / `is not None` for None checks
- Use `== True` / `== False` for explicit boolean checks when needed
- Use `.strip()` for string validation before truthiness checks
- Be explicit about what you're checking (None, empty, zero, etc.)
- Collections can use truthiness (`if items:` is fine)

---

## 14. Code Comments

**Rule:** Use comments to explain why, not what. Prefer clear code over comments.

### Good Examples:
```python
# Use context manager to ensure session is properly closed even on exceptions
with self.get_session() as session:
    result = session.query(ContentURL).all()

# Expunge objects to make them usable after session closes
for obj in results:
    session.expunge(obj)

# Handle Windows-specific Unicode encoding issues
if platform.system() == 'Windows':
    subprocess.run(['chcp', '65001'], shell=True, capture_output=True)
```

### Avoid:
```python
# ❌ Comments that explain obvious code
# Get a session from the database
session = self.get_session()

# ❌ Comments that should be code
# TODO: Fix this later
# FIXME: This is broken

# ❌ Outdated comments
# This function does X (but code now does Y)
```

### Guidelines:
- Write self-documenting code (clear names, simple logic)
- Use comments to explain why, not what
- Explain complex algorithms or business logic
- Document workarounds or platform-specific code
- Keep comments up-to-date with code changes
- Remove commented-out code (use version control instead)

---

## 15. Configuration Management

**Rule:** Centralize configuration values, avoid hardcoding.

### Create a Constants Module:
```python
# src/youtube_product_crew/constants.py
"""
Application-wide constants and configuration values.
"""

# Image Generation
DEFAULT_IMAGE_MODEL = "dall-e-3"
DEFAULT_IMAGE_SIZE = "1024x1024"
DEFAULT_IMAGE_QUALITY = "standard"
MAX_IMAGE_PROMPTS = 8

# Image Size Options
IMAGE_SIZE_OPTIONS = ["1024x1024", "1792x1024", "1024x1792"]

# Database
DEFAULT_DB_NAME = "content_urls.db"
AFFILIATE_DB_NAME = "affiliate_links.db"

# Server
DEFAULT_PORT = 7860
DEFAULT_HOST = "127.0.0.1"
EXTERNAL_HOST = "0.0.0.0"

# Content Types
CONTENT_TYPE_YOUTUBE = "youtube"
CONTENT_TYPE_SOCIAL = "social"
CONTENT_TYPE_OTHER = "other"
CONTENT_TYPES = [CONTENT_TYPE_YOUTUBE, CONTENT_TYPE_SOCIAL, CONTENT_TYPE_OTHER]

# Limits
MAX_SEARCH_RESULTS = 100
MAX_URLS_PER_PRODUCT = 3
MAX_KEYWORD_LENGTH = 200
```

### Usage:
```python
from .constants import (
    DEFAULT_IMAGE_MODEL,
    DEFAULT_IMAGE_SIZE,
    DEFAULT_IMAGE_QUALITY
)

def generate_image(
    model: str = DEFAULT_IMAGE_MODEL,
    size: str = DEFAULT_IMAGE_SIZE,
    quality: str = DEFAULT_IMAGE_QUALITY
) -> str:
    """Generate image with default configuration."""
    pass
```

### Guidelines:
- Extract all magic strings and numbers to constants
- Group related constants together
- Use descriptive constant names
- Consider environment-specific configuration files
- Document configuration options
- Provide sensible defaults

---

## Tool Configuration

This project uses the following tools for code quality:

- **Ruff**: Fast Python linter and formatter
- **Black**: Code formatter
- **MyPy**: Static type checker

Configuration is in `pyproject.toml`. Run:

```bash
# Format code
ruff format .

# Lint code
ruff check .

# Type check
mypy src/
```

---

## Enforcement

These rules should be:
1. **Reviewed** during code reviews
2. **Enforced** by automated tools (Ruff, Black, MyPy)
3. **Updated** as the project evolves
4. **Documented** when exceptions are needed

---

## Questions or Updates

If you have questions about these rules or need to propose changes, please:
1. Document the rationale for the change
2. Update this document
3. Update tool configurations if needed
4. Communicate changes to the team

