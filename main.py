"""Точка входа notes-cli: консольная утилита для работы с заметками.

main.py только разбирает аргументы, собирает конвейер из фабрик пакета
notes_cli и вызывает его классы. Вся обработка находится в src/notes_cli.
Служебные сообщения идут через logging, а результаты для пользователя
(список заметок, статистика) выводятся через print.
"""

import argparse
import logging
import sys
from datetime import datetime
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR / "src"))

from notes_cli import __version__  # noqa: E402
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
from notes_cli.logger import setup_logging  # noqa: E402
from notes_cli.pipeline import NotePipeline  # noqa: E402

LOG_FILE = BASE_DIR / "data" / "app.log"

# дочерний логгер пакета notes_cli: сообщения идут в обработчики,
# которые настраивает setup_logging
logger = logging.getLogger("notes_cli.cli")

EXAMPLES = """примеры:
  python main.py -i data/notes.json --mode process --tag python
  python main.py -i data/notes.json --mode analyze --keyword проект -v
  python main.py -i data/notes.json --mode stats --after-date 2026-11-01
  python main.py -i data/notes.json --newest-first --compact

коды выхода:
  0 - успех, 1 - ошибка чтения файла, 2 - ошибка записи файла,
  3 - неверный формат данных
"""


def date_type(text: str) -> str:
    """Проверяет, что строка - дата в формате ГГГГ-ММ-ДД."""
    try:
        datetime.strptime(text, "%Y-%m-%d")
    except ValueError:
        raise argparse.ArgumentTypeError(
            f"'{text}' - неверная дата, нужен формат ГГГГ-ММ-ДД")
    return text


def parse_args() -> argparse.Namespace:
    """Разбирает аргументы командной строки."""
    parser = argparse.ArgumentParser(
        prog="main.py",
        description="Утилита для поиска и анализа заметок из JSON-файла.",
        epilog=EXAMPLES,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "-i", "--input", type=str, required=True,
        help="путь к входному JSON-файлу с заметками")
    parser.add_argument(
        "-o", "--output", type=str, default="data/output.json",
        help="путь к выходному файлу (по умолчанию: %(default)s)")
    parser.add_argument(
        "-m", "--mode", choices=["process", "analyze", "stats"],
        default="process",
        help="режим работы: process - фильтры, сортировка по дате и "
             "запись в файл, analyze - то же через записную книжку с "
             "историей операций, stats - статистика (по умолчанию: "
             "%(default)s)")
    parser.add_argument(
        "-v", "--verbose", action="store_true",
        help="подробный вывод: показывать DEBUG-сообщения в консоли")
    parser.add_argument(
        "--tag", type=str, default=None,
        help="оставить только заметки с этим тегом")
    parser.add_argument(
        "--keyword", type=str, default=None,
        help="оставить заметки, где слово есть в названии или тексте")
    parser.add_argument(
        "--after-date", type=date_type, default=None,
        help="оставить заметки, созданные начиная с даты (ГГГГ-ММ-ДД, "
             "включительно)")
    parser.add_argument(
        "--newest-first", action="store_true",
        help="сортировать заметки по дате от новых к старым "
             "(по умолчанию от старых к новым)")
    parser.add_argument(
        "--compact", action="store_true",
        help="записать результат JSON без отступов (быстрее на больших "
             "данных)")
    return parser.parse_args()


def build_filters(args: argparse.Namespace) -> list:
    """Собирает фильтры из фабрик по заданным аргументам."""
    filters = []
    if args.tag is not None:
        filters.append(create_tag_filter(args.tag))
    if args.keyword is not None:
        filters.append(create_keyword_search(args.keyword))
    if args.after_date is not None:
        filters.append(create_date_filter(args.after_date))
    return filters


def print_notes(book: NoteBook) -> None:
    """Печатает заметки: название, дату, теги и текст."""
    for note in book:
        tags = ", ".join(note["tags"])
        print(f"{note['created_at']}  {note['title']}  [{tags}]")
        print("    " + note["content"])


def mode_process(book: NoteBook, args: argparse.Namespace,
                 output_path: Path) -> None:
    """Режим process: фильтры, сортировка по дате, запись в файл."""
    filters = build_filters(args)
    if not filters:
        logger.warning("Фильтры не заданы - выполняю только сортировку")
    for operation in filters:
        logger.debug("Добавлен в конвейер: " + operation.__name__)
    sorter = create_date_sorter(args.newest_first)
    pipeline = NotePipeline(filters + [sorter])
    result = NoteBook(pipeline.process(book.notes))
    logger.info(f"Конвейер выполнен: было {len(book)}, стало {len(result)}")
    result.save(output_path, compact=args.compact)
    logger.info(f"Результат сохранён: {output_path} ({len(result)} заметок)")


def mode_analyze(book: NoteBook, args: argparse.Namespace) -> None:
    """Режим analyze: применяет операции через записную книжку."""
    filters = build_filters(args)
    if not filters:
        logger.warning("Фильтры не заданы - выполняю только сортировку")
    for operation in filters + [create_date_sorter(args.newest_first)]:
        book(operation)
        logger.debug(f"Применена операция '{operation.__name__}': "
                     f"заметок {len(book)}")
    print(book)
    print("История операций:", book.history())
    print_notes(book)


def mode_stats(book: NoteBook, args: argparse.Namespace) -> None:
    """Режим stats: фильтры и статистика по заметкам."""
    for operation in build_filters(args):
        book(operation)
        logger.debug(f"Применена операция '{operation.__name__}': "
                     f"заметок {len(book)}")
    notes = book.notes
    print("Количество заметок:", len(book))
    if len(book) == 0:
        print("Данных для статистики нет")
        return

    duplicates = find_duplicates(notes)
    print("Дубликаты по названию:")
    if not duplicates:
        print("  нет")
    for title in duplicates:
        print(f"  {title}: {duplicates[title]} шт.")

    groups = group_by_tag(notes)
    print("Группировка по тегам:")
    for tag in sorted(groups):
        print(f"  {tag}: {', '.join(groups[tag])}")

    dates = date_stats(notes)
    print("Статистика по датам:")
    print("  самая старая:", dates["oldest"])
    print("  самая новая:", dates["newest"])
    print("  дней между ними:", dates["days_between"])
    for month in sorted(dates["by_month"]):
        print(f"  {month}: {dates['by_month'][month]} шт.")


def fail(message: str, code: int) -> int:
    """Пишет ошибку в лог (консоль и файл) и возвращает код выхода."""
    logger.error(message)
    return code


def main() -> int:
    """Главная функция. Возвращает код выхода (0 - успех)."""
    args = parse_args()
    setup_logging(LOG_FILE, args.verbose)
    logger.info(f"Запуск notes-cli v{__version__}")
    logger.debug(f"Аргументы: {vars(args)}")

    input_path = Path(args.input)
    output_path = Path(args.output)

    try:
        book = NoteBook.from_json(input_path)
    except FileNotFoundError:
        return fail(f"файл не найден: {input_path}", 1)
    except IsADirectoryError:
        return fail(f"это папка, а не файл: {input_path}", 1)
    except PermissionError:
        return fail(f"нет прав на чтение файла: {input_path}", 1)
    except ValueError as error:
        return fail(f"неверный формат файла {input_path}: {error}", 3)
    except OSError as error:
        return fail(f"не удалось прочитать файл {input_path}: {error}", 1)
    logger.info(f"Загружено заметок: {len(book)}")

    logger.debug(f"Режим работы: {args.mode}")
    if args.mode == "process":
        try:
            mode_process(book, args, output_path)
        except PermissionError:
            return fail(f"нет прав на запись: {output_path}", 2)
        except OSError as error:
            return fail(f"не удалось записать {output_path}: {error}", 2)
    elif args.mode == "analyze":
        mode_analyze(book, args)
    else:
        mode_stats(book, args)

    logger.debug("Завершено успешно (код 0)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
