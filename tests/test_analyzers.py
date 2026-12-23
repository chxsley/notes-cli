"""Тесты класса NoteBook, его класс-методов и функций статистики."""

import sys
import tempfile
import unittest
from pathlib import Path

# пакет лежит в папке src, поэтому добавляем её в пути поиска модулей
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from notes_cli.analyzers import (  # noqa: E402
    NoteBook,
    date_stats,
    find_duplicates,
    group_by_tag,
)
from notes_cli.factories import (  # noqa: E402
    create_date_sorter,
    create_tag_filter,
)

NOTES = [
    {"title": "Идея", "content": "Первая", "tags": ["a", "b"],
     "created_at": "2026-11-05"},
    {"title": "идея ", "content": "Вторая", "tags": ["a"],
     "created_at": "2026-11-01"},
    {"title": "Встреча", "content": "Третья", "tags": ["b"],
     "created_at": "2026-12-01"},
    {"title": "План", "content": "Четвёртая", "tags": ["a"],
     "created_at": "2026-11-10"},
]


class SubNoteBook(NoteBook):
    """Наследник нужен, чтобы проверить работу cls в класс-методах."""


class TestNoteBook(unittest.TestCase):
    """Тесты класса NoteBook и функций статистики."""

    def test_call_applies_operation_and_updates_history(self):
        """__call__ применяет операцию и записывает её в историю."""
        book = NoteBook(NOTES)
        book(create_tag_filter("a"))
        book(create_date_sorter())
        self.assertEqual(len(book), 3)
        self.assertEqual(book.history(), [
            "тег 'a'", "сортировка по дате (старые первыми)"])
        self.assertEqual(book.notes[0]["created_at"], "2026-11-01")
        self.assertEqual(len(NOTES), 4)

    def test_str_shows_first_three_titles(self):
        """__str__ показывает первые три названия, а не адрес в памяти."""
        text = str(NoteBook(NOTES))
        self.assertIn("Идея", text)
        self.assertNotIn("План", text)
        self.assertIn("...", text)
        self.assertEqual(str(NoteBook([])), "Заметок нет")

    def test_from_notes_list_uses_cls(self):
        """Класс-метод создаёт объект того класса, у которого вызван."""
        book = SubNoteBook.from_notes_list(NOTES)
        self.assertIsInstance(book, SubNoteBook)
        self.assertEqual(len(list(book)), 4)

    def test_save_and_from_json_roundtrip(self):
        """Сохранённые заметки читаются из файла без изменений."""
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "sub" / "notes.json"
            NoteBook(NOTES).save(path)
            loaded = SubNoteBook.from_json(path)
        self.assertIsInstance(loaded, SubNoteBook)
        self.assertEqual(loaded.notes, NOTES)

    def test_find_duplicates_ignores_case_and_spaces(self):
        """Дубликаты ищутся по названию без учёта регистра и пробелов."""
        self.assertEqual(find_duplicates(NOTES), {"Идея": 2})

    def test_group_by_tag(self):
        """Заметки группируются по тегам."""
        groups = group_by_tag(NOTES)
        self.assertEqual(groups["a"], ["Идея", "идея ", "План"])
        self.assertEqual(groups["b"], ["Идея", "Встреча"])

    def test_date_stats(self):
        """Статистика по датам: границы, разброс и месяцы."""
        stats = date_stats(NOTES)
        self.assertEqual(stats["oldest"], "2026-11-01")
        self.assertEqual(stats["newest"], "2026-12-01")
        self.assertEqual(stats["days_between"], 30)
        self.assertEqual(stats["by_month"], {"2026-11": 3, "2026-12": 1})


if __name__ == "__main__":
    unittest.main()
