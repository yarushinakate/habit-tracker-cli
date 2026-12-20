"""Пакет для работы с трекером привычек."""

from .analyzers.tracker import Habit, HabitTracker
from .factories.filters import (
    create_category_filter,
    create_frequency_filter,
    create_pipeline,
    create_streak_filter,
)
from .decorators.tools import count_calls, log_calls, measure_time
from .pipeline.processor import Pipeline
from .logger import setup_logging

__version__ = "0.1.0"

__all__ = [
    "Habit",
    "HabitTracker",
    "create_category_filter",
    "create_frequency_filter",
    "create_pipeline",
    "create_streak_filter",
    "count_calls",
    "log_calls",
    "measure_time",
    "Pipeline",
    "setup_logging",
]