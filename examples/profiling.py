"""Профилирование через timeit."""

import timeit

from src.habit_tracker import (
    HabitTracker,
    create_category_filter,
    create_streak_filter,
)

tracker = HabitTracker.from_json("data/habits.json")
raw = [h.to_dict() for h in tracker]
cat = create_category_filter("здоровье")
strk = create_streak_filter(3)

t1 = timeit.timeit(lambda: cat(raw), number=1000)
t2 = timeit.timeit(lambda: strk(raw), number=1000)
print(f"create_category_filter: {t1:.6f} сек на 1000 вызовов")
print(f"create_streak_filter:   {t2:.6f} сек на 1000 вызовов")