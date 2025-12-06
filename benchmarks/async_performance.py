"""
Performance benchmarking for async vs sync crew execution.

This module provides benchmarks to compare the performance of synchronous
and asynchronous crew execution methods.
"""

# Standard library imports
import asyncio
import statistics
import sys
import time
from pathlib import Path
from typing import List

# Add src directory to Python path for imports
project_root = Path(__file__).parent.parent
src_dir = project_root / "src"
if str(src_dir) not in sys.path:
    sys.path.insert(0, str(src_dir))

# Local application imports
from youtube_product_crew.async_crew_runner import run_crew_hybrid
from youtube_product_crew.crew_runner import run_crew_for_product
from youtube_product_crew.logging_config import get_logger

logger = get_logger(__name__)


async def benchmark_crew_execution(products: List[str]) -> None:
    """
    Compare sync vs async execution times for crew runs.

    Args:
        products: List of product names to benchmark with.
    """
    if not products:
        logger.warning("No products provided for benchmarking")
        return

    logger.info(f"Starting performance benchmark with {len(products)} products...")

    # Sync benchmark
    sync_times: List[float] = []
    for product in products:
        logger.info(f"Running sync benchmark for: {product}")
        start = time.time()
        try:
            run_crew_for_product(product)
            elapsed = time.time() - start
            sync_times.append(elapsed)
            logger.info(f"Sync execution for '{product}' completed in {elapsed:.2f}s")
        except Exception as e:
            logger.error(f"Sync execution failed for '{product}': {e}")
            # Continue with other products even if one fails

    # Async benchmark
    async_times: List[float] = []
    for product in products:
        logger.info(f"Running async benchmark for: {product}")
        start = time.time()
        try:
            await run_crew_hybrid(product)
            elapsed = time.time() - start
            async_times.append(elapsed)
            logger.info(f"Async execution for '{product}' completed in {elapsed:.2f}s")
        except Exception as e:
            logger.error(f"Async execution failed for '{product}': {e}")
            # Continue with other products even if one fails

    # Calculate and display results
    if sync_times and async_times:
        avg_sync = statistics.mean(sync_times)
        avg_async = statistics.mean(async_times)
        speedup = avg_sync / avg_async if avg_async > 0 else 0.0

        print("\n" + "=" * 60)
        print("PERFORMANCE BENCHMARK RESULTS")
        print("=" * 60)
        print(f"Products tested: {len(products)}")
        print(f"Successful sync runs: {len(sync_times)}")
        print(f"Successful async runs: {len(async_times)}")
        print()
        print(f"Average sync time: {avg_sync:.2f}s")
        print(f"Average async time: {avg_async:.2f}s")
        if speedup > 0:
            print(f"Speedup: {speedup:.2f}x")
            if speedup > 1.0:
                print(f"✅ Async is {speedup:.2f}x faster!")
            else:
                print(f"⚠️  Sync is {1/speedup:.2f}x faster (unexpected)")
        print("=" * 60)

        # Additional statistics
        if len(sync_times) > 1 and len(async_times) > 1:
            sync_std = statistics.stdev(sync_times)
            async_std = statistics.stdev(async_times)
            print(f"\nStandard Deviation:")
            print(f"  Sync: {sync_std:.2f}s")
            print(f"  Async: {async_std:.2f}s")
    else:
        logger.error("Benchmark failed: No successful runs to compare")
        if not sync_times:
            logger.error("No successful sync runs")
        if not async_times:
            logger.error("No successful async runs")


async def main() -> None:
    """Main entry point for the benchmark script."""
    # Example products for benchmarking
    # In a real scenario, these would be actual product names
    products = ["Product 1", "Product 2", "Product 3"]

    await benchmark_crew_execution(products)


if __name__ == "__main__":
    asyncio.run(main())

