"""Тесты Habit и HabitTracker."""

import json

import pytest

from src.habit_tracker import Habit, HabitTracker


def _habit(**overrides):
    base = dict(
        name="Зарядка",
        category="здоровье",
        goal_per_week=7,
        dates=["2026-12-01", "2026-12-02", "2026-12-03"],
    )
    base.update(overrides)
    return Habit(**base)


def test_longest_streak_consecutive():
    assert _habit().longest_streak() == 3


def test_longest_streak_gaps():
    h = _habit(dates=["2026-12-01", "2026-12-03", "2026-12-05"])
    assert h.longest_streak() == 1


def test_longest_streak_empty():
    assert _habit(dates=[]).longest_streak() == 0


def test_longest_streak_unsorted_dates():
    h = _habit(dates=["2026-12-03", "2026-12-01", "2026-12-02"])
    assert h.longest_streak() == 3


def test_tracker_len():
    tracker = HabitTracker([_habit(), _habit(name="ДЗ")])
    assert len(tracker) == 2


def test_tracker_str():
    tracker = HabitTracker([_habit()])
    assert "HabitTracker" in str(tracker)


def test_tracker_call_finds_by_name():
    tracker = HabitTracker([_habit()])
    found = tracker("зарядка")
    assert found is not None
    assert found.name == "Зарядка"


def test_tracker_call_missing_returns_none():
    tracker = HabitTracker([_habit()])
    assert tracker("Не существует") is None


def test_tracker_iter():
    habits = [_habit(), _habit(name="ДЗ")]
    tracker = HabitTracker(habits)
    assert [h.name for h in tracker] == ["Зарядка", "ДЗ"]


def test_tracker_getitem():
    tracker = HabitTracker([_habit(), _habit(name="ДЗ")])
    assert tracker[1].name == "ДЗ"


def test_from_habits_list():
    data = [
        {"name": "A", "category": "c", "goal_per_week": 1, "dates": ["2026-12-01"]},
        {"name": "B", "category": "c", "goal_per_week": 2, "dates": []},
    ]
    tracker = HabitTracker.from_habits_list(data)
    assert len(tracker) == 2
    assert tracker[0].name == "A"


def test_from_json(tmp_path):
    path = tmp_path / "habits.json"
    path.write_text(
        json.dumps([
            {"name": "A", "category": "c", "goal_per_week": 1, "dates": ["2026-12-01"]},
        ]),
        encoding="utf-8",
    )
    tracker = HabitTracker.from_json(path)
    assert len(tracker) == 1
    assert tracker[0].name == "A"


def test_from_json_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        HabitTracker.from_json(tmp_path / "nope.json")


def test_from_json_invalid_json(tmp_path):
    path = tmp_path / "bad.json"
    path.write_text("not json", encoding="utf-8")
    with pytest.raises(json.JSONDecodeError):
        HabitTracker.from_json(path)