"""notes_cli - пакет для работы с заметками: поиск, фильтры, статистика."""

__version__ = "1.0.0"

from .analyzers import (
    NoteBook,
    date_stats,
    find_duplicates,
    group_by_tag,
    validate_notes,
)
from .decorators import count_calls, log_calls, measure_time
from .factories import (
    create_date_filter,
    create_date_sorter,
    create_keyword_search,
    create_pipeline,
    create_tag_filter,
)
from .pipeline import NotePipeline

__all__ = [
    "NoteBook",
    "NotePipeline",
    "count_calls",
    "create_date_filter",
    "create_date_sorter",
    "create_keyword_search",
    "create_pipeline",
    "create_tag_filter",
    "date_stats",
    "find_duplicates",
    "group_by_tag",
    "log_calls",
    "measure_time",
    "validate_notes",
    "__version__",
]
