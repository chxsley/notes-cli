"""Профилирование notes-cli (cProfile, timeit, сравнение режимов).

Запуск из корня проекта:
    python profiling/profile_project.py

Что делает скрипт:
1. cProfile: профилирует полный запуск main.main() в режиме process
   на большом наборе заметок;
2. timeit: измеряет время 1000 вызовов функций проекта;
3. сравнивает время режимов process, process --compact, analyze, stats;
4. сравнивает запись JSON с отступами и без (оптимизация --compact).
"""

import cProfile
import io
import json
import pstats
import random
import subprocess
import sys
import tempfile
import timeit
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from time import perf_counter

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))
sys.path.insert(0, str(BASE_DIR / "src"))

import main  # noqa: E402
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
    create_pipeline,
    create_tag_filter,
)

NOTES_COUNT = 20000
TAGS = ["python", "учёба", "работа", "дом", "идеи", "книги", "здоровье"]
WORDS = ["проект", "тест", "код", "лабораторная", "отчёт", "встреча",
         "покупки", "книга", "идея", "задача", "срок", "план"]
LOG_FILE = BASE_DIR / "data" / "app.log"
TEMP_DIR = Path(tempfile.gettempdir())


def make_notes(count: int) -> list[dict]:
    """Создаёт список из count случайных заметок."""
    random.seed(1)
    notes = []
    for number in range(count):
        content = " ".join(random.choices(WORDS, k=random.randint(6, 25)))
        notes.append({
            "title": "Заметка " + str(random.randint(1, count // 2)),
            "content": content,
            "tags": random.sample(TAGS, k=random.randint(1, 3)),
            "created_at": f"2026-{random.randint(1, 12):02d}-"
                          f"{random.randint(1, 28):02d}",
        })
    return notes


def profile_main(input_file: Path) -> None:
    """cProfile: полный запуск main.main() в режиме process."""
    print("=" * 70)
    print(f"1. cProfile: main.main(), режим process, {NOTES_COUNT} заметок")
    print("=" * 70)
    output_file = str(TEMP_DIR / "notes_out.json")
    sys.argv = ["main.py", "-i", str(input_file), "-o", output_file,
                "--tag", "python", "--keyword", "проект",
                "--after-date", "2026-03-01", "--newest-first"]
    profiler = cProfile.Profile()
    with redirect_stderr(io.StringIO()), redirect_stdout(io.StringIO()):
        profiler.enable()
        main.main()
        profiler.disable()

    stream = io.StringIO()
    stats = pstats.Stats(profiler, stream=stream).strip_dirs()
    stats.sort_stats("cumulative").print_stats(12)
    print("--- топ по cumulative (накопленное время) ---")
    print(stream.getvalue())

    stream = io.StringIO()
    stats = pstats.Stats(profiler, stream=stream).strip_dirs()
    stats.sort_stats("tottime").print_stats(5)
    print("--- топ-5 по tottime (собственное время функции) ---")
    print(stream.getvalue())


def run_timeit() -> None:
    """timeit: 1000 вызовов функций проекта на наборе из 10 заметок."""
    print("=" * 70)
    print("2. timeit: 1000 вызовов на наборе из 10 заметок")
    print("=" * 70)
    notes = NoteBook.from_json(BASE_DIR / "data" / "notes.json").notes
    pipeline = create_pipeline([
        create_tag_filter("python"),
        create_keyword_search("проект"),
        create_date_filter("2026-11-01"),
        create_date_sorter(),
    ])
    checks = [
        ("create_tag_filter", lambda: create_tag_filter("python")(notes)),
        ("create_keyword_search",
         lambda: create_keyword_search("проект")(notes)),
        ("create_date_filter",
         lambda: create_date_filter("2026-11-01")(notes)),
        ("create_date_sorter", lambda: create_date_sorter()(notes)),
        ("create_pipeline (4 операции)", lambda: pipeline(notes)),
        ("find_duplicates", lambda: find_duplicates(notes)),
        ("group_by_tag", lambda: group_by_tag(notes)),
        ("date_stats", lambda: date_stats(notes)),
    ]
    print(f"{'функция':<32} {'1000 вызовов, сек':>18} {'один вызов, мс':>15}")
    for name, call in checks:
        seconds = timeit.timeit(call, number=1000)
        print(f"{name:<32} {seconds:>18.4f} {seconds:>15.4f}")
    print()


def run_cli(arguments: list) -> float:
    """Запускает main.py отдельным процессом и возвращает время работы."""
    start = perf_counter()
    subprocess.run([sys.executable, str(BASE_DIR / "main.py")] + arguments,
                   capture_output=True)
    return perf_counter() - start


def compare_modes(input_file: Path) -> None:
    """Сравнение режимов утилиты (3 запуска каждого)."""
    print("=" * 70)
    print(f"3. Сравнение режимов (полный запуск, {NOTES_COUNT} заметок)")
    print("=" * 70)
    output_file = str(TEMP_DIR / "notes_out.json")
    filters = ["--tag", "python", "--keyword", "проект"]
    modes = [
        ("process", ["-m", "process", "-o", output_file] + filters),
        ("process --compact",
         ["-m", "process", "-o", output_file, "--compact"] + filters),
        ("process без фильтров (запись всех заметок)",
         ["-m", "process", "-o", output_file]),
        ("process --compact без фильтров",
         ["-m", "process", "-o", output_file, "--compact"]),
        ("analyze", ["-m", "analyze"] + filters),
        ("stats", ["-m", "stats"]),
    ]
    print(f"{'режим':<46} {'мин, сек':>9} {'среднее, сек':>13}")
    for name, extra in modes:
        times = []
        for _ in range(3):
            times.append(run_cli(["-i", str(input_file)] + extra))
        print(f"{name:<46} {min(times):>9.3f} {sum(times) / 3:>13.3f}")

    times = []
    for _ in range(3):
        times.append(run_cli(["-i", str(BASE_DIR / "data" / "notes.json"),
                              "-m", "stats"]))
    print(f"{'stats на 10 заметках (запуск Python и импорты)':<46} "
          f"{min(times):>9.3f}")
    print()


def compare_save(notes: list[dict]) -> None:
    """Сравнение записи JSON с отступами и без (оптимизация --compact)."""
    print("=" * 70)
    print(f"4. Оптимизация: запись {NOTES_COUNT} заметок в JSON (save)")
    print("=" * 70)
    book = NoteBook(notes)
    path = TEMP_DIR / "notes_save_test.json"
    with_indent = timeit.timeit(lambda: book.save(path), number=5) / 5
    compact = timeit.timeit(
        lambda: book.save(path, compact=True), number=5) / 5
    path.unlink()
    print(f"с отступами (indent=2): {with_indent:.4f} сек")
    print(f"компактно (--compact):  {compact:.4f} сек")
    print(f"ускорение: в {with_indent / compact:.1f} раз")
    print()


def main_profile() -> None:
    """Готовит данные, запускает все замеры и чистит за собой."""
    log_size = LOG_FILE.stat().st_size if LOG_FILE.exists() else 0
    input_file = TEMP_DIR / "notes_big_input.json"
    notes = make_notes(NOTES_COUNT)
    input_file.write_text(json.dumps(notes, ensure_ascii=False),
                          encoding="utf-8")
    try:
        profile_main(input_file)
        run_timeit()
        compare_modes(input_file)
        compare_save(notes)
    finally:
        input_file.unlink()
        # убираем из app.log записи, которые добавило профилирование
        if LOG_FILE.exists():
            with LOG_FILE.open("r+b") as file:
                file.truncate(log_size)


if __name__ == "__main__":
    main_profile()
