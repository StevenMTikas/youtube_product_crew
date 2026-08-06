"""
Async utilities and helpers.

Provides helper functions for running asynchronous coroutines with
concurrency limits and adapting synchronous callables for async usage.
"""

# Standard library imports
import asyncio
from collections.abc import Awaitable, Callable, Coroutine
from functools import partial, wraps
from typing import ParamSpec, TypeVar


T = TypeVar("T")
R = TypeVar("R")
P = ParamSpec("P")


async def run_concurrent(
    tasks: list[Coroutine[object, object, T]], max_concurrent: int = 3
) -> list[T]:
    """
    Run multiple async tasks with a concurrency limit.

    Args:
        tasks: Coroutines to execute.
        max_concurrent: Maximum number of tasks allowed to run at once.

    Returns:
        List of task results in the order provided.
    """

    async def bounded_task(task: Coroutine[object, object, T]) -> T:
        async with semaphore:
            return await task

    semaphore = asyncio.Semaphore(max_concurrent)
    return await asyncio.gather(*[bounded_task(task) for task in tasks])


def sync_to_async(func: Callable[P, R]) -> Callable[P, Awaitable[R]]:
    """
    Decorator to run a synchronous function in the default thread pool.

    Args:
        func: Synchronous callable to wrap.

    Returns:
        Async callable that executes the function without blocking the event loop.
    """

    @wraps(func)
    async def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        loop = asyncio.get_running_loop()
        bound_func = partial(func, *args, **kwargs)
        return await loop.run_in_executor(None, bound_func)

    return wrapper

