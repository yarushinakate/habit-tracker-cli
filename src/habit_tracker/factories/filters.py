"""Фабрики-замыкания для фильтрации привычек."""

from collections.abc import Callable
from datetime import date
from typing import Any


def create_streak_filter(
    min_streak: int,
) -> Callable[[list[dict[str, Any]]], list[dict[str, Any]]]:
    """Оставить привычки с longest_streak >= min_streak."""
    def filter_func(habits: list[dict[str, Any]]) -> list[dict[str, Any]]:
        result = []
        for h in habits:
            dates = sorted({date.fromisoformat(d) for d in h.get("dates", [])})
            if not dates:
                streak = 0
            else:
                best = current = 1
                for i in range(1, len(dates)):
                    if (dates[i] - dates[i - 1]).days == 1:
                        current += 1
                        best = max(best, current)
                    else:
                        current = 1
                streak = best
            if streak >= min_streak:
                result.append(h)
        return result
    return filter_func


def create_frequency_filter(
    min_per_week: int,
) -> Callable[[list[dict[str, Any]]], list[dict[str, Any]]]:
    """Оставить привычки с goal_per_week >= min_per_week."""
    def filter_func(habits: list[dict[str, Any]]) -> list[dict[str, Any]]:
        return [h for h in habits if h.get("goal_per_week", 0) >= min_per_week]
    return filter_func


def create_category_filter(
    category: str,
) -> Callable[[list[dict[str, Any]]], list[dict[str, Any]]]:
    """Оставить привычки указанной категории."""
    def filter_func(habits: list[dict[str, Any]]) -> list[dict[str, Any]]:
        return [h for h in habits if h.get("category") == category]
    return filter_func


def create_pipeline(
    filters: list[Callable],
) -> Callable[[list[dict[str, Any]]], list[dict[str, Any]]]:
    """Объединить фильтры в конвейер."""
    def pipeline(data: list[dict[str, Any]]) -> list[dict[str, Any]]:
        result = data
        for f in filters:
            result = f(result)
        return result
    return pipeline