"""Тесты декораторов: log_calls, count_calls, measure_time."""

import sys
import unittest
from pathlib import Path

# пакет лежит в папке src, поэтому добавляем её в пути поиска модулей
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from notes_cli.decorators import (  # noqa: E402
    count_calls,
    log_calls,
    measure_time,
)

LOGGER_NAME = "notes_cli.decorators.tools"


class TestDecorators(unittest.TestCase):
    """Тесты декораторов."""

    def test_count_calls_is_independent_for_each_function(self):
        """Счётчик вызовов у каждой функции свой."""
        @count_calls
        def first():
            pass

        @count_calls
        def second():
            pass

        first()
        first()
        second()
        self.assertEqual(first.call_count, 2)
        self.assertEqual(second.call_count, 1)

    def test_log_calls_returns_result_and_writes_log(self):
        """log_calls возвращает результат и пишет две записи в лог."""
        @log_calls
        def add(a, b):
            return a + b

        with self.assertLogs(LOGGER_NAME, level="DEBUG") as logs:
            result = add(3, 4)
        self.assertEqual(result, 7)
        self.assertEqual(len(logs.records), 2)
        self.assertIn("add", logs.output[0])

    def test_decorators_keep_name_and_docstring(self):
        """functools.wraps сохраняет имя и docstring функции."""
        for decorator in (log_calls, count_calls, measure_time):
            @decorator
            def sample():
                """Тестовая функция."""

            self.assertEqual(sample.__name__, "sample")
            self.assertEqual(sample.__doc__, "Тестовая функция.")

    def test_measure_time_returns_result_and_logs_time(self):
        """measure_time возвращает результат и пишет время в лог."""
        @measure_time
        def double(x):
            return x * 2

        with self.assertLogs(LOGGER_NAME, level="DEBUG") as logs:
            result = double(21)
        self.assertEqual(result, 42)
        self.assertIn("выполнена за", logs.output[0])


if __name__ == "__main__":
    unittest.main()
