"""Тесты фабрик."""

from src.habit_tracker import (
    create_category_filter,
    create_frequency_filter,
    create_pipeline,
    create_streak_filter,
)


def _sample():
    return [
        {"name": "Зарядка", "category": "здоровье", "goal_per_week": 7,
         "dates": ["2026-12-01", "2026-12-02", "2026-12-03", "2026-12-04"]},
        {"name": "Тренировка", "category": "спорт", "goal_per_week": 3,
         "dates": ["2026-12-01", "2026-12-03", "2026-12-05"]},
        {"name": "ДЗ", "category": "учёба", "goal_per_week": 2,
         "dates": ["2026-12-02", "2026-12-06"]},
    ]


def test_category_filter_keeps_only_matching():
    f = create_category_filter("спорт")
    result = f(_sample())
    assert len(result) == 1
    assert result[0]["name"] == "Тренировка"


def test_category_filter_empty_input():
    f = create_category_filter("спорт")
    assert f([]) == []


def test_category_filter_no_matches():
    f = create_category_filter("несуществующая")
    assert f(_sample()) == []


def test_streak_filter_keeps_long_series():
    f = create_streak_filter(3)
    names = [h["name"] for h in f(_sample())]
    assert "Зарядка" in names
    assert "Тренировка" not in names
    assert "ДЗ" not in names


def test_streak_filter_empty_dates():
    data = [{"name": "Без дат", "category": "x", "goal_per_week": 1, "dates": []}]
    f = create_streak_filter(1)
    assert f(data) == []


def test_frequency_filter():
    f = create_frequency_filter(3)
    names = [h["name"] for h in f(_sample())]
    assert "Зарядка" in names
    assert "Тренировка" in names
    assert "ДЗ" not in names


def test_pipeline_combines_filters():
    pipe = create_pipeline([
        create_category_filter("здоровье"),
        create_streak_filter(2),
    ])
    result = pipe(_sample())
    assert [h["name"] for h in result] == ["Зарядка"]


def test_pipeline_empty_filters_returns_same():
    pipe = create_pipeline([])
    assert pipe(_sample()) == _sample()