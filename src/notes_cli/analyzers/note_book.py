"""Класс NoteBook: хранит заметки и применяет к ним операции."""

import json
import logging
from datetime import date
from pathlib import Path
from typing import Callable

from ..decorators import log_calls

logger = logging.getLogger(__name__)

TEXT_FIELDS = ("title", "content", "created_at")


def is_valid_date(text: str) -> bool:
    """Проверяет, что строка - существующая дата в формате ГГГГ-ММ-ДД.

    Вместо медленного datetime.strptime используем date.fromisoformat
    (он написан на C) и заранее проверяем положение дефисов.
    """
    if len(text) != 10 or text[4] != "-" or text[7] != "-":
        return False
    try:
        date.fromisoformat(text)
    except ValueError:
        return False
    return True


def validate_notes(data) -> None:
    """Проверяет, что data - список заметок нужного формата.

    Бросает ValueError с понятным сообщением, если формат неверный.
    """
    if not isinstance(data, list):
        raise ValueError("ожидался список заметок (JSON-массив)")
    for number, note in enumerate(data, start=1):
        if not isinstance(note, dict):
            raise ValueError(f"элемент №{number} не является объектом")
        for field in TEXT_FIELDS:
            if not isinstance(note.get(field), str):
                raise ValueError(
                    f"в заметке №{number} поле '{field}' должно быть строкой")
        tags = note.get("tags")
        if not isinstance(tags, list):
            raise ValueError(
                f"в заметке №{number} поле 'tags' должно быть списком")
        for tag in tags:
            if not isinstance(tag, str):
                raise ValueError(
                    f"в заметке №{number} теги должны быть строками")
        if not is_valid_date(note["created_at"]):
            raise ValueError(
                f"в заметке №{number} дата '{note['created_at']}' "
                f"не в формате ГГГГ-ММ-ДД")


class NoteBook:
    """Записная книжка: хранит заметки и историю применённых операций."""

    def __init__(self, notes: list[dict]):
        """Создаёт записную книжку; список заметок копируется."""
        self._notes = list(notes)
        self._history = []

    @classmethod
    def from_notes_list(cls, notes: list[dict]) -> "NoteBook":
        """Альтернативный конструктор: из готового списка заметок.

        Формат заметок проверяется, при ошибке бросается ValueError.
        """
        validate_notes(notes)
        return cls(notes)

    @classmethod
    @log_calls
    def from_json(cls, path: Path) -> "NoteBook":
        """Альтернативный конструктор: из JSON-файла.

        Исключения (нет файла, нет прав, битый JSON) не ловит: их
        обрабатывает вызывающий код. Пустой файл даёт пустую книжку.
        """
        path = Path(path)
        if path.is_dir():
            raise IsADirectoryError(str(path))
        text = path.read_text(encoding="utf-8")
        if text.strip() == "":
            logger.warning("Файл пустой, работаю с пустым списком")
            return cls([])
        return cls.from_notes_list(json.loads(text))

    def __call__(self, operation: Callable) -> "NoteBook":
        """Применяет операцию к заметкам и записывает её имя в историю."""
        self._notes = operation(self._notes)
        self._history.append(operation.__name__)
        return self

    def __len__(self) -> int:
        return len(self._notes)

    def __iter__(self):
        return iter(self._notes)

    def __str__(self) -> str:
        if len(self._notes) == 0:
            return "Заметок нет"
        titles = []
        for note in self._notes[:3]:
            titles.append(note["title"])
        text = ", ".join(titles)
        if len(self._notes) > 3:
            text += ", ..."
        return "Заметок: " + str(len(self._notes)) + " (" + text + ")"

    @property
    def notes(self) -> list[dict]:
        """Копия списка заметок (изменить внутренний список нельзя)."""
        return list(self._notes)

    def history(self) -> list[str]:
        """Список имён применённых операций."""
        return list(self._history)

    def save(self, path: Path, compact: bool = False) -> None:
        """Записывает заметки в JSON-файл, создавая папку при необходимости.

        compact=True записывает JSON без отступов: файл меньше,
        а запись быстрее.
        """
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        indent = None if compact else 2
        text = json.dumps(self._notes, ensure_ascii=False, indent=indent)
        path.write_text(text, encoding="utf-8")
