# Performance Benchmarks

This directory contains a performance benchmarking script for comparing synchronous and asynchronous execution methods.

## async_performance.py

Benchmarks the performance difference between synchronous (`run_crew_for_product`) and asynchronous (`run_crew_hybrid`) crew execution.

### Usage

Run the benchmark script directly:

```bash
python benchmarks/async_performance.py
```

Or import and use programmatically:

```python
import asyncio
from benchmarks.async_performance import benchmark_crew_execution

products = ["Product 1", "Product 2", "Product 3"]
asyncio.run(benchmark_crew_execution(products))
```

### Output

The benchmark will output:
- Average execution times for sync and async methods
- Speedup factor (how many times faster async is)
- Standard deviation for multiple runs
- Success/failure counts for each method

### Notes

- The benchmark runs each product sequentially for both sync and async methods
- Failed runs are logged but don't stop the benchmark
- At least one successful run of each method is required for comparison
- Real product names should be used for accurate benchmarking results

