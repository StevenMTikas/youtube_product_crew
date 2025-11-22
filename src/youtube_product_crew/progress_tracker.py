"""
Progress tracking utilities for crew execution.

This module provides progress tracking functionality for the YouTube Product Crew,
allowing the GUI to display real-time progress updates during crew execution.
"""

# Standard library imports
from typing import Callable, Optional

# Local application imports
from .logging_config import get_logger

logger = get_logger(__name__)

# Total number of tasks in the crew execution
TOTAL_CREW_TASKS = 11

# Task names in execution order
CREW_TASK_NAMES = [
    "OpenAI Research",
    "DeepSeek Research",
    "Gemini Research",
    "Final Report",
    "Script Writing",
    "Keywords Generation",
    "Title Generation",
    "Description Writing",
    "Image Prompt Generation",
    "Image Generation",
]


class ProgressTracker:
    """
    Progress tracker for crew execution.
    
    Tracks progress through crew tasks and provides callbacks for updating
    the GUI with progress information. Designed to work with Gradio's
    progress tracking system.
    
    Attributes:
        total_tasks: Total number of tasks to complete.
        current_task: Current task index (0-based).
        progress_callback: Optional callback function to call with progress updates.
            Should accept (current: int, total: int, message: str) parameters.
    """
    
    def __init__(
        self,
        total_tasks: int = TOTAL_CREW_TASKS,
        progress_callback: Optional[Callable[[int, int, str], None]] = None,
    ) -> None:
        """
        Initialize progress tracker.
        
        Args:
            total_tasks: Total number of tasks to track.
            progress_callback: Optional callback function for progress updates.
                Called with (current_task_index, total_tasks, task_name) on each update.
        """
        self.total_tasks = total_tasks
        self.current_task = 0
        self.progress_callback = progress_callback
    
    def start(self, message: str = "Starting crew execution...") -> None:
        """
        Start progress tracking.
        
        Args:
            message: Initial progress message.
        """
        self.current_task = 0
        if self.progress_callback:
            try:
                self.progress_callback(0, self.total_tasks, message)
            except Exception as e:
                logger.warning(f"Progress callback failed in start(): {e}")
                # Continue without callback - progress tracking should not fail
                # if GUI callback has issues
        logger.info(f"Progress tracking started: {message}")
    
    def update(self, task_name: Optional[str] = None, message: Optional[str] = None) -> None:
        """
        Update progress to next task.
        
        Args:
            task_name: Name of the current task. If None, uses default task name.
            message: Custom progress message. If None, uses task_name.
        """
        if self.current_task < self.total_tasks:
            self.current_task += 1
        
        if task_name is None and self.current_task <= len(CREW_TASK_NAMES):
            task_name = CREW_TASK_NAMES[self.current_task - 1]
        
        if message is None:
            message = f"Processing: {task_name}" if task_name else f"Task {self.current_task}/{self.total_tasks}"
        
        if self.progress_callback:
            try:
                self.progress_callback(self.current_task, self.total_tasks, message)
            except TypeError as e:
                # Callback signature mismatch
                logger.warning(f"Progress callback signature mismatch in update(): {e}")
            except Exception as e:
                logger.warning(f"Progress callback failed in update(): {e}")
                # Continue without callback - progress tracking should not fail
                # if GUI callback has issues
        
        logger.info(f"Progress: {self.current_task}/{self.total_tasks} - {message}")
    
    def set_progress(self, current: int, message: Optional[str] = None) -> None:
        """
        Set progress to a specific task number.
        
        Args:
            current: Current task number (1-based).
            message: Custom progress message. If None, uses task name.
        """
        if current < 1:
            self.current_task = 0
        elif current > self.total_tasks:
            self.current_task = self.total_tasks
        else:
            self.current_task = current
        
        task_name = None
        if self.current_task <= len(CREW_TASK_NAMES):
            task_name = CREW_TASK_NAMES[self.current_task - 1]
        
        if message is None:
            message = f"Processing: {task_name}" if task_name else f"Task {self.current_task}/{self.total_tasks}"
        
        if self.progress_callback:
            try:
                self.progress_callback(self.current_task, self.total_tasks, message)
            except TypeError as e:
                # Callback signature mismatch
                logger.warning(f"Progress callback signature mismatch in set_progress(): {e}")
            except Exception as e:
                logger.warning(f"Progress callback failed in set_progress(): {e}")
                # Continue without callback - progress tracking should not fail
                # if GUI callback has issues
        
        logger.info(f"Progress: {self.current_task}/{self.total_tasks} - {message}")
    
    def complete(self, message: str = "Crew execution completed!") -> None:
        """
        Mark progress as complete.
        
        Args:
            message: Completion message.
        """
        if self.progress_callback:
            try:
                self.progress_callback(self.total_tasks, self.total_tasks, message)
            except TypeError as e:
                # Callback signature mismatch
                logger.warning(f"Progress callback signature mismatch in complete(): {e}")
            except Exception as e:
                logger.warning(f"Progress callback failed in complete(): {e}")
                # Continue without callback - progress tracking should not fail
                # if GUI callback has issues
        logger.info(f"Progress complete: {message}")
    
    def get_percentage(self) -> float:
        """
        Get current progress percentage.
        
        Returns:
            Progress percentage (0.0 to 100.0).
        """
        if self.total_tasks == 0:
            return 0.0
        return (self.current_task / self.total_tasks) * 100.0

