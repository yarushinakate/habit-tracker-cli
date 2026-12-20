"""Декораторы: логирование, подсчёт вызовов, замер времени."""

import functools
import logging
import time
from typing import Callable

logger = logging.getLogger(__name__)


def log_calls(func: Callable) -> Callable:
    """Логировать вызовы функции на уровне DEBUG."""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        logger.debug("Вызов %s", func.__name__)
        result = func(*args, **kwargs)
        logger.debug("%s вернул %r", func.__name__, result)
        return result
    return wrapper


def count_calls(func: Callable) -> Callable:
    """Считать количество вызовов функции."""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        wrapper.calls += 1
        return func(*args, **kwargs)
    wrapper.calls = 0
    return wrapper


def measure_time(func: Callable) -> Callable:
    """Замерять время выполнения функции."""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = func(*args, **kwargs)
        elapsed = time.perf_counter() - start
        logger.info("%s выполнен за %.6f сек", func.__name__, elapsed)
        return result
    return wrapper