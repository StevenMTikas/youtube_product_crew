"""
Unit tests for logging_config module.

Tests logging configuration with comprehensive edge cases, performance metrics,
and validation tests.
"""

# Standard library imports
import logging
import sys
import tempfile
import time
from pathlib import Path
from unittest.mock import patch

import pytest

# Add src directory to path for imports
src_path = Path(__file__).parent.parent.parent / "src"
sys.path.insert(0, str(src_path))

# Local application imports
from youtube_product_crew import logging_config


class TestSetupLogging:
    """Test cases for setup_logging() function."""

    def test_setup_logging_default(self) -> None:
        """Test setup_logging with default parameters."""
        logger = logging_config.setup_logging()
        assert isinstance(logger, logging.Logger)
        assert logger.name == "youtube_product_crew"
        assert logger.level == logging.INFO

    def test_setup_logging_debug_level(self) -> None:
        """Test setup_logging with DEBUG level."""
        logger = logging_config.setup_logging(log_level="DEBUG")
        assert logger.level == logging.DEBUG

    def test_setup_logging_warning_level(self) -> None:
        """Test setup_logging with WARNING level."""
        logger = logging_config.setup_logging(log_level="WARNING")
        assert logger.level == logging.WARNING

    def test_setup_logging_error_level(self) -> None:
        """Test setup_logging with ERROR level."""
        logger = logging_config.setup_logging(log_level="ERROR")
        assert logger.level == logging.ERROR

    def test_setup_logging_critical_level(self) -> None:
        """Test setup_logging with CRITICAL level."""
        logger = logging_config.setup_logging(log_level="CRITICAL")
        assert logger.level == logging.CRITICAL

    def test_setup_logging_invalid_level(self) -> None:
        """Test setup_logging with invalid level defaults to INFO."""
        logger = logging_config.setup_logging(log_level="INVALID")
        assert logger.level == logging.INFO  # Defaults to INFO

    def test_setup_logging_lowercase_level(self) -> None:
        """Test setup_logging with lowercase level."""
        logger = logging_config.setup_logging(log_level="debug")
        assert logger.level == logging.DEBUG

    def test_setup_logging_with_file(self) -> None:
        """Test setup_logging with log file."""
        with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".log") as tmp:
            log_file = tmp.name
        try:
            logger = logging_config.setup_logging(log_file=log_file)
            assert isinstance(logger, logging.Logger)
            # Check that file handler was added
            assert len(logger.handlers) >= 1
        finally:
            # Close all handlers before deleting the file
            for handler in logger.handlers:
                handler.close()
            Path(log_file).unlink(missing_ok=True)

    def test_setup_logging_with_custom_format(self) -> None:
        """Test setup_logging with custom format."""
        custom_format = "%(levelname)s - %(message)s"
        logger = logging_config.setup_logging(log_format=custom_format)
        assert isinstance(logger, logging.Logger)
        # Verify format is used
        handler = logger.handlers[0]
        assert handler.formatter._fmt == custom_format

    def test_setup_logging_creates_directory(self) -> None:
        """Test setup_logging creates log directory if needed."""
        with tempfile.TemporaryDirectory() as tmpdir:
            log_file = str(Path(tmpdir) / "subdir" / "test.log")
            logger = logging_config.setup_logging(log_file=log_file)
            assert Path(log_file).parent.exists()
            # Close all handlers before cleanup
            for handler in logger.handlers:
                handler.close()

    def test_setup_logging_performance(self) -> None:
        """Test performance of setup_logging."""
        start_time = time.time()
        for _ in range(100):
            _ = logging_config.setup_logging()
        elapsed = time.time() - start_time
        assert elapsed < 2.0  # Should complete in under 2 seconds

    def test_setup_logging_handlers_cleared(self) -> None:
        """Test that setup_logging clears existing handlers."""
        logger1 = logging_config.setup_logging()
        initial_count = len(logger1.handlers)
        logger2 = logging_config.setup_logging()
        # Should have same number of handlers (not doubled)
        assert len(logger2.handlers) == initial_count

    def test_setup_logging_no_propagation(self) -> None:
        """Test that setup_logging prevents propagation."""
        logger = logging_config.setup_logging()
        assert logger.propagate is False


class TestGetLogger:
    """Test cases for get_logger() function."""

    def test_get_logger_without_name(self) -> None:
        """Test get_logger without name returns root logger."""
        logger = logging_config.get_logger()
        assert isinstance(logger, logging.Logger)
        assert logger.name == "youtube_product_crew"

    def test_get_logger_with_name(self) -> None:
        """Test get_logger with name returns module logger."""
        logger = logging_config.get_logger("test_module")
        assert isinstance(logger, logging.Logger)
        assert logger.name == "youtube_product_crew.test_module"

    def test_get_logger_with_nested_name(self) -> None:
        """Test get_logger with nested module name."""
        logger = logging_config.get_logger("module.submodule")
        assert logger.name == "youtube_product_crew.module.submodule"

    def test_get_logger_consistency(self) -> None:
        """Test that get_logger returns same logger for same name."""
        logger1 = logging_config.get_logger("test")
        logger2 = logging_config.get_logger("test")
        assert logger1 is logger2

    def test_get_logger_different_names(self) -> None:
        """Test that get_logger returns different loggers for different names."""
        logger1 = logging_config.get_logger("module1")
        logger2 = logging_config.get_logger("module2")
        assert logger1 is not logger2
        assert logger1.name != logger2.name

    def test_get_logger_performance(self) -> None:
        """Test performance of get_logger."""
        start_time = time.time()
        for _ in range(10000):
            _ = logging_config.get_logger("test_module")
        elapsed = time.time() - start_time
        assert elapsed < 1.0  # Should complete in under 1 second

    def test_get_logger_with_empty_string(self) -> None:
        """Test get_logger with empty string."""
        logger = logging_config.get_logger("")
        # Empty string is falsy, so it returns root logger
        assert logger.name == "youtube_product_crew"


class TestLoggingEdgeCases:
    """Edge case tests for logging configuration."""

    def test_setup_logging_with_nonexistent_directory(self) -> None:
        """Test setup_logging handles nonexistent directory."""
        # Use a path that doesn't exist but can be created
        with tempfile.TemporaryDirectory() as tmpdir:
            log_file = str(Path(tmpdir) / "newdir" / "test.log")
            logger = logging_config.setup_logging(log_file=log_file)
            assert isinstance(logger, logging.Logger)
            assert Path(log_file).parent.exists()
            # Close all handlers before cleanup
            for handler in logger.handlers:
                handler.close()

    def test_setup_logging_with_very_long_path(self) -> None:
        """Test setup_logging with very long file path."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create a very long path
            long_path = Path(tmpdir) / ("a" * 200) / "test.log"
            logger = logging_config.setup_logging(log_file=str(long_path))
            assert isinstance(logger, logging.Logger)
            # Close all handlers before cleanup
            for handler in logger.handlers:
                handler.close()

    def test_setup_logging_multiple_calls(self) -> None:
        """Test setup_logging can be called multiple times."""
        logger1 = logging_config.setup_logging()
        logger2 = logging_config.setup_logging()
        assert isinstance(logger1, logging.Logger)
        assert isinstance(logger2, logging.Logger)

    def test_get_logger_with_special_characters(self) -> None:
        """Test get_logger with special characters in name."""
        logger = logging_config.get_logger("module-name_123")
        assert isinstance(logger, logging.Logger)
        assert "module-name_123" in logger.name

    def test_setup_logging_with_unicode_in_format(self) -> None:
        """Test setup_logging with unicode in format string."""
        unicode_format = "%(asctime)s - %(name)s - %(levelname)s - %(message)s 🎬"
        logger = logging_config.setup_logging(log_format=unicode_format)
        assert isinstance(logger, logging.Logger)

