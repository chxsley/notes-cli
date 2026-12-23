"""Класс-конвейер: применяет операции к заметкам по очереди."""

import logging
from typing import Callable

from ..decorators import count_calls, measure_time

logger = logging.getLogger(__name__)


class NotePipeline:
    """Конвейер обработки заметок: операции выполняются слева направо."""

    def __init__(self, operations: list[Callable]):
        """operations - список операций (результаты фабрик)."""
        self._operations = list(operations)

    @count_calls
    @measure_time
    def process(self, notes: list[dict]) -> list[dict]:
        """Применяет все операции по очереди и логирует каждый шаг."""
        logger.debug(f"Исходных заметок: {len(notes)}")
        step = 1
        for operation in self._operations:
            notes = operation(notes)
            logger.debug(f"Шаг {step} - {operation.__name__}: "
                         f"заметок {len(notes)}")
            step += 1
        return notes

    def __len__(self) -> int:
        return len(self._operations)

    def __iter__(self):
        return iter(self._operations)
