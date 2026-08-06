# Testing Guide for YouTube Product Crew

## Installation

Install test dependencies:

```bash
# Using uv
uv sync --extra test

# Or using pip
pip install pytest pytest-cov pytest-mock pytest-asyncio
```

## Running Tests

### Run all tests:
```bash
pytest
```

### Run specific test file:
```bash
pytest tests/youtube_product_crew/test_validation.py
```

### Run with coverage:
```bash
pytest --cov=src/youtube_product_crew --cov-report=html
```

### Run with verbose output:
```bash
pytest -v
```

### Run specific test class:
```bash
pytest tests/youtube_product_crew/test_validation.py::TestValidateURL
```

### Run performance tests only:
```bash
pytest tests/youtube_product_crew/test_validation.py -k "Performance"
```

### Run tests matching a pattern:
```bash
pytest -k "test_validate_url"
```

### Run tests by marker:
```bash
pytest -m unit
pytest -m integration
pytest -m slow
pytest -m asyncio
```
Markers are registered in `pyproject.toml` under `[tool.pytest.ini_options]` (`unit`, `integration`, `slow`, `asyncio`). `--strict-markers` is enabled, so any marker used in a test must be one of these (or a built-in pytest marker).

## Test Structure

Test structure mirrors the source code structure:

```
tests/
├── __init__.py
├── README.md            # This file
├── conftest.py          # Pytest fixtures and configuration
└── youtube_product_crew/    # Mirrors src/youtube_product_crew/
    ├── __init__.py
    ├── test_affiliate_database.py
    ├── test_async_crew_runner.py
    ├── test_async_utils.py
    ├── test_base_database.py
    ├── test_cache_manager.py
    ├── test_config_loader.py
    ├── test_constants.py
    ├── test_cost_database.py
    ├── test_cost_integration.py
    ├── test_cost_tracker.py
    ├── test_crew_runner.py
    ├── test_crew.py
    ├── test_database.py
    ├── test_export_manager.py
    ├── test_gui_affiliate_handlers.py
    ├── test_gui_cost_handlers.py
    ├── test_gui_crew_handlers.py
    ├── test_gui_export_handlers.py
    ├── test_gui_helpers.py
    ├── test_gui_metrics_handlers.py
    ├── test_gui_url_handlers.py
    ├── test_gui.py
    ├── test_logging_config.py
    ├── test_main.py
    ├── test_metrics_database.py
    ├── test_metrics_integration.py
    ├── test_metrics_tracker.py
    ├── test_progress_tracker.py
    ├── test_utils.py
    ├── test_validation.py
    └── tools/           # Mirrors src/youtube_product_crew/tools/
        ├── __init__.py
        ├── test_affiliate_link_tool.py
        ├── test_dalle_tool.py
        ├── test_image_generator.py
        └── test_url_tool.py
```

**Important**: The test directory structure must mirror the source code structure. If source has `src/youtube_product_crew/database.py`, tests go in `tests/youtube_product_crew/test_database.py`.

## Test Coverage

All test modules must include comprehensive coverage:

### Test Requirements

Each test module should include:

1. **Edge Cases**: Test boundary conditions, empty inputs, None values, invalid inputs, extreme values
2. **Validation Tests**: Test input validation, type checking, constraint enforcement, and error handling
3. **Performance Metrics**: Measure and assert execution time, memory usage, or operation counts for critical paths

### Current Test Modules

- ✅ **Validation module** (`test_validation.py`) - Comprehensive coverage including:
  - Edge cases for all validation functions
  - Input validation tests
  - Performance tests (execution time, memory usage, operation counts)
- ✅ **Database modules** - Tests for database operations
- ✅ **GUI modules** - Tests for GUI handlers and helpers
- ✅ **Tool modules** - Tests for various tools (URL, affiliate links, DALL-E, image generation)
- ✅ **Core modules** - Tests for crew, crew runner, config loader, etc.
- ✅ **Cost tracking modules** (`test_cost_database.py`, `test_cost_tracker.py`, `test_cost_integration.py`, `test_gui_cost_handlers.py`) - Tests for cost tracking, persistence, and GUI integration
- ✅ **Metrics tracking modules** (`test_metrics_tracker.py`, `test_metrics_database.py`, `test_metrics_integration.py`, `test_gui_metrics_handlers.py`) - Tests for metrics collection, persistence, integration utilities, and GUI display
- ✅ **Async crew execution** (`test_async_crew_runner.py`, `test_async_utils.py`) - Tests using `@pytest.mark.asyncio` (requires `pytest-asyncio`)

## Writing New Tests

### Test File Naming
- Test file naming: `test_<module_name>.py` (e.g., `test_database.py` for `database.py`)
- Test function naming: `test_<function_name>_<scenario>()` (e.g., `test_add_url_with_valid_input`)

### Test Organization
1. Follow the existing test structure (mirror source code structure)
2. Use fixtures from `conftest.py` when available
3. Group related tests in classes: `Test<FunctionName>` or `Test<ClassName>`
4. Use descriptive docstrings for test methods
5. Include performance tests for critical functions

### Required Test Types

All new test modules must include:

1. **Edge Cases**: 
   - Boundary conditions (min/max values)
   - Empty inputs (None, empty strings, empty collections)
   - Invalid inputs (wrong types, malformed data)
   - Extreme values (very large inputs, special characters)

2. **Validation Tests**:
   - Input validation
   - Type checking
   - Constraint enforcement
   - Error handling

3. **Performance Metrics**:
   - Execution time measurements (for critical paths)
   - Memory usage measurements (for operations that process large data)
   - Operation counts (to verify scalability/O complexity)

## Example Tests

### Basic Validation Test

```python
def test_valid_input(self, patch_config_loader: Any) -> None:
    """Test valid input scenario."""
    valid, error = validate_function("valid_input")
    assert valid is True
    assert error is None
```

### Edge Case Test

```python
def test_none_input(self, patch_config_loader: Any) -> None:
    """Test None input handling."""
    valid, error = validate_function(None)
    assert valid is False
    assert error is not None
    assert "is required" in error
```

### Performance Test (Execution Time)

```python
def test_function_execution_time(self, patch_config_loader: Any) -> None:
    """Test execution time for function."""
    import time
    import statistics
    
    input_data = "test_input"
    iterations = 1000
    times = []
    
    for _ in range(iterations):
        start = time.perf_counter()
        function_to_test(input_data)
        end = time.perf_counter()
        times.append((end - start) * 1000)  # Convert to milliseconds
    
    avg_time = statistics.mean(times)
    assert avg_time < 1.0, f"Average execution time {avg_time:.3f}ms exceeds 1ms"
```

### Performance Test (Memory Usage)

```python
def test_function_memory_usage(self, patch_config_loader: Any) -> None:
    """Test memory usage for function."""
    import tracemalloc
    
    input_data = "test_input"
    iterations = 100
    
    tracemalloc.start()
    start_snapshot = tracemalloc.take_snapshot()
    
    for _ in range(iterations):
        function_to_test(input_data)
    
    end_snapshot = tracemalloc.take_snapshot()
    tracemalloc.stop()
    
    top_stats = end_snapshot.compare_to(start_snapshot, "lineno")
    total_memory = sum(stat.size_diff for stat in top_stats)
    
    assert total_memory < 1024 * 1024, (
        f"Memory usage {total_memory / 1024:.2f}KB exceeds 1MB"
    )
```

### Performance Test (Scalability)

```python
def test_function_operation_count(self, patch_config_loader: Any) -> None:
    """Test operation count for function (scalability)."""
    import time
    
    sizes = [10, 50, 100, 200, 400]
    times = []
    
    for size in sizes:
        input_data = "a" * size
        start = time.perf_counter()
        for _ in range(100):
            function_to_test(input_data)
        end = time.perf_counter()
        times.append((end - start) * 1000)
    
    # Check that time increases sub-linearly or linearly (not quadratic)
    time_ratio = times[-1] / times[0] if times[0] > 0 else 1
    size_ratio = sizes[-1] / sizes[0]
    
    assert time_ratio <= size_ratio * 2, (
        f"Time growth {time_ratio:.2f}x exceeds size growth {size_ratio:.2f}x"
    )
```

