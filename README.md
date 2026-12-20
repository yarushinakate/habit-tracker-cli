# Habit Tracker CLI

Консольная утилита для учёта привычек: фильтрация по категориям и сериям,
анализ streak, статистика по категориям.

## Предметная область
Трекер привычек (№ 4, простой уровень).

## Структура
- `main.py` — CLI (argparse)
- `src/habit_tracker/` — пакет: `analyzers`, `factories`, `decorators`, `pipeline`, `logger`
- `data/habits.json` — пример входных данных
- `tests/` — юнит-тесты (pytest)
- `examples/` — примеры запуска и профилирование

## Формат входного файла
JSON-массив объектов с полями `name`, `category`, `goal_per_week`, `dates`
(список `YYYY-MM-DD`). Пример — `data/habits.json`.

## Аргументы CLI
| Аргумент | Описание | Обязательный |
|---|---|---|
| `-i`, `--input` | Входной JSON | да |
| `-o`, `--output` | Куда сохранить результат | нет |
| `--mode` | `process`, `analyze`, `stats` | да |
| `--min-streak` | Минимальная длина серии | нет |
| `--category` | Фильтр по категории | нет |
| `--verbose` | DEBUG-вывод | нет |
| `--help` | Справка | нет |

## Примеры запуска
```bash
python main.py -i data/habits.json --mode process --min-streak 3 -o data/output.json
python main.py -i data/habits.json --mode process --category спорт -o data/output.json
python main.py -i data/habits.json --mode analyze --min-streak 3
python main.py -i data/habits.json --mode stats --verbose
## Автор
ФИО: Ярушина Екатерина
Группа: ИТ-6
GitHub: https://github.com/yarushinakate/habit-tracker-cli