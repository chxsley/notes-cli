"""Подпакет анализа заметок: записная книжка и статистика."""

from .note_book import NoteBook, validate_notes
from .stats import date_stats, find_duplicates, group_by_tag

__all__ = [
    "NoteBook",
    "date_stats",
    "find_duplicates",
    "group_by_tag",
    "validate_notes",
]
