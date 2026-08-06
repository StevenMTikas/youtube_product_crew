"""
Tests for the async_utils module.

This module tests run_concurrent and sync_to_async helpers for
running coroutines with concurrency limits and adapting sync callables.
"""

# Standard library imports
import asyncio
import threading

# Third-party imports
import pytest

# Local application imports
from youtube_product_crew.async_utils import run_concurrent, sync_to_async


class TestRunConcurrent:
    """Test suite for run_concurrent."""

    @pytest.mark.asyncio
    async def test_results_returned_in_input_order(self):
        """Test that results preserve input order regardless of completion order."""

        async def make_value(value: int, delay: float) -> int:
            await asyncio.sleep(delay)
            return value

        tasks = [
            make_value(1, 0.03),
            make_value(2, 0.01),
            make_value(3, 0.02),
        ]

        results = await run_concurrent(tasks)

        assert results == [1, 2, 3]

    @pytest.mark.asyncio
    async def test_respects_max_concurrent(self):
        """Test that no more than max_concurrent coroutines run at once."""
        active = 0
        peak = 0
        lock = asyncio.Lock()

        async def bounded_work() -> None:
            nonlocal active, peak
            async with lock:
                active += 1
                peak = max(peak, active)
            await asyncio.sleep(0.02)
            async with lock:
                active -= 1

        tasks = [bounded_work() for _ in range(10)]

        await run_concurrent(tasks, max_concurrent=2)

        assert peak <= 2

    @pytest.mark.asyncio
    async def test_empty_task_list(self):
        """Test that an empty task list returns an empty result list."""
        results = await run_concurrent([])
        assert results == []

    @pytest.mark.asyncio
    async def test_failing_coroutine_propagates_exception(self):
        """Test that an exception in one coroutine propagates through gather."""

        async def ok() -> int:
            return 1

        async def fails() -> int:
            raise ValueError("boom")

        with pytest.raises(ValueError, match="boom"):
            await run_concurrent([ok(), fails()])


class TestSyncToAsync:
    """Test suite for sync_to_async."""

    @pytest.mark.asyncio
    async def test_wraps_sync_function_result(self):
        """Test that the wrapped function returns the correct result."""

        def add(a: int, b: int) -> int:
            return a + b

        async_add = sync_to_async(add)

        result = await async_add(2, 3)

        assert result == 5

    @pytest.mark.asyncio
    async def test_preserves_function_metadata(self):
        """Test that functools.wraps preserves the original function's name."""

        def my_function(x: int) -> int:
            return x

        wrapped = sync_to_async(my_function)

        assert wrapped.__name__ == "my_function"

    @pytest.mark.asyncio
    async def test_runs_off_the_event_loop_thread(self):
        """Test that the sync function executes in a different thread than the caller."""
        caller_thread = threading.current_thread()
        worker_threads = []

        def record_thread() -> None:
            worker_threads.append(threading.current_thread())

        async_record = sync_to_async(record_thread)
        await async_record()

        assert len(worker_threads) == 1
        assert worker_threads[0] != caller_thread

    @pytest.mark.asyncio
    async def test_propagates_exceptions(self):
        """Test that exceptions raised by the wrapped function propagate."""

        def fails() -> None:
            raise RuntimeError("sync failure")

        async_fails = sync_to_async(fails)

        with pytest.raises(RuntimeError, match="sync failure"):
            await async_fails()

    @pytest.mark.asyncio
    async def test_accepts_kwargs(self):
        """Test that keyword arguments are passed through correctly."""

        def greet(name: str, greeting: str = "Hello") -> str:
            return f"{greeting}, {name}!"

        async_greet = sync_to_async(greet)

        result = await async_greet("World", greeting="Hi")

        assert result == "Hi, World!"
