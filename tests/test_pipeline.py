"""Тесты конвейера и декораторов."""

from src.habit_tracker import Pipeline, count_calls, log_calls, measure_time


def test_pipeline_applies_in_order():
    calls = []
    p = Pipeline([
        lambda d: calls.append(1) or d + [1],
        lambda d: calls.append(2) or d + [2],
    ])
    assert p.process([]) == [1, 2]
    assert calls == [1, 2]


def test_pipeline_empty_steps():
    p = Pipeline([])
    assert p.process([1, 2, 3]) == [1, 2, 3]


def test_pipeline_with_filters():
    data = [
        {"name": "A", "category": "x", "goal_per_week": 5, "dates": []},
        {"name": "B", "category": "y", "goal_per_week": 1, "dates": []},
    ]
    p = Pipeline([lambda d: [h for h in d if h["goal_per_week"] >= 3]])
    assert [h["name"] for h in p.process(data)] == ["A"]


def test_count_calls():
    @count_calls
    def f(x):
        return x

    assert f.calls == 0
    f(1)
    f(2)
    assert f.calls == 2


def test_log_calls_preserves_name():
    @log_calls
    def original():
        return 42

    assert original.__name__ == "original"
    assert original() == 42


def test_measure_time_returns_value():
    @measure_time
    def add(a, b):
        return a + b

    assert add(2, 3) == 5