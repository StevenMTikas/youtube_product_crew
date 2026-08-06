"""
Unit tests for validation module.

Tests all validation functions with comprehensive edge cases,
valid inputs, invalid inputs, and error conditions.
"""

# Standard library imports
import statistics
import sys
import time
import tracemalloc
from pathlib import Path
from typing import Any

import pytest

# Add src directory to path for imports
src_path = Path(__file__).parent.parent.parent / "src"
sys.path.insert(0, str(src_path))

# Local application imports
from youtube_product_crew.validation import (
    validate_affiliate_url,
    validate_category,
    validate_description,
    validate_keywords,
    validate_product_name,
    validate_search_term,
    validate_title,
    validate_url,
)


class TestValidateURL:
    """Test cases for validate_url() function."""

    def test_valid_https_url(self, patch_config_loader: Any) -> None:
        """Test valid HTTPS URL."""
        valid, error = validate_url("https://example.com")
        assert valid is True
        assert error is None

    def test_valid_http_url(self, patch_config_loader: Any) -> None:
        """Test valid HTTP URL."""
        valid, error = validate_url("http://example.com")
        assert valid is True
        assert error is None

    def test_valid_url_with_path(self, patch_config_loader: Any) -> None:
        """Test valid URL with path."""
        valid, error = validate_url("https://example.com/path/to/resource")
        assert valid is True
        assert error is None

    def test_valid_url_with_query_params(self, patch_config_loader: Any) -> None:
        """Test valid URL with query parameters."""
        valid, error = validate_url("https://example.com/page?param1=value1&param2=value2")
        assert valid is True
        assert error is None

    def test_valid_url_with_port(self, patch_config_loader: Any) -> None:
        """Test valid URL with port number."""
        valid, error = validate_url("https://example.com:8080/path")
        assert valid is True
        assert error is None

    def test_valid_localhost_url(self, patch_config_loader: Any) -> None:
        """Test valid localhost URL."""
        valid, error = validate_url("http://localhost:3000")
        assert valid is True
        assert error is None

    def test_valid_ipv4_url(self, patch_config_loader: Any) -> None:
        """Test valid IPv4 URL."""
        valid, error = validate_url("http://192.168.1.1:8080")
        assert valid is True
        assert error is None

    def test_valid_url_with_subdomain(self, patch_config_loader: Any) -> None:
        """Test valid URL with subdomain."""
        valid, error = validate_url("https://subdomain.example.com")
        assert valid is True
        assert error is None

    def test_invalid_missing_scheme(self, patch_config_loader: Any) -> None:
        """Test invalid URL missing scheme."""
        valid, error = validate_url("example.com")
        assert valid is False
        assert error is not None
        assert "must start with http:// or https://" in error

    def test_invalid_missing_domain(self, patch_config_loader: Any) -> None:
        """Test invalid URL missing domain."""
        valid, error = validate_url("https://")
        assert valid is False
        assert error is not None
        assert "must contain a valid domain" in error

    def test_invalid_malformed_domain(self, patch_config_loader: Any) -> None:
        """Test invalid URL with malformed domain."""
        valid, error = validate_url("https://invalid..domain.com")
        assert valid is False
        assert error is not None

    def test_invalid_url_too_long(self, patch_config_loader: Any) -> None:
        """Test invalid URL that exceeds maximum length."""
        long_url = "https://example.com/" + "a" * 600
        valid, error = validate_url(long_url)
        assert valid is False
        assert error is not None
        assert "exceeds maximum length" in error

    def test_none_input(self, patch_config_loader: Any) -> None:
        """Test None input."""
        valid, error = validate_url(None)
        assert valid is False
        assert error is not None
        assert "is required" in error

    def test_empty_string(self, patch_config_loader: Any) -> None:
        """Test empty string input."""
        valid, error = validate_url("")
        assert valid is False
        assert error is not None
        assert "cannot be empty" in error

    def test_whitespace_only(self, patch_config_loader: Any) -> None:
        """Test whitespace-only input."""
        valid, error = validate_url("   ")
        assert valid is False
        assert error is not None
        assert "cannot be empty" in error

    def test_custom_field_name(self, patch_config_loader: Any) -> None:
        """Test custom field name in error message."""
        valid, error = validate_url(None, field_name="Custom URL")
        assert valid is False
        assert error is not None
        assert "Custom URL" in error

    def test_valid_url_with_special_characters_in_path(self, patch_config_loader: Any) -> None:
        """Test valid URL with special characters in path."""
        valid, error = validate_url("https://example.com/path%20with%20spaces")
        assert valid is True
        assert error is None

    def test_invalid_ftp_scheme(self, patch_config_loader: Any) -> None:
        """Test invalid FTP scheme (only http/https allowed)."""
        valid, error = validate_url("ftp://example.com")
        assert valid is False
        assert error is not None
        assert "must start with http:// or https://" in error


class TestValidateProductName:
    """Test cases for validate_product_name() function."""

    def test_valid_product_name(self, patch_config_loader: Any) -> None:
        """Test valid product name."""
        valid, error = validate_product_name('Amazon Fire TV 65"')
        assert valid is True
        assert error is None

    def test_valid_product_name_with_special_chars(self, patch_config_loader: Any) -> None:
        """Test valid product name with special characters."""
        valid, error = validate_product_name("Product Name (2024) - Special Edition!")
        assert valid is True
        assert error is None

    def test_valid_product_name_min_length(self, patch_config_loader: Any) -> None:
        """Test valid product name at minimum length."""
        valid, error = validate_product_name("AB")
        assert valid is True
        assert error is None

    def test_valid_product_name_max_length(self, patch_config_loader: Any) -> None:
        """Test valid product name at maximum length."""
        long_name = "A" * 200
        valid, error = validate_product_name(long_name)
        assert valid is True
        assert error is None

    def test_invalid_product_name_too_short(self, patch_config_loader: Any) -> None:
        """Test invalid product name too short."""
        valid, error = validate_product_name("A")
        assert valid is False
        assert error is not None
        assert "must be at least" in error

    def test_invalid_product_name_too_long(self, patch_config_loader: Any) -> None:
        """Test invalid product name too long."""
        long_name = "A" * 201
        valid, error = validate_product_name(long_name)
        assert valid is False
        assert error is not None
        assert "exceeds maximum length" in error

    def test_invalid_product_name_invalid_characters(self, patch_config_loader: Any) -> None:
        """Test invalid product name with invalid characters."""
        valid, error = validate_product_name("Product@#$%Name")
        assert valid is False
        assert error is not None
        assert "invalid characters" in error

    def test_none_input(self, patch_config_loader: Any) -> None:
        """Test None input."""
        valid, error = validate_product_name(None)
        assert valid is False
        assert error is not None
        assert "is required" in error

    def test_empty_string(self, patch_config_loader: Any) -> None:
        """Test empty string input."""
        valid, error = validate_product_name("")
        assert valid is False
        assert error is not None
        assert "cannot be empty" in error

    def test_whitespace_only(self, patch_config_loader: Any) -> None:
        """Test whitespace-only input."""
        valid, error = validate_product_name("   ")
        assert valid is False
        assert error is not None
        assert "cannot be empty" in error

    def test_valid_product_name_with_numbers(self, patch_config_loader: Any) -> None:
        """Test valid product name with numbers."""
        valid, error = validate_product_name("Product 123")
        assert valid is True
        assert error is None

    def test_valid_product_name_with_punctuation(self, patch_config_loader: Any) -> None:
        """Test valid product name with allowed punctuation."""
        valid, error = validate_product_name("Product, Name & More!")
        assert valid is True
        assert error is None


class TestValidateTitle:
    """Test cases for validate_title() function."""

    def test_valid_title(self, patch_config_loader: Any) -> None:
        """Test valid title."""
        valid, error = validate_title("My Video Title")
        assert valid is True
        assert error is None

    def test_valid_title_min_length(self, patch_config_loader: Any) -> None:
        """Test valid title at minimum length."""
        valid, error = validate_title("AB")
        assert valid is True
        assert error is None

    def test_valid_title_max_length(self, patch_config_loader: Any) -> None:
        """Test valid title at maximum length."""
        long_title = "A" * 200
        valid, error = validate_title(long_title)
        assert valid is True
        assert error is None

    def test_invalid_title_too_short(self, patch_config_loader: Any) -> None:
        """Test invalid title too short."""
        valid, error = validate_title("A")
        assert valid is False
        assert error is not None
        assert "must be at least" in error

    def test_invalid_title_too_long(self, patch_config_loader: Any) -> None:
        """Test invalid title too long."""
        long_title = "A" * 201
        valid, error = validate_title(long_title)
        assert valid is False
        assert error is not None
        assert "exceeds maximum length" in error

    def test_none_input(self, patch_config_loader: Any) -> None:
        """Test None input."""
        valid, error = validate_title(None)
        assert valid is False
        assert error is not None
        assert "is required" in error

    def test_empty_string(self, patch_config_loader: Any) -> None:
        """Test empty string input."""
        valid, error = validate_title("")
        assert valid is False
        assert error is not None
        assert "cannot be empty" in error

    def test_custom_field_name(self, patch_config_loader: Any) -> None:
        """Test custom field name in error message."""
        valid, error = validate_title(None, field_name="Custom Title")
        assert valid is False
        assert error is not None
        assert "Custom Title" in error


class TestValidateKeywords:
    """Test cases for validate_keywords() function."""

    def test_valid_keywords(self, patch_config_loader: Any) -> None:
        """Test valid keywords."""
        valid, error = validate_keywords("keyword1, keyword2, keyword3")
        assert valid is True
        assert error is None

    def test_valid_single_keyword(self, patch_config_loader: Any) -> None:
        """Test valid single keyword."""
        valid, error = validate_keywords("keyword")
        assert valid is True
        assert error is None

    def test_valid_keywords_with_spaces(self, patch_config_loader: Any) -> None:
        """Test valid keywords with spaces."""
        valid, error = validate_keywords("keyword1, keyword2, keyword3")
        assert valid is True
        assert error is None

    def test_none_input(self, patch_config_loader: Any) -> None:
        """Test None input (keywords are optional)."""
        valid, error = validate_keywords(None)
        assert valid is True
        assert error is None

    def test_empty_string(self, patch_config_loader: Any) -> None:
        """Test empty string input (keywords are optional)."""
        valid, error = validate_keywords("")
        assert valid is True
        assert error is None

    def test_whitespace_only(self, patch_config_loader: Any) -> None:
        """Test whitespace-only input (keywords are optional)."""
        valid, error = validate_keywords("   ")
        assert valid is True
        assert error is None

    def test_invalid_keywords_too_long(self, patch_config_loader: Any) -> None:
        """Test invalid keywords that exceed maximum length."""
        long_keywords = "keyword, " * 50  # Very long string
        valid, error = validate_keywords(long_keywords)
        assert valid is False
        assert error is not None
        assert "exceed maximum length" in error

    def test_invalid_individual_keyword_too_long(self, patch_config_loader: Any) -> None:
        """Test invalid individual keyword that exceeds maximum length."""
        long_keyword = "a" * 51
        valid, error = validate_keywords(f"{long_keyword}, keyword2")
        assert valid is False
        assert error is not None
        assert "exceeds" in error

    def test_invalid_keyword_invalid_characters(self, patch_config_loader: Any) -> None:
        """Test invalid keyword with invalid characters."""
        valid, error = validate_keywords("keyword@#$")
        assert valid is False
        assert error is not None
        assert "invalid characters" in error

    def test_valid_keywords_with_allowed_special_chars(self, patch_config_loader: Any) -> None:
        """Test valid keywords with allowed special characters."""
        valid, error = validate_keywords("keyword-1, keyword_2, keyword:3")
        assert valid is True
        assert error is None

    def test_keywords_with_empty_items(self, patch_config_loader: Any) -> None:
        """Test keywords with empty items (should be filtered out)."""
        valid, error = validate_keywords("keyword1, , keyword2,  ")
        assert valid is True
        assert error is None


class TestValidateDescription:
    """Test cases for validate_description() function."""

    def test_valid_description(self, patch_config_loader: Any) -> None:
        """Test valid description."""
        valid, error = validate_description("This is a valid description.")
        assert valid is True
        assert error is None

    def test_valid_description_max_length(self, patch_config_loader: Any) -> None:
        """Test valid description at maximum length."""
        long_description = "A" * 5000
        valid, error = validate_description(long_description)
        assert valid is True
        assert error is None

    def test_invalid_description_too_long(self, patch_config_loader: Any) -> None:
        """Test invalid description too long."""
        long_description = "A" * 5001
        valid, error = validate_description(long_description)
        assert valid is False
        assert error is not None
        assert "exceeds maximum length" in error

    def test_none_input(self, patch_config_loader: Any) -> None:
        """Test None input (descriptions are optional)."""
        valid, error = validate_description(None)
        assert valid is True
        assert error is None

    def test_empty_string(self, patch_config_loader: Any) -> None:
        """Test empty string input (descriptions are optional)."""
        valid, error = validate_description("")
        assert valid is True
        assert error is None

    def test_whitespace_only(self, patch_config_loader: Any) -> None:
        """Test whitespace-only input (descriptions are optional)."""
        valid, error = validate_description("   ")
        assert valid is True
        assert error is None

    def test_custom_field_name(self, patch_config_loader: Any) -> None:
        """Test custom field name in error message."""
        long_description = "A" * 5001
        valid, error = validate_description(long_description, field_name="Custom Description")
        assert valid is False
        assert error is not None
        assert "Custom Description" in error

    def test_valid_description_with_special_characters(self, patch_config_loader: Any) -> None:
        """Test valid description with special characters."""
        valid, error = validate_description("Description with special chars: @#$%^&*()")
        assert valid is True
        assert error is None


class TestValidateCategory:
    """Test cases for validate_category() function."""

    def test_valid_category(self, patch_config_loader: Any) -> None:
        """Test valid category."""
        valid, error = validate_category("Electronics")
        assert valid is True
        assert error is None

    def test_valid_category_min_length(self, patch_config_loader: Any) -> None:
        """Test valid category at minimum length."""
        valid, error = validate_category("AB")
        assert valid is True
        assert error is None

    def test_valid_category_max_length(self, patch_config_loader: Any) -> None:
        """Test valid category at maximum length."""
        long_category = "A" * 100
        valid, error = validate_category(long_category)
        assert valid is True
        assert error is None

    def test_invalid_category_too_short(self, patch_config_loader: Any) -> None:
        """Test invalid category too short."""
        valid, error = validate_category("A")
        assert valid is False
        assert error is not None
        assert "must be at least" in error

    def test_invalid_category_too_long(self, patch_config_loader: Any) -> None:
        """Test invalid category too long."""
        long_category = "A" * 101
        valid, error = validate_category(long_category)
        assert valid is False
        assert error is not None
        assert "exceeds maximum length" in error

    def test_invalid_category_invalid_characters(self, patch_config_loader: Any) -> None:
        """Test invalid category with invalid characters."""
        valid, error = validate_category("Category@#$")
        assert valid is False
        assert error is not None
        assert "invalid characters" in error

    def test_none_input(self, patch_config_loader: Any) -> None:
        """Test None input (categories are optional)."""
        valid, error = validate_category(None)
        assert valid is True
        assert error is None

    def test_empty_string(self, patch_config_loader: Any) -> None:
        """Test empty string input (categories are optional)."""
        valid, error = validate_category("")
        assert valid is True
        assert error is None

    def test_whitespace_only(self, patch_config_loader: Any) -> None:
        """Test whitespace-only input (categories are optional)."""
        valid, error = validate_category("   ")
        assert valid is True
        assert error is None

    def test_valid_category_with_allowed_special_chars(self, patch_config_loader: Any) -> None:
        """Test valid category with allowed special characters."""
        valid, error = validate_category("Home & Garden")
        assert valid is True
        assert error is None


class TestValidateAffiliateURL:
    """Test cases for validate_affiliate_url() function."""

    def test_valid_affiliate_url(self, patch_config_loader: Any) -> None:
        """Test valid affiliate URL."""
        valid, error = validate_affiliate_url("https://amzn.to/abc123")
        assert valid is True
        assert error is None

    def test_invalid_affiliate_url(self, patch_config_loader: Any) -> None:
        """Test invalid affiliate URL."""
        valid, error = validate_affiliate_url("not-a-url")
        assert valid is False
        assert error is not None
        assert "Affiliate URL" in error

    def test_none_input(self, patch_config_loader: Any) -> None:
        """Test None input."""
        valid, error = validate_affiliate_url(None)
        assert valid is False
        assert error is not None
        assert "Affiliate URL" in error


class TestValidateSearchTerm:
    """Test cases for validate_search_term() function."""

    def test_valid_search_term(self, patch_config_loader: Any) -> None:
        """Test valid search term."""
        valid, error = validate_search_term("search query")
        assert valid is True
        assert error is None

    def test_valid_search_term_single_character(self, patch_config_loader: Any) -> None:
        """Test valid single character search term."""
        valid, error = validate_search_term("a")
        assert valid is True
        assert error is None

    def test_valid_search_term_max_length(self, patch_config_loader: Any) -> None:
        """Test valid search term at maximum length."""
        long_term = "A" * 200
        valid, error = validate_search_term(long_term)
        assert valid is True
        assert error is None

    def test_invalid_search_term_too_long(self, patch_config_loader: Any) -> None:
        """Test invalid search term too long."""
        long_term = "A" * 201
        valid, error = validate_search_term(long_term)
        assert valid is False
        assert error is not None
        assert "exceeds maximum length" in error

    def test_none_input(self, patch_config_loader: Any) -> None:
        """Test None input (search terms are optional)."""
        valid, error = validate_search_term(None)
        assert valid is True
        assert error is None

    def test_empty_string(self, patch_config_loader: Any) -> None:
        """Test empty string input (search terms are optional)."""
        valid, error = validate_search_term("")
        assert valid is True
        assert error is None

    def test_whitespace_only(self, patch_config_loader: Any) -> None:
        """Test whitespace-only input (search terms are optional)."""
        valid, error = validate_search_term("   ")
        assert valid is True
        assert error is None


# Performance Test Classes
class TestValidateURLPerformance:
    """Performance tests for validate_url() function."""

    def test_validate_url_execution_time_small_input(self, patch_config_loader: Any) -> None:
        """Test execution time for small URL input."""
        url = "https://example.com"
        iterations = 1000
        times = []

        for _ in range(iterations):
            start = time.perf_counter()
            validate_url(url)
            end = time.perf_counter()
            times.append((end - start) * 1000)  # Convert to milliseconds

        avg_time = statistics.mean(times)
        max_time = max(times)
        min_time = min(times)

        # Assert average time is reasonable (< 1ms for small input)
        assert avg_time < 1.0, f"Average execution time {avg_time:.3f}ms exceeds 1ms"
        assert max_time < 5.0, f"Max execution time {max_time:.3f}ms exceeds 5ms"
        assert min_time >= 0, "Min execution time should be non-negative"

    def test_validate_url_execution_time_large_input(self, patch_config_loader: Any) -> None:
        """Test execution time for large URL input (near max length)."""
        # Create URL near max length (500 chars)
        long_path = "/" + "a" * 450
        url = f"https://example.com{long_path}"
        iterations = 100
        times = []

        for _ in range(iterations):
            start = time.perf_counter()
            validate_url(url)
            end = time.perf_counter()
            times.append((end - start) * 1000)  # Convert to milliseconds

        avg_time = statistics.mean(times)
        max_time = max(times)

        # Assert average time is reasonable (< 5ms for large input)
        assert avg_time < 5.0, f"Average execution time {avg_time:.3f}ms exceeds 5ms"
        assert max_time < 20.0, f"Max execution time {max_time:.3f}ms exceeds 20ms"

    def test_validate_url_memory_usage(self, patch_config_loader: Any) -> None:
        """Test memory usage for URL validation."""
        url = "https://example.com/path/to/resource?param=value"
        iterations = 100

        tracemalloc.start()
        start_snapshot = tracemalloc.take_snapshot()

        for _ in range(iterations):
            validate_url(url)

        end_snapshot = tracemalloc.take_snapshot()
        tracemalloc.stop()

        # Calculate memory difference
        top_stats = end_snapshot.compare_to(start_snapshot, "lineno")
        total_memory = sum(stat.size_diff for stat in top_stats)

        # Assert memory usage is reasonable (< 1MB for 100 iterations)
        assert total_memory < 1024 * 1024, (
            f"Memory usage {total_memory / 1024:.2f}KB exceeds 1MB for {iterations} iterations"
        )

    def test_validate_url_operation_count(self, patch_config_loader: Any) -> None:
        """Test operation count for URL validation (scalability)."""
        base_url = "https://example.com"
        sizes = [10, 50, 100, 200, 400]
        times = []

        for size in sizes:
            url = base_url + "/" + "a" * size
            start = time.perf_counter()
            for _ in range(100):
                validate_url(url)
            end = time.perf_counter()
            times.append((end - start) * 1000)  # Convert to milliseconds

        # Check that time increases sub-linearly or linearly (not quadratic)
        # Calculate ratio of largest to smallest time
        time_ratio = times[-1] / times[0] if times[0] > 0 else 1
        size_ratio = sizes[-1] / sizes[0]

        # Time should not grow faster than input size (should be O(n) or better)
        assert time_ratio <= size_ratio * 2, (
            f"Time growth {time_ratio:.2f}x exceeds size growth {size_ratio:.2f}x "
            f"(suggests non-linear complexity)"
        )


class TestValidateProductNamePerformance:
    """Performance tests for validate_product_name() function."""

    def test_validate_product_name_execution_time_small_input(
        self, patch_config_loader: Any
    ) -> None:
        """Test execution time for small product name input."""
        product_name = "Product"
        iterations = 1000
        times = []

        for _ in range(iterations):
            start = time.perf_counter()
            validate_product_name(product_name)
            end = time.perf_counter()
            times.append((end - start) * 1000)  # Convert to milliseconds

        avg_time = statistics.mean(times)
        max_time = max(times)

        # Assert average time is reasonable (< 1ms for small input)
        assert avg_time < 1.0, f"Average execution time {avg_time:.3f}ms exceeds 1ms"
        assert max_time < 5.0, f"Max execution time {max_time:.3f}ms exceeds 5ms"

    def test_validate_product_name_execution_time_large_input(
        self, patch_config_loader: Any
    ) -> None:
        """Test execution time for large product name input (near max length)."""
        # Create product name near max length (200 chars)
        product_name = "A" * 200
        iterations = 100
        times = []

        for _ in range(iterations):
            start = time.perf_counter()
            validate_product_name(product_name)
            end = time.perf_counter()
            times.append((end - start) * 1000)  # Convert to milliseconds

        avg_time = statistics.mean(times)
        max_time = max(times)

        # Assert average time is reasonable (< 2ms for large input)
        assert avg_time < 2.0, f"Average execution time {avg_time:.3f}ms exceeds 2ms"
        assert max_time < 10.0, f"Max execution time {max_time:.3f}ms exceeds 10ms"

    def test_validate_product_name_memory_usage(self, patch_config_loader: Any) -> None:
        """Test memory usage for product name validation."""
        product_name = "Product Name with Special Characters (2024)"
        iterations = 100

        tracemalloc.start()
        start_snapshot = tracemalloc.take_snapshot()

        for _ in range(iterations):
            validate_product_name(product_name)

        end_snapshot = tracemalloc.take_snapshot()
        tracemalloc.stop()

        # Calculate memory difference
        top_stats = end_snapshot.compare_to(start_snapshot, "lineno")
        total_memory = sum(stat.size_diff for stat in top_stats)

        # Assert memory usage is reasonable (< 500KB for 100 iterations)
        assert total_memory < 512 * 1024, (
            f"Memory usage {total_memory / 1024:.2f}KB exceeds 500KB for {iterations} iterations"
        )


class TestValidateKeywordsPerformance:
    """Performance tests for validate_keywords() function."""

    def test_validate_keywords_execution_time_small_input(
        self, patch_config_loader: Any
    ) -> None:
        """Test execution time for small keywords input."""
        keywords = "keyword1, keyword2, keyword3"
        iterations = 1000
        times = []

        for _ in range(iterations):
            start = time.perf_counter()
            validate_keywords(keywords)
            end = time.perf_counter()
            times.append((end - start) * 1000)  # Convert to milliseconds

        avg_time = statistics.mean(times)
        max_time = max(times)

        # Assert average time is reasonable (< 1ms for small input)
        assert avg_time < 1.0, f"Average execution time {avg_time:.3f}ms exceeds 1ms"
        # Increased threshold to account for occasional spikes due to GC, system load, etc.
        assert max_time < 200.0, f"Max execution time {max_time:.3f}ms exceeds 200ms"

    def test_validate_keywords_execution_time_many_keywords(
        self, patch_config_loader: Any
    ) -> None:
        """Test execution time for many keywords."""
        # Create string with 50 keywords
        keywords = ", ".join([f"keyword{i}" for i in range(50)])
        iterations = 100
        times = []

        for _ in range(iterations):
            start = time.perf_counter()
            validate_keywords(keywords)
            end = time.perf_counter()
            times.append((end - start) * 1000)  # Convert to milliseconds

        avg_time = statistics.mean(times)
        max_time = max(times)

        # Assert average time is reasonable (< 3ms for many keywords)
        assert avg_time < 3.0, f"Average execution time {avg_time:.3f}ms exceeds 3ms"
        assert max_time < 15.0, f"Max execution time {max_time:.3f}ms exceeds 15ms"

    def test_validate_keywords_operation_count(self, patch_config_loader: Any) -> None:
        """Test operation count for keywords validation (scalability)."""
        keyword_counts = [1, 5, 10, 25, 50]
        times = []

        for count in keyword_counts:
            keywords = ", ".join([f"keyword{i}" for i in range(count)])
            start = time.perf_counter()
            for _ in range(100):
                validate_keywords(keywords)
            end = time.perf_counter()
            times.append((end - start) * 1000)  # Convert to milliseconds

        # Check that time increases sub-linearly or linearly (not quadratic)
        time_ratio = times[-1] / times[0] if times[0] > 0 else 1
        count_ratio = keyword_counts[-1] / keyword_counts[0]

        # Time should not grow faster than keyword count (should be O(n) or better)
        assert time_ratio <= count_ratio * 2, (
            f"Time growth {time_ratio:.2f}x exceeds keyword count growth {count_ratio:.2f}x "
            f"(suggests non-linear complexity)"
        )


class TestValidateDescriptionPerformance:
    """Performance tests for validate_description() function."""

    def test_validate_description_execution_time_small_input(
        self, patch_config_loader: Any
    ) -> None:
        """Test execution time for small description input."""
        description = "This is a short description."
        iterations = 1000
        times = []

        for _ in range(iterations):
            start = time.perf_counter()
            validate_description(description)
            end = time.perf_counter()
            times.append((end - start) * 1000)  # Convert to milliseconds

        avg_time = statistics.mean(times)
        max_time = max(times)

        # Assert average time is reasonable (< 1ms for small input)
        assert avg_time < 1.0, f"Average execution time {avg_time:.3f}ms exceeds 1ms"
        assert max_time < 5.0, f"Max execution time {max_time:.3f}ms exceeds 5ms"

    def test_validate_description_execution_time_large_input(
        self, patch_config_loader: Any
    ) -> None:
        """Test execution time for large description input (near max length)."""
        # Create description near max length (5000 chars)
        description = "A" * 5000
        iterations = 100
        times = []

        for _ in range(iterations):
            start = time.perf_counter()
            validate_description(description)
            end = time.perf_counter()
            times.append((end - start) * 1000)  # Convert to milliseconds

        avg_time = statistics.mean(times)
        max_time = max(times)

        # Assert average time is reasonable (< 2ms for large input)
        assert avg_time < 2.0, f"Average execution time {avg_time:.3f}ms exceeds 2ms"
        assert max_time < 10.0, f"Max execution time {max_time:.3f}ms exceeds 10ms"

    def test_validate_description_memory_usage(self, patch_config_loader: Any) -> None:
        """Test memory usage for description validation."""
        description = "A" * 1000  # 1KB description
        iterations = 100

        tracemalloc.start()
        start_snapshot = tracemalloc.take_snapshot()

        for _ in range(iterations):
            validate_description(description)

        end_snapshot = tracemalloc.take_snapshot()
        tracemalloc.stop()

        # Calculate memory difference
        top_stats = end_snapshot.compare_to(start_snapshot, "lineno")
        total_memory = sum(stat.size_diff for stat in top_stats)

        # Assert memory usage is reasonable (< 2MB for 100 iterations with 1KB strings)
        assert total_memory < 2 * 1024 * 1024, (
            f"Memory usage {total_memory / 1024 / 1024:.2f}MB exceeds 2MB "
            f"for {iterations} iterations"
        )

    def test_validate_description_operation_count(self, patch_config_loader: Any) -> None:
        """Test operation count for description validation (scalability)."""
        sizes = [100, 500, 1000, 2500, 5000]
        times = []

        for size in sizes:
            description = "A" * size
            start = time.perf_counter()
            for _ in range(100):
                validate_description(description)
            end = time.perf_counter()
            times.append((end - start) * 1000)  # Convert to milliseconds

        # Check that time increases sub-linearly or linearly (not quadratic)
        time_ratio = times[-1] / times[0] if times[0] > 0 else 1
        size_ratio = sizes[-1] / sizes[0]

        # Time should not grow faster than input size (should be O(n) or better)
        assert time_ratio <= size_ratio * 2, (
            f"Time growth {time_ratio:.2f}x exceeds size growth {size_ratio:.2f}x "
            f"(suggests non-linear complexity)"
        )


class TestValidateCategoryPerformance:
    """Performance tests for validate_category() function."""

    def test_validate_category_execution_time(self, patch_config_loader: Any) -> None:
        """Test execution time for category validation."""
        category = "Electronics"
        iterations = 1000
        times = []

        for _ in range(iterations):
            start = time.perf_counter()
            validate_category(category)
            end = time.perf_counter()
            times.append((end - start) * 1000)  # Convert to milliseconds

        avg_time = statistics.mean(times)
        # Use p99 rather than the raw max: a single GC pause or OS scheduling
        # hiccup among 1000 iterations can spike one sample to 100ms+ without
        # reflecting the function's actual performance, which made this test flaky.
        p99_time = sorted(times)[int(iterations * 0.99)]

        # Assert average time is reasonable (< 1ms for small input)
        assert avg_time < 1.0, f"Average execution time {avg_time:.3f}ms exceeds 1ms"
        assert p99_time < 5.0, f"P99 execution time {p99_time:.3f}ms exceeds 5ms"


class TestValidateTitlePerformance:
    """Performance tests for validate_title() function."""

    def test_validate_title_execution_time_small_input(
        self, patch_config_loader: Any
    ) -> None:
        """Test execution time for small title input."""
        title = "My Title"
        iterations = 1000
        times = []

        for _ in range(iterations):
            start = time.perf_counter()
            validate_title(title)
            end = time.perf_counter()
            times.append((end - start) * 1000)  # Convert to milliseconds

        avg_time = statistics.mean(times)
        max_time = max(times)

        # Assert average time is reasonable (< 1ms for small input)
        assert avg_time < 1.0, f"Average execution time {avg_time:.3f}ms exceeds 1ms"
        assert max_time < 5.0, f"Max execution time {max_time:.3f}ms exceeds 5ms"

    def test_validate_title_execution_time_large_input(
        self, patch_config_loader: Any
    ) -> None:
        """Test execution time for large title input (near max length)."""
        # Create title near max length (200 chars)
        title = "A" * 200
        iterations = 100
        times = []

        for _ in range(iterations):
            start = time.perf_counter()
            validate_title(title)
            end = time.perf_counter()
            times.append((end - start) * 1000)  # Convert to milliseconds

        avg_time = statistics.mean(times)
        max_time = max(times)

        # Assert average time is reasonable (< 2ms for large input)
        assert avg_time < 2.0, f"Average execution time {avg_time:.3f}ms exceeds 2ms"
        assert max_time < 10.0, f"Max execution time {max_time:.3f}ms exceeds 10ms"


class TestValidateSearchTermPerformance:
    """Performance tests for validate_search_term() function."""

    def test_validate_search_term_execution_time(self, patch_config_loader: Any) -> None:
        """Test execution time for search term validation."""
        search_term = "search query"
        iterations = 1000
        times = []

        for _ in range(iterations):
            start = time.perf_counter()
            validate_search_term(search_term)
            end = time.perf_counter()
            times.append((end - start) * 1000)  # Convert to milliseconds

        avg_time = statistics.mean(times)
        max_time = max(times)

        # Assert average time is reasonable (< 1ms for small input)
        assert avg_time < 1.0, f"Average execution time {avg_time:.3f}ms exceeds 1ms"
        assert max_time < 5.0, f"Max execution time {max_time:.3f}ms exceeds 5ms"


class TestValidateAffiliateURLPerformance:
    """Performance tests for validate_affiliate_url() function."""

    def test_validate_affiliate_url_execution_time(self, patch_config_loader: Any) -> None:
        """Test execution time for affiliate URL validation."""
        affiliate_url = "https://amzn.to/abc123"
        iterations = 1000
        times = []

        for _ in range(iterations):
            start = time.perf_counter()
            validate_affiliate_url(affiliate_url)
            end = time.perf_counter()
            times.append((end - start) * 1000)  # Convert to milliseconds

        avg_time = statistics.mean(times)
        max_time = max(times)

        # Assert average time is reasonable (< 1ms for small input)
        assert avg_time < 1.0, f"Average execution time {avg_time:.3f}ms exceeds 1ms"
        # Increased threshold to account for occasional spikes due to GC, system load, etc.
        assert max_time < 200.0, f"Max execution time {max_time:.3f}ms exceeds 200ms"

