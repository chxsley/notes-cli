"""Тесты граничных случаев и обработки исключений."""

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
    create_date_filter,
    create_date_sorter,
    create_keyword_search,
    create_tag_filter,
)

NOTES = [
    {"title": "Первая", "content": "Текст", "tags": ["a"],
     "created_at": "2026-11-05"},
    {"title": "Вторая", "content": "Текст", "tags": ["a"],
     "created_at": "2026-11-06"},
]


def make_note(**changes):
    """Создаёт корректную заметку и меняет в ней указанные поля."""
    note = {"title": "Заметка", "content": "Текст", "tags": ["a"],
            "created_at": "2026-11-01"}
    note.update(changes)
    return note


class TestEdgeCases(unittest.TestCase):
    """Тесты граничных случаев."""

    def test_empty_input_gives_empty_result(self):
        """Пустой ввод даёт пустой результат без ошибок."""
        operations = [
            create_tag_filter("a"),
            create_keyword_search("текст"),
            create_date_filter("2026-01-01"),
            create_date_sorter(),
        ]
        for operation in operations:
            self.assertEqual(operation([]), [])
        self.assertEqual(find_duplicates([]), {})
        self.assertEqual(group_by_tag([]), {})
        self.assertIsNone(date_stats([])["oldest"])

    def test_note_without_keys_does_not_raise_key_error(self):
        """Заметка без нужных ключей не вызывает KeyError."""
        broken = [{"title": "Без полей"}]
        self.assertEqual(create_tag_filter("a")(broken), [])
        self.assertEqual(create_keyword_search("а")(broken), [])
        self.assertEqual(create_date_filter("2026-01-01")(broken), [])
        self.assertEqual(len(create_date_sorter()(broken)), 1)

    def test_no_note_passes_or_all_notes_pass(self):
        """Фильтр может ничего не пропустить или пропустить всё."""
        self.assertEqual(create_tag_filter("нет такого")(NOTES), [])
        self.assertEqual(len(create_tag_filter("a")(NOTES)), len(NOTES))

    def test_invalid_format_raises_value_error(self):
        """Неверная структура данных вызывает ValueError."""
        bad_inputs = [
            {"title": "не список"},
            ["строка"],
            [{"content": "x", "tags": [], "created_at": "2026-11-01"}],
            [make_note(tags="a")],
            [make_note(tags=[1, 2])],
            [make_note(created_at="2026-13-45")],
            [make_note(created_at="01.11.2026")],
            [make_note(created_at="2026-02-30")],
            [make_note(created_at="20261101")],
        ]
        for data in bad_inputs:
            with self.assertRaises(ValueError):
                NoteBook.from_notes_list(data)

    def test_broken_json_raises_value_error(self):
        """Битый JSON вызывает ValueError."""
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "broken.json"
            path.write_text("{ битый json", encoding="utf-8")
            with self.assertRaises(ValueError):
                NoteBook.from_json(path)

    def test_missing_file_and_folder_raise_errors(self):
        """Нет файла или вместо файла папка - понятные исключения."""
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaises(FileNotFoundError):
                NoteBook.from_json(Path(folder) / "нет_такого.json")
            with self.assertRaises(IsADirectoryError):
                NoteBook.from_json(Path(folder))

    def test_empty_file_gives_empty_book_with_warning(self):
        """Пустой файл даёт пустую книжку и предупреждение."""
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "empty.json"
            path.write_text("  \n", encoding="utf-8")
            with self.assertLogs("notes_cli", level="WARNING"):
                book = NoteBook.from_json(path)
        self.assertEqual(len(book), 0)


if __name__ == "__main__":
    unittest.main()
