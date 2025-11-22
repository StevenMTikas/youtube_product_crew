"""
Unit tests for progress_tracker module.

Tests progress tracking functionality with comprehensive edge cases, performance metrics,
and validation tests. Mocks callback functions.
"""

# Standard library imports
import sys
import time
from pathlib import Path
from typing import Any, Callable
from unittest.mock import MagicMock, call

import pytest

# Add src directory to path for imports
src_path = Path(__file__).parent.parent.parent / "src"
sys.path.insert(0, str(src_path))

# Local application imports
from youtube_product_crew import progress_tracker


class TestProgressTrackerInit:
    """Test cases for ProgressTracker initialization."""

    def test_init_with_defaults(self) -> None:
        """Test initialization with default values."""
        tracker = progress_tracker.ProgressTracker()
        assert tracker.total_tasks == 11
        assert tracker.current_task == 0
        assert tracker.progress_callback is None

    def test_init_with_custom_total_tasks(self) -> None:
        """Test initialization with custom total tasks."""
        tracker = progress_tracker.ProgressTracker(total_tasks=20)
        assert tracker.total_tasks == 20
        assert tracker.current_task == 0

    def test_init_with_callback(self) -> None:
        """Test initialization with progress callback."""
        callback = MagicMock()
        tracker = progress_tracker.ProgressTracker(progress_callback=callback)
        assert tracker.progress_callback == callback

    def test_init_with_zero_tasks(self) -> None:
        """Test initialization with zero tasks."""
        tracker = progress_tracker.ProgressTracker(total_tasks=0)
        assert tracker.total_tasks == 0
        assert tracker.current_task == 0


class TestProgressTrackerStart:
    """Test cases for start() method."""

    def test_start_without_callback(self) -> None:
        """Test start without callback."""
        tracker = progress_tracker.ProgressTracker()
        tracker.start("Starting...")
        assert tracker.current_task == 0

    def test_start_with_callback(self) -> None:
        """Test start with callback."""
        callback = MagicMock()
        tracker = progress_tracker.ProgressTracker(progress_callback=callback)
        tracker.start("Starting...")
        callback.assert_called_once_with(0, 11, "Starting...")
        assert tracker.current_task == 0

    def test_start_with_default_message(self) -> None:
        """Test start with default message."""
        callback = MagicMock()
        tracker = progress_tracker.ProgressTracker(progress_callback=callback)
        tracker.start()
        callback.assert_called_once_with(0, 11, "Starting crew execution...")

    def test_start_callback_exception(self) -> None:
        """Test that start continues even if callback raises exception."""
        callback = MagicMock(side_effect=Exception("Callback error"))
        tracker = progress_tracker.ProgressTracker(progress_callback=callback)
        tracker.start("Starting...")
        assert tracker.current_task == 0


class TestProgressTrackerUpdate:
    """Test cases for update() method."""

    def test_update_without_callback(self) -> None:
        """Test update without callback."""
        tracker = progress_tracker.ProgressTracker()
        tracker.update()
        assert tracker.current_task == 1

    def test_update_with_default_task_name(self) -> None:
        """Test update with default task name."""
        callback = MagicMock()
        tracker = progress_tracker.ProgressTracker(progress_callback=callback)
        tracker.update()
        assert tracker.current_task == 1
        callback.assert_called_once()
        call_args = callback.call_args[0]
        assert call_args[0] == 1
        assert call_args[1] == 11
        assert "OpenAI Research" in call_args[2]

    def test_update_with_custom_task_name(self) -> None:
        """Test update with custom task name."""
        callback = MagicMock()
        tracker = progress_tracker.ProgressTracker(progress_callback=callback)
        tracker.update(task_name="Custom Task")
        assert tracker.current_task == 1
        callback.assert_called_once_with(1, 11, "Processing: Custom Task")

    def test_update_with_custom_message(self) -> None:
        """Test update with custom message."""
        callback = MagicMock()
        tracker = progress_tracker.ProgressTracker(progress_callback=callback)
        tracker.update(message="Custom message")
        assert tracker.current_task == 1
        callback.assert_called_once_with(1, 11, "Custom message")

    def test_update_multiple_times(self) -> None:
        """Test updating multiple times."""
        callback = MagicMock()
        tracker = progress_tracker.ProgressTracker(progress_callback=callback)
        tracker.update()
        tracker.update()
        tracker.update()
        assert tracker.current_task == 3
        assert callback.call_count == 3

    def test_update_exceeds_total_tasks(self) -> None:
        """Test update when current task exceeds total tasks."""
        tracker = progress_tracker.ProgressTracker(total_tasks=2)
        tracker.update()
        tracker.update()
        tracker.update()  # This should not increment beyond total
        assert tracker.current_task == 2

    def test_update_callback_type_error(self) -> None:
        """Test that update continues even if callback raises TypeError."""
        callback = MagicMock(side_effect=TypeError("Signature mismatch"))
        tracker = progress_tracker.ProgressTracker(progress_callback=callback)
        tracker.update()
        assert tracker.current_task == 1

    def test_update_callback_exception(self) -> None:
        """Test that update continues even if callback raises exception."""
        callback = MagicMock(side_effect=Exception("Callback error"))
        tracker = progress_tracker.ProgressTracker(progress_callback=callback)
        tracker.update()
        assert tracker.current_task == 1

    def test_update_beyond_task_names_list(self) -> None:
        """Test update beyond predefined task names."""
        callback = MagicMock()
        tracker = progress_tracker.ProgressTracker(total_tasks=20, progress_callback=callback)
        for _ in range(15):
            tracker.update()
        assert tracker.current_task == 15
        call_args = callback.call_args[0]
        assert "Task 15/20" in call_args[2]


class TestProgressTrackerSetProgress:
    """Test cases for set_progress() method."""

    def test_set_progress_valid_range(self) -> None:
        """Test setting progress within valid range."""
        callback = MagicMock()
        tracker = progress_tracker.ProgressTracker(progress_callback=callback)
        tracker.set_progress(5)
        assert tracker.current_task == 5
        callback.assert_called_once()
        call_args = callback.call_args[0]
        assert call_args[0] == 5
        assert call_args[1] == 11

    def test_set_progress_below_range(self) -> None:
        """Test setting progress below valid range."""
        tracker = progress_tracker.ProgressTracker()
        tracker.set_progress(0)
        assert tracker.current_task == 0

    def test_set_progress_above_range(self) -> None:
        """Test setting progress above valid range."""
        tracker = progress_tracker.ProgressTracker(total_tasks=10)
        tracker.set_progress(15)
        assert tracker.current_task == 10  # Should cap at total_tasks

    def test_set_progress_with_custom_message(self) -> None:
        """Test setting progress with custom message."""
        callback = MagicMock()
        tracker = progress_tracker.ProgressTracker(progress_callback=callback)
        tracker.set_progress(3, message="Custom progress")
        callback.assert_called_once_with(3, 11, "Custom progress")

    def test_set_progress_with_default_message(self) -> None:
        """Test setting progress with default message."""
        callback = MagicMock()
        tracker = progress_tracker.ProgressTracker(progress_callback=callback)
        tracker.set_progress(2)
        call_args = callback.call_args[0]
        assert "DeepSeek Research" in call_args[2]

    def test_set_progress_callback_type_error(self) -> None:
        """Test that set_progress continues even if callback raises TypeError."""
        callback = MagicMock(side_effect=TypeError("Signature mismatch"))
        tracker = progress_tracker.ProgressTracker(progress_callback=callback)
        tracker.set_progress(5)
        assert tracker.current_task == 5

    def test_set_progress_callback_exception(self) -> None:
        """Test that set_progress continues even if callback raises exception."""
        callback = MagicMock(side_effect=Exception("Callback error"))
        tracker = progress_tracker.ProgressTracker(progress_callback=callback)
        tracker.set_progress(5)
        assert tracker.current_task == 5


class TestProgressTrackerComplete:
    """Test cases for complete() method."""

    def test_complete_without_callback(self) -> None:
        """Test complete without callback."""
        tracker = progress_tracker.ProgressTracker()
        tracker.complete()
        assert tracker.current_task == 0  # Not changed by complete

    def test_complete_with_callback(self) -> None:
        """Test complete with callback."""
        callback = MagicMock()
        tracker = progress_tracker.ProgressTracker(progress_callback=callback)
        tracker.complete("Done!")
        callback.assert_called_once_with(11, 11, "Done!")

    def test_complete_with_default_message(self) -> None:
        """Test complete with default message."""
        callback = MagicMock()
        tracker = progress_tracker.ProgressTracker(progress_callback=callback)
        tracker.complete()
        callback.assert_called_once_with(11, 11, "Crew execution completed!")

    def test_complete_callback_type_error(self) -> None:
        """Test that complete continues even if callback raises TypeError."""
        callback = MagicMock(side_effect=TypeError("Signature mismatch"))
        tracker = progress_tracker.ProgressTracker(progress_callback=callback)
        tracker.complete()
        # Should not raise exception

    def test_complete_callback_exception(self) -> None:
        """Test that complete continues even if callback raises exception."""
        callback = MagicMock(side_effect=Exception("Callback error"))
        tracker = progress_tracker.ProgressTracker(progress_callback=callback)
        tracker.complete()
        # Should not raise exception


class TestProgressTrackerGetPercentage:
    """Test cases for get_percentage() method."""

    def test_get_percentage_zero_tasks(self) -> None:
        """Test getting percentage with zero tasks."""
        tracker = progress_tracker.ProgressTracker(total_tasks=0)
        assert tracker.get_percentage() == 0.0

    def test_get_percentage_initial(self) -> None:
        """Test getting percentage at start."""
        tracker = progress_tracker.ProgressTracker()
        assert tracker.get_percentage() == 0.0

    def test_get_percentage_midway(self) -> None:
        """Test getting percentage midway through."""
        tracker = progress_tracker.ProgressTracker(total_tasks=10)
        tracker.set_progress(5)
        assert tracker.get_percentage() == 50.0

    def test_get_percentage_complete(self) -> None:
        """Test getting percentage when complete."""
        tracker = progress_tracker.ProgressTracker(total_tasks=10)
        tracker.set_progress(10)
        assert tracker.get_percentage() == 100.0

    def test_get_percentage_partial(self) -> None:
        """Test getting percentage for partial progress."""
        tracker = progress_tracker.ProgressTracker(total_tasks=11)
        tracker.set_progress(3)
        expected = (3 / 11) * 100.0
        assert abs(tracker.get_percentage() - expected) < 0.01


class TestProgressTrackerEdgeCases:
    """Test cases for edge cases and boundary conditions."""

    def test_full_progress_cycle(self) -> None:
        """Test complete progress cycle from start to finish."""
        callback = MagicMock()
        tracker = progress_tracker.ProgressTracker(total_tasks=5, progress_callback=callback)
        tracker.start()
        for i in range(5):
            tracker.update()
        tracker.complete()

        assert tracker.current_task == 5
        assert tracker.get_percentage() == 100.0
        assert callback.call_count == 7  # start + 5 updates + complete

    def test_progress_with_very_large_total_tasks(self) -> None:
        """Test progress tracking with very large number of tasks."""
        tracker = progress_tracker.ProgressTracker(total_tasks=1000)
        tracker.set_progress(500)
        assert tracker.get_percentage() == 50.0

    def test_progress_with_single_task(self) -> None:
        """Test progress tracking with single task."""
        callback = MagicMock()
        tracker = progress_tracker.ProgressTracker(total_tasks=1, progress_callback=callback)
        tracker.start()
        tracker.update()
        tracker.complete()

        assert tracker.current_task == 1
        assert tracker.get_percentage() == 100.0

    def test_update_with_none_task_name(self) -> None:
        """Test update with None task name."""
        callback = MagicMock()
        tracker = progress_tracker.ProgressTracker(total_tasks=20, progress_callback=callback)
        tracker.update(task_name=None)
        # Should use default task name or fallback
        call_args = callback.call_args[0]
        assert call_args[0] == 1

    def test_update_with_none_message(self) -> None:
        """Test update with None message."""
        callback = MagicMock()
        tracker = progress_tracker.ProgressTracker(progress_callback=callback)
        tracker.update(message=None)
        call_args = callback.call_args[0]
        assert call_args[2] is not None

    def test_set_progress_with_none_message(self) -> None:
        """Test set_progress with None message."""
        callback = MagicMock()
        tracker = progress_tracker.ProgressTracker(progress_callback=callback)
        tracker.set_progress(5, message=None)
        call_args = callback.call_args[0]
        assert call_args[2] is not None


class TestProgressTrackerPerformance:
    """Test cases for performance metrics."""

    def test_update_performance(self) -> None:
        """Test performance of update method."""
        tracker = progress_tracker.ProgressTracker()
        start_time = time.time()
        for _ in range(1000):
            tracker.update()
        elapsed = time.time() - start_time
        assert elapsed < 0.1  # Should complete 1000 updates in under 100ms

    def test_set_progress_performance(self) -> None:
        """Test performance of set_progress method."""
        tracker = progress_tracker.ProgressTracker()
        start_time = time.time()
        for i in range(1000):
            tracker.set_progress(i % 11)
        elapsed = time.time() - start_time
        assert elapsed < 0.1  # Should complete 1000 operations in under 100ms

    def test_get_percentage_performance(self) -> None:
        """Test performance of get_percentage method."""
        tracker = progress_tracker.ProgressTracker()
        start_time = time.time()
        for _ in range(10000):
            tracker.get_percentage()
        elapsed = time.time() - start_time
        assert elapsed < 0.1  # Should complete 10000 operations in under 100ms

    def test_full_cycle_performance(self) -> None:
        """Test performance of full progress cycle."""
        callback = MagicMock()
        tracker = progress_tracker.ProgressTracker(total_tasks=11, progress_callback=callback)
        start_time = time.time()
        tracker.start()
        for _ in range(11):
            tracker.update()
        tracker.complete()
        elapsed = time.time() - start_time
        assert elapsed < 0.01  # Should complete full cycle in under 10ms

