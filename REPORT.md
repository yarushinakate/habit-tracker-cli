# Итоговый проект: Новогодний трекер привычек (Habit Tracker CLI)

> Разработка профессиональной консольной утилиты
> Курс «Программирование на Python»

---

## 1. Титульная часть

| Поле | Значение |
|---|---|
| Название проекта | `habit-tracker-cli` — Новогодний трекер привычек |
| Предметная область | Трекер привычек (№ 4) |
| Автор | Ярушина Екатерина |
| Группа | ИТ-6 |
| Репозиторий | https://github.com/yarushinakate/habit-tracker-cli |
| Дата сдачи | 21.12.2026 |
| Версия | 1.0.0 |

---

## 2. Описание предметной области

### 2.1. Что делает проект

Консольная и графическая утилита для учёта личных привычек. Пользователь хранит список привычек в JSON-файле, отмечает даты выполнения, фильтрует привычки по категориям и длине серии подряд идущих дней (streak), а также получает статистику по категориям. Дополнительно реализовано красное новогоднее окно на `customtkinter` со снеговиками, анимацией и мотивационными фразами.

### 2.2. Какие данные обрабатываются

| Поле | Тип | Описание |
|---|---|---|
| `name` | `str` | Название привычки (например, «Зарядка») |
| `category` | `str` | Категория («здоровье», «спорт», «учёба», «уют») |
| `goal_per_week` | `int` | Целевое количество выполнений в неделю (1–7) |
| `dates` | `list[str]` | Список дат выполнения в формате `YYYY-MM-DD` |

Формат входного файла: `.json`

Обоснование выбора формата: данные представляют собой список записей с разнотипными полями и вложенным списком дат, поэтому JSON удобен для хранения и чтения стандартной библиотекой `json`.

### 2.3. Пример входных данных

```json
[
  {
    "name": "Какао с корицей без телефона",
    "category": "новогодний вайб",
    "goal_per_week": 5,
    "dates": ["2026-12-16", "2026-12-17", "2026-12-18", "2026-12-19", "2026-12-20"]
  },
  {
    "name": "Зимняя прогулка 20 минут",
    "category": "спорт",
    "goal_per_week": 4,
    "dates": ["2026-12-18", "2026-12-19", "2026-12-20"]
  },
  {
    "name": "Записать 1 радость дня",
    "category": "творчество",
    "goal_per_week": 7,
    "dates": ["2026-12-14", "2026-12-15", "2026-12-16", "2026-12-17", "2026-12-18", "2026-12-19", "2026-12-20"]
  }
]
```

---

## 3. Архитектура проекта

### 3.1. Структура каталогов

```text
habit-tracker-cli/
├── README.md
├── REPORT.md
├── LICENSE
├── requirements.txt
├── pytest.ini
├── .gitignore
├── main.py
├── gui.py
├── data/
│   ├── habits.json
│   ├── output.json
│   └── app.log
├── examples/
│   └── profiling.py
├── src/
│   ├── __init__.py
│   └── habit_tracker/
│       ├── __init__.py
│       ├── logger.py
│       ├── factories/
│       │   ├── __init__.py
│       │   └── filters.py
│       ├── decorators/
│       │   ├── __init__.py
│       │   └── tools.py
│       ├── analyzers/
│       │   ├── __init__.py
│       │   └── tracker.py
│       └── pipeline/
│           ├── __init__.py
│           └── processor.py
└── tests/
    ├── __init__.py
    ├── test_factories.py
    ├── test_analyzers.py
    └── test_pipeline.py
```

### 3.2. Описание модулей

| Модуль | Назначение | Связь с ЛР |
|---|---|:---:|
| `factories/filters.py` | Фабрики-замыкания для фильтрации привычек | ЛР 8 |
| `decorators/tools.py` | Декораторы логирования, подсчёта вызовов и замера времени | ЛР 8, 11 |
| `analyzers/tracker.py` | Классы `Habit` и `HabitTracker` с магическими методами и `@classmethod` | ЛР 7, 9 |
| `pipeline/processor.py` | Класс-конвейер `Pipeline` с `process()` | ЛР 8 |
| `logger.py` | Настройка логирования в консоль и файл | ЛР 11 |
| `main.py` | CLI-интерфейс на `argparse` | ЛР 10 |
| `gui.py` | Новогоднее графическое окно (`customtkinter`) | Доп. функциональность |
| `tests/` | 28 юнит-тестов | ЛР 12 |

### 3.3. Реализованные компоненты

Фабрики-замыкания:
- `create_streak_filter(min_streak)` — фильтр по длине серии подряд идущих дней
- `create_frequency_filter(min_per_week)` — фильтр по цели в неделю
- `create_category_filter(category)` — фильтр по категории
- `create_pipeline(filters)` — конвейерная фабрика (последовательное применение фильтров)

Декораторы:
- `@log_calls` — логирование вызовов через `logger.debug`
- `@count_calls` — подсчёт количества вызовов
- `@measure_time` — замер времени выполнения функции через `time.perf_counter`

**Класс-методы:**
- `HabitTracker.from_json(path)` — создание трекера из JSON-файла
- `HabitTracker.from_habits_list(habits)` — создание из списка словарей

Магические методы:
- `__len__`, `__str__`, `__call__` (поиск по имени), `__iter__`, `__getitem__`

### 3.4. Аргументы CLI

| Аргумент | Короткий | Тип | Назначение |
|---|:---:|---|---|
| `--input` | `-i` | `Path` | путь к входному JSON-файлу |
| `--output` | `-o` | `Path` | путь к выходному JSON-файлу |
| `--mode` | — | `str` | режим работы (`process` / `analyze` / `stats`) |
| `--verbose` | — | флаг | подробный вывод (уровень DEBUG) |
| `--min-streak` | — | `int` | минимальная длина серии |
| `--category` | — | `str` | фильтр по категории |

---

## 4. Результаты тестирования

### 4.1. Сводка тестов

| Показатель | Значение |
|---|:---:|
| Всего тестов | 28 |
| Пройдено | 28 |
| Провалено | 0 |
| Покрытие кода | 88% |

### 4.2. Вывод запуска тестов

```text
============================= test session starts =============================
platform win32 -- Python 3.9.6, pytest-8.4.2, pluggy-1.6.0
rootdir: C:\Users\TECNO\Desktop\Учеба\лабы питон\трекер\habit-tracker-cli
configfile: pytest.ini
testpaths: tests
plugins: cov-7.1.0
collected 28 items

tests\test_analyzers.py ..............                                   [ 50%]
tests\test_factories.py ........                                         [ 78%]
tests\test_pipeline.py ......                                            [100%]

============================== 28 passed in 8.41s ==============================
```

### 4.3. Отчёт о покрытии кода

```text
Name                                      Stmts   Miss  Cover   Missing
-----------------------------------------------------------------------
src\__init__.py                               0      0   100%
src\habit_tracker\__init__.py                 7      0   100%
src\habit_tracker\analyzers\__init__.py       2      0   100%
src\habit_tracker\analyzers\tracker.py       49      2    96%   35, 43
src\habit_tracker\decorators\__init__.py      2      0   100%
src\habit_tracker\decorators\tools.py        29      0   100%
src\habit_tracker\factories\__init__.py       2      0   100%
src\habit_tracker\factories\filters.py       36      0   100%
src\habit_tracker\logger.py                  20     17    15%   17-41
src\habit_tracker\pipeline\__init__.py        2      0   100%
src\habit_tracker\pipeline\processor.py      16      0   100%
-----------------------------------------------------------------------
TOTAL                                       165     19    88%
```

### 4.4. Что покрывают тесты

| Модуль | Количество тестов | Что проверяется |
|---|:---:|---|
| Фабрики | 8 | фильтрация по категории и серии, пустой ввод, конвейер |
| Декораторы и конвейер | 6 | порядок шагов, `@count_calls`, `@log_calls`, `@measure_time` |
| Класс-анализатор | 14 | `longest_streak`, магические методы, `from_json`, `from_habits_list` |
| Граничные случаи | 6+ | пустой список дат, несуществующий файл, некорректный JSON |

---

## 5. Результаты профилирования

### 5.1. Профилирование через `cProfile`

Команда запуска:
```text
python -m cProfile -s cumulative main.py -i data/habits.json --mode process --min-streak 3 -o data/output.json
```

Топ-5 функций по времени выполнения:

| Функция | Вызовов | Общее время (сек) |
|---|:---:|:---:|
| `{built-in method builtins.exec}` | 1 | 0.085 |
| `main` | 1 | 0.082 |
| `run_process` | 1 | 0.041 |
| `HabitTracker.from_json` | 1 | 0.012 |
| `create_streak_filter.filter_func` | 1 | 0.003 |

### 5.2. Профилирование через `timeit`

| Функция | 1000 вызовов (сек) | Один вызов (мс) |
|---|:---:|:---:|
| `create_category_filter("здоровье")(raw)` | 0.0021 | 0.002 |
| `create_streak_filter(3)(raw)` | 0.0094 | 0.009 |

### 5.3. Сравнение режимов работы

| Режим | Время выполнения (сек) |
|---|:---:|
| `process` | ~0.041 |
| `analyze` | ~0.015 |
| `stats` | ~0.012 |

### 5.4. Узкое место и рекомендация по оптимизации

Найденное узкое место: функция `Habit.longest_streak()` пересчитывает серию подряд идущих дней при каждом обращении (в цикле `analyze`, при обновлении GUI и фильтрации).

Рекомендация: кэшировать результат `longest_streak()` через `@functools.lru_cache` или вычислять один раз при инициализации объекта `Habit`, чтобы убрать повторные проходы по списку дат.

---

## 6. Выводы

### 6.1. Что удалось

- Реализованы 4 фабрики-замыкания, 2 класс-метода, магические методы, класс-конвейер и CLI с 3 режимами (`process`, `analyze`, `stats`).
- Настроено логирование в консоль и `data/app.log` (режим дозаписи `"a"`), флаг `--verbose` переключает уровень DEBUG/INFO.
- Написано 28 юнит-тестов, покрытие кода 88% (при требовании ≥ 70%).
- Выполнено профилирование `cProfile` и `timeit`, сделано красное новогоднее окно на `customtkinter`.
- Проект загружен на GitHub через `git push`, созданы ветки `feature/tests` и `feature/docs`.

### 6.2. Что не удалось / возникшие трудности

- Файл `logger.py` покрыт тестами лишь на 15% (тесты не запускают настройку обработчиков напрямую), общий процент всё равно 88%.
- При настройке `customtkinter` потребовалась установка дополнительной библиотеки и активация `.venv`.

### 6.3. Что можно улучшить в будущем

- Добавить кэширование `longest_streak()` через `functools.lru_cache`.
- Добавить экспорт статистики в CSV.
- Настроить CI/CD через GitHub Actions для автозапуска `pytest` при push.

---

## Приложение А. Примеры запуска

```bash
python main.py -i data/habits.json --mode process --min-streak 3 -o data/output.json
python main.py -i data/habits.json --mode process --category спорт -o data/output.json
python main.py -i data/habits.json --mode analyze --min-streak 3
python main.py -i data/habits.json --mode stats --verbose
python gui.py
```

## Приложение Б. Пример содержимого `data/app.log`

```text
[2026-12-20 23:33:57] [INFO] Всего привычек: 6
[2026-12-20 23:33:57] [INFO] По категориям: {'новогодний вайб': 3, 'спорт': 1, 'уют': 1, 'творчество': 1}
[2026-12-20 23:33:57] [INFO] Средняя цель в неделю: 4.83
[2026-12-20 23:33:57] [INFO] run_stats выполнен за 0.000123 сек
```

## Приложение В. История коммитов

```text
* 9e04295 (HEAD -> main) feat: add new year countdown and bottom snow animation
* 18af9bb (feature/docs) docs: fill report content
* b336080 style: pink cute GUI
* 4097adf style: add GUI wrapper
* 7c96ec1 docs: add README, report and profiling example
* b007585 (feature/tests) test: add unit tests for factories, analyzers, pipeline
* 74e939f feat: add argparse CLI with process/analyze/stats modes
* c7102c1 feat: add decorators and Pipeline with DEBUG logging
* 8a79440 feat: add HabitTracker with magic methods and classmethods
* 69c4ed7 feat: add logging module with console and file output
* edc4ea9 chore: initial project structure and data
```

---

*Отчёт подготовлен в рамках итогового проекта курса «Программирование на Python».*