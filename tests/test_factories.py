"""Тесты фабрик-замыканий (фильтры, поиск, сортировка, конвейер)."""

import sys
import unittest
from pathlib import Path

# пакет лежит в папке src, поэтому добавляем её в пути поиска модулей
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from notes_cli.factories import (  # noqa: E402
    create_date_filter,
    create_date_sorter,
    create_keyword_search,
    create_pipeline,
    create_tag_filter,
)

NOTES = [
    {"title": "Покупки", "content": "Молоко и хлеб на неделю",
     "tags": ["дом"], "created_at": "2026-11-01"},
    {"title": "Проект", "content": "Написать тесты для проекта",
     "tags": ["учёба", "python"], "created_at": "2026-11-10"},
    {"title": "Встреча", "content": "Обсудить проект с командой",
     "tags": ["работа"], "created_at": "2026-11-20"},
]


def titles(notes):
    """Возвращает список названий заметок."""
    return [note["title"] for note in notes]


class TestFactories(unittest.TestCase):
    """Тесты фабрик-замыканий."""

    def test_tag_filter_keeps_only_tagged_notes(self):
        """Фильтр по тегу оставляет только заметки с этим тегом."""
        only_python = create_tag_filter("python")
        self.assertEqual(titles(only_python(NOTES)), ["Проект"])

    def test_keyword_search_ignores_case(self):
        """Поиск слова не зависит от регистра букв."""
        find_project = create_keyword_search("ПРОЕКТ")
        self.assertEqual(titles(find_project(NOTES)), ["Проект", "Встреча"])

    def test_date_filter_includes_boundary_date(self):
        """Заметка с датой ровно after_date проходит фильтр."""
        after = create_date_filter("2026-11-10")
        self.assertEqual(titles(after(NOTES)), ["Проект", "Встреча"])

    def test_date_sorter_sorts_in_both_directions(self):
        """Сортировка по дате работает в обе стороны, исходный список цел."""
        mixed = [NOTES[2], NOTES[0], NOTES[1]]
        oldest_first = create_date_sorter()
        newest_first = create_date_sorter(reverse=True)
        self.assertEqual(titles(oldest_first(mixed)),
                         ["Покупки", "Проект", "Встреча"])
        self.assertEqual(titles(newest_first(mixed)),
                         ["Встреча", "Проект", "Покупки"])
        self.assertEqual(titles(mixed), ["Встреча", "Покупки", "Проект"])

    def test_pipeline_applies_operations_left_to_right(self):
        """Конвейер применяет фильтры и сортировку по очереди."""
        pipe = create_pipeline([
            create_keyword_search("проект"),
            create_date_filter("2026-11-05"),
            create_date_sorter(reverse=True),
        ])
        self.assertEqual(titles(pipe(NOTES)), ["Встреча", "Проект"])
        self.assertEqual(len(NOTES), 3)

    def test_closures_are_independent(self):
        """Две фабрики с разными параметрами не мешают друг другу."""
        home = create_tag_filter("дом")
        work = create_tag_filter("работа")
        self.assertEqual(titles(home(NOTES)), ["Покупки"])
        self.assertEqual(titles(work(NOTES)), ["Встреча"])


if __name__ == "__main__":
    unittest.main()
