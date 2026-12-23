"""Тесты класса-конвейера."""

import sys
import unittest
from pathlib import Path

# пакет лежит в папке src, поэтому добавляем её в пути поиска модулей
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from notes_cli.factories import (  # noqa: E402
    create_date_sorter,
    create_tag_filter,
)
from notes_cli.pipeline import NotePipeline  # noqa: E402

NOTES = [
    {"title": "Первая", "content": "Текст", "tags": ["a"],
     "created_at": "2026-11-06"},
    {"title": "Вторая", "content": "Текст", "tags": ["b"],
     "created_at": "2026-11-07"},
    {"title": "Третья", "content": "Текст", "tags": ["a"],
     "created_at": "2026-11-05"},
]


class TestPipeline(unittest.TestCase):
    """Тесты класса NotePipeline."""

    def test_process_applies_operations_and_returns_result(self):
        """process применяет операции по очереди и возвращает результат."""
        pipeline = NotePipeline([
            create_tag_filter("a"),
            create_date_sorter(),
        ])
        before = NotePipeline.process.call_count
        result = pipeline.process(NOTES)
        self.assertEqual([note["title"] for note in result],
                         ["Третья", "Первая"])
        self.assertEqual(NotePipeline.process.call_count, before + 1)

    def test_len_and_iter_return_operations(self):
        """__len__ и __iter__ работают с операциями конвейера."""
        first = create_tag_filter("a")
        second = create_date_sorter()
        pipeline = NotePipeline([first, second])
        self.assertEqual(len(pipeline), 2)
        self.assertEqual(list(pipeline), [first, second])


if __name__ == "__main__":
    unittest.main()
