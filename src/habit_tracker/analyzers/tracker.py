"""Классы Habit и HabitTracker."""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path
from typing import Any


class Habit:
    """Одна привычка."""

    def __init__(self, name: str, category: str, goal_per_week: int, dates: list[str]):
        self.name = name
        self.category = category
        self.goal_per_week = goal_per_week
        self.dates = sorted(date.fromisoformat(d) for d in dates)

    def longest_streak(self) -> int:
        """Длина самой длинной серии подряд идущих дней."""
        if not self.dates:
            return 0
        unique = sorted(set(self.dates))
        best = current = 1
        for i in range(1, len(unique)):
            if (unique[i] - unique[i - 1]).days == 1:
                current += 1
                best = max(best, current)
            else:
                current = 1
        return best

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "category": self.category,
            "goal_per_week": self.goal_per_week,
            "dates": [d.isoformat() for d in self.dates],
        }

    def __str__(self) -> str:
        return f"Habit({self.name}, {self.category}, streak={self.longest_streak()})"


class HabitTracker:
    """Коллекция привычек."""

    def __init__(self, habits: list[Habit]):
        self._habits = habits

    def __len__(self) -> int:
        return len(self._habits)

    def __str__(self) -> str:
        return f"HabitTracker({len(self)} привычек)"

    def __call__(self, name: str) -> Habit | None:
        for habit in self._habits:
            if habit.name.lower() == name.lower():
                return habit
        return None

    def __iter__(self):
        return iter(self._habits)

    def __getitem__(self, index: int) -> Habit:
        return self._habits[index]

    @classmethod
    def from_json(cls, path: str | Path) -> "HabitTracker":
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        return cls.from_habits_list(data)

    @classmethod
    def from_habits_list(cls, habits: list[dict[str, Any]]) -> "HabitTracker":
        return cls([
            Habit(
                name=h["name"],
                category=h["category"],
                goal_per_week=h["goal_per_week"],
                dates=h["dates"],
            )
            for h in habits
        ])