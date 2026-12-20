"""Класс-конвейер обработки данных."""

import logging
from collections.abc import Callable
from typing import Any

logger = logging.getLogger(__name__)


class Pipeline:
    """Последовательно применяет шаги-функции к данным."""

    def __init__(self, steps: list[Callable]):
        self._steps = steps

    def process(self, data: list[dict[str, Any]]) -> list[dict[str, Any]]:
        """Применить все шаги по порядку, логируя каждый шаг через DEBUG."""
        logger.debug(
            "Pipeline.process: старт, шагов=%d, записей=%d",
            len(self._steps), len(data),
        )
        result = data
        for i, step in enumerate(self._steps, start=1):
            step_name = getattr(step, "__name__", repr(step))
            result = step(result)
            logger.debug(
                "Pipeline.process: шаг %d (%s) -> %d записей",
                i, step_name, len(result),
            )
        logger.debug("Pipeline.process: готово, записей=%d", len(result))
        return result