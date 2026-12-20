"""Класс-конвейер последовательной обработки данных (ЛР 8)."""

import logging
from typing import Callable, Iterable, List

from tscli.decorators import measure_time

logger = logging.getLogger("tscli.pipeline")


class Pipeline:
    """Конвейер шагов-замыканий: каждый шаг получает и возвращает список точек."""

    def __init__(self, steps: Iterable[Callable] = None):
        self._steps: List[Callable] = list(steps or [])

    def add(self, step: Callable) -> "Pipeline":
        """Добавляет шаг и возвращает self — можно строить цепочку."""
        self._steps.append(step)
        return self

    @measure_time
    def run(self, data):
        """Прогоняет данные через все шаги по порядку, не изменяя вход."""
        current = data
        for i, step in enumerate(self._steps, 1):
            before = len(current) if hasattr(current, "__len__") else "?"
            current = step(current)
            after = len(current) if hasattr(current, "__len__") else "?"
            logger.debug("Шаг %d: %s -> %s", i, before, after)
        return current

    def __call__(self, data):
        return self.run(data)

    def __iter__(self):
        return iter(self._steps)

    def __len__(self) -> int:
        return len(self._steps)

    def __str__(self) -> str:
        return f"Pipeline({len(self._steps)} шагов)"
