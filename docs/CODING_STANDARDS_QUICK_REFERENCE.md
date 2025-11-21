# Coding Standards Quick Reference

This is a quick reference guide for the most common coding standards. For detailed rules, see [CODE_STYLE.md](../CODE_STYLE.md).

## Import Order

```python
# 1. Standard library
import os
from pathlib import Path

# 2. Third-party
from crewai import Agent
import gradio as gr

# 3. Local
from .database import db_manager
```

## Type Hints

```python
def function(param: str, optional: int = None) -> Optional[str]:
    """Always use type hints."""
    pass
```

## Path Handling

```python
# ✅ Use pathlib
path = Path(__file__).parent / "output"

# ❌ Don't use os.path
path = os.path.join(os.path.dirname(__file__), "output")
```

## Logging

```python
from .logging_config import get_logger

logger = get_logger(__name__)
logger.info("Message")
logger.error(f"Error: {e}")
```

## String Formatting

```python
# ✅ Use f-strings
message = f"Found {count} items"

# ❌ Don't use .format() or %
```

## Constants

```python
# ✅ Use constants module
from .constants import DEFAULT_IMAGE_SIZE

# ❌ Don't hardcode
size = "1024x1024"
```

## Error Handling

```python
try:
    result = operation()
    logger.info("Success")
except SpecificError as e:
    logger.error(f"Error: {e}")
    raise
```

## Docstrings

```python
def function(param: str) -> str:
    """
    Brief description.
    
    Args:
        param: Description
        
    Returns:
        Description
    """
    pass
```

## Running Tools

```bash
# Format code
ruff format .

# Check code
ruff check .

# Type check
mypy src/
```

