"""Фабрики операций над списком заметок (замыкания).

Каждая фабрика принимает параметры и возвращает новую функцию, которая
помнит эти параметры. Заметка - словарь вида
{"title": "...", "content": "...", "tags": ["..."],
 "created_at": "ГГГГ-ММ-ДД"}.
Операция принимает список заметок и возвращает новый список.
"""

from typing import Callable

Operation = Callable[[list[dict]], list[dict]]


def create_tag_filter(tag: str) -> Operation:
    """Фабрика: оставляет только заметки с тегом tag."""

    def filter_by_tag(notes: list[dict]) -> list[dict]:
        result = []
        for note in notes:
            if tag in note.get("tags", []):
                result.append(note)
        return result

    filter_by_tag.__name__ = "тег '" + tag + "'"
    return filter_by_tag


def create_date_filter(after_date: str) -> Operation:
    """Фабрика: оставляет заметки, созданные начиная с даты after_date.

    Даты хранятся строками ГГГГ-ММ-ДД, поэтому их можно сравнивать
    как строки. Заметка с датой ровно after_date тоже проходит фильтр.
    """

    def filter_by_date(notes: list[dict]) -> list[dict]:
        result = []
        for note in notes:
            if note.get("created_at", "") >= after_date:
                result.append(note)
        return result

    filter_by_date.__name__ = "с даты " + after_date
    return filter_by_date


def create_keyword_search(keyword: str) -> Operation:
    """Фабрика: оставляет заметки, где слово есть в названии или тексте."""
    keyword = keyword.lower()  # приводим к нижнему регистру один раз

    def search_by_keyword(notes: list[dict]) -> list[dict]:
        result = []
        for note in notes:
            title = note.get("title", "").lower()
            content = note.get("content", "").lower()
            if keyword in title or keyword in content:
                result.append(note)
        return result

    search_by_keyword.__name__ = "слово '" + keyword + "'"
    return search_by_keyword


def create_date_sorter(reverse: bool = False) -> Operation:
    """Фабрика: сортирует заметки по дате создания.

    reverse=False - старые заметки первыми, reverse=True - новые первыми.
    """

    def sort_by_date(notes: list[dict]) -> list[dict]:
        return sorted(notes, key=lambda note: note.get("created_at", ""),
                      reverse=reverse)

    if reverse:
        sort_by_date.__name__ = "сортировка по дате (новые первыми)"
    else:
        sort_by_date.__name__ = "сортировка по дате (старые первыми)"
    return sort_by_date


def create_pipeline(filters: list[Operation]) -> Operation:
    """Фабрика: возвращает функцию, применяющую операции слева направо."""
    filters = list(filters)

    def run_pipeline(notes: list[dict]) -> list[dict]:
        for operation in filters:
            notes = operation(notes)
        return notes

    return run_pipeline
