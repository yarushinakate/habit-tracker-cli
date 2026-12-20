#!/usr/bin/env python3
"""CLI для трекера привычек."""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

from src.habit_tracker import (
    HabitTracker,
    create_category_filter,
    create_pipeline,
    create_streak_filter,
    setup_logging,
)
from src.habit_tracker.decorators.tools import measure_time


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Трекер привычек — обработка, анализ и статистика.",
    )
    parser.add_argument(
        "-i", "--input", required=True, type=Path,
        help="Путь к входному JSON-файлу с привычками.",
    )
    parser.add_argument(
        "-o", "--output", type=Path,
        help="Путь к выходному файлу (для режима process).",
    )
    parser.add_argument(
        "--mode", required=True, choices=["process", "analyze", "stats"],
        help="Режим работы: process, analyze, stats.",
    )
    parser.add_argument(
        "--min-streak", type=int, default=None,
        help="Минимальная длина серии (process и analyze).",
    )
    parser.add_argument(
        "--category", type=str, default=None,
        help="Фильтр по категории (process).",
    )
    parser.add_argument(
        "--verbose", action="store_true",
        help="Подробный вывод (уровень DEBUG).",
    )
    return parser


@measure_time
def run_process(tracker: HabitTracker, args: argparse.Namespace, logger) -> int:
    raw = [h.to_dict() for h in tracker]
    filters = []
    if args.min_streak is not None:
        filters.append(create_streak_filter(args.min_streak))
    if args.category is not None:
        filters.append(create_category_filter(args.category))
    pipeline = create_pipeline(filters)
    result = pipeline(raw)

    logger.info("process: исходно %d, после фильтрации %d", len(raw), len(result))

    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(
            json.dumps(result, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        logger.info("Результат сохранён в %s", args.output)
    else:
        logger.warning("--output не указан, результат не сохранён")
    return 0


@measure_time
def run_analyze(tracker: HabitTracker, args: argparse.Namespace, logger) -> int:
    logger.info("analyze: %d привычек", len(tracker))
    for habit in tracker:
        if args.min_streak is not None and habit.longest_streak() < args.min_streak:
            continue
        logger.info(
            "%s | категория=%s | streak=%d | goal=%d",
            habit.name, habit.category, habit.longest_streak(), habit.goal_per_week,
        )
    return 0


@measure_time
def run_stats(tracker: HabitTracker, args: argparse.Namespace, logger) -> int:
    if len(tracker) == 0:
        logger.error("Нет привычек для статистики")
        return 3
    categories = Counter(h.category for h in tracker)
    total_goal = sum(h.goal_per_week for h in tracker)
    avg_goal = total_goal / len(tracker)
    logger.info("Всего привычек: %d", len(tracker))
    logger.info("По категориям: %s", dict(categories))
    logger.info("Средняя цель в неделю: %.2f", avg_goal)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    logger = setup_logging(Path("data/app.log"), verbose=args.verbose)

    if not args.input.exists():
        logger.error("Файл не найден: %s", args.input)
        return 1

    try:
        tracker = HabitTracker.from_json(args.input)
    except json.JSONDecodeError as exc:
        logger.error("Некорректный JSON: %s", exc)
        return 1
    except KeyError as exc:
        logger.error("В данных отсутствует поле: %s", exc)
        return 1

    if args.mode == "process":
        return run_process(tracker, args, logger)
    if args.mode == "analyze":
        return run_analyze(tracker, args, logger)
    if args.mode == "stats":
        return run_stats(tracker, args, logger)
    return 2


if __name__ == "__main__":
    sys.exit(main())