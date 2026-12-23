"""Тесты командной строки: режимы, коды выхода, флаг --verbose."""

import io
import logging
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

# пакет лежит в папке src, main.py - в корне проекта
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))

import main  # noqa: E402

NOTES_JSON = """[
  {"title": "Старая", "content": "Про python", "tags": ["python"],
   "created_at": "2026-10-01"},
  {"title": "Средняя", "content": "Про отпуск", "tags": ["дом"],
   "created_at": "2026-11-10"},
  {"title": "Новая", "content": "Снова python", "tags": ["python", "дом"],
   "created_at": "2026-12-05"}
]"""


class TestCli(unittest.TestCase):
    """Тесты командной строки (main.main)."""

    def setUp(self):
        """Создаёт временную папку и входной файл для каждого теста."""
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.addCleanup(self.close_log_handlers)
        self.folder = Path(folder.name)
        self.old_log_file = main.LOG_FILE
        self.addCleanup(self.restore_log_file)
        main.LOG_FILE = self.folder / "app.log"
        self.input = self.folder / "notes.json"
        self.input.write_text(NOTES_JSON, encoding="utf-8")
        self.output = self.folder / "output.json"

    def restore_log_file(self):
        """Возвращает настоящий путь к файлу лога."""
        main.LOG_FILE = self.old_log_file

    def close_log_handlers(self):
        """Закрывает файл лога, чтобы можно было удалить папку."""
        logger = logging.getLogger("notes_cli")
        for handler in list(logger.handlers):
            logger.removeHandler(handler)
            handler.close()

    def run_cli(self, *arguments):
        """Запускает main.main() и возвращает (код, stdout, stderr)."""
        out = io.StringIO()
        err = io.StringIO()
        old_argv = sys.argv
        sys.argv = ["main.py", *arguments]
        try:
            with redirect_stdout(out), redirect_stderr(err):
                code = main.main()
        finally:
            sys.argv = old_argv
        return code, out.getvalue(), err.getvalue()

    def test_process_mode_filters_and_sorts_by_date(self):
        """Режим process сохраняет отфильтрованные заметки по дате."""
        code, _, _ = self.run_cli("-i", str(self.input), "-o",
                                  str(self.output), "--tag", "python",
                                  "--newest-first")
        self.assertEqual(code, 0)
        saved = self.output.read_text(encoding="utf-8")
        self.assertNotIn("Средняя", saved)
        self.assertLess(saved.index("Новая"), saved.index("Старая"))

    def test_after_date_argument_filters_notes(self):
        """Аргумент --after-date оставляет заметки начиная с даты."""
        code, out, _ = self.run_cli("-i", str(self.input), "-m", "analyze",
                                    "--after-date", "2026-11-10")
        self.assertEqual(code, 0)
        self.assertIn("Средняя", out)
        self.assertNotIn("Старая", out)

    def test_compact_flag_writes_json_without_indent(self):
        """Флаг --compact записывает JSON без отступов и переносов."""
        self.run_cli("-i", str(self.input), "-o", str(self.output),
                     "--compact")
        saved = self.output.read_text(encoding="utf-8")
        self.assertNotIn("\n", saved)

    def test_analyze_and_stats_modes_print_result(self):
        """Режимы analyze и stats выводят результат и возвращают 0."""
        code, out, _ = self.run_cli("-i", str(self.input), "-m", "analyze",
                                    "--keyword", "отпуск")
        self.assertEqual(code, 0)
        self.assertIn("История операций", out)
        code, out, _ = self.run_cli("-i", str(self.input), "-m", "stats")
        self.assertEqual(code, 0)
        self.assertIn("Количество заметок: 3", out)
        self.assertIn("Группировка по тегам", out)

    def test_stats_mode_on_empty_result(self):
        """Режим stats без подходящих заметок сообщает об отсутствии данных."""
        code, out, _ = self.run_cli("-i", str(self.input), "-m", "stats",
                                    "--tag", "нет такого")
        self.assertEqual(code, 0)
        self.assertIn("Данных для статистики нет", out)

    def test_missing_file_returns_code_1(self):
        """Нет входного файла: код выхода 1."""
        code, _, err = self.run_cli("-i", str(self.folder / "нет.json"))
        self.assertEqual(code, 1)
        self.assertIn("файл не найден", err)

    def test_broken_json_and_wrong_format_return_code_3(self):
        """Битый JSON и неверная структура: код выхода 3."""
        self.input.write_text("{ битый json", encoding="utf-8")
        code, _, _ = self.run_cli("-i", str(self.input))
        self.assertEqual(code, 3)
        self.input.write_text('{"title": "не список"}', encoding="utf-8")
        code, _, _ = self.run_cli("-i", str(self.input))
        self.assertEqual(code, 3)

    def test_output_in_unwritable_place_returns_code_2(self):
        """Нельзя записать результат: код выхода 2."""
        bad_output = self.input / "output.json"  # input - это файл
        code, _, _ = self.run_cli("-i", str(self.input), "-o",
                                  str(bad_output))
        self.assertEqual(code, 2)

    def test_verbose_flag_switches_debug_output(self):
        """Флаг -v включает DEBUG-сообщения в консоли."""
        _, _, quiet = self.run_cli("-i", str(self.input), "-m", "stats")
        _, _, loud = self.run_cli("-i", str(self.input), "-m", "stats",
                                  "-v")
        self.assertNotIn("[DEBUG]", quiet)
        self.assertIn("[DEBUG]", loud)

    def test_wrong_date_argument_stops_with_argparse_error(self):
        """Неверная дата останавливает argparse с кодом 2."""
        with self.assertRaises(SystemExit) as context:
            self.run_cli("-i", str(self.input), "--after-date", "2026-13-45")
        self.assertEqual(context.exception.code, 2)


if __name__ == "__main__":
    unittest.main()
