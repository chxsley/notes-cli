"""Функции анализа заметок: дубликаты, группировка по тегам, даты."""

from datetime import date

from ..decorators import measure_time


def find_duplicates(notes: list[dict]) -> dict[str, int]:
    """Ищет заметки с одинаковым названием (без учёта регистра).

    Возвращает словарь {название: сколько раз встретилось} только для
    названий, которые повторяются.
    """
    counts = {}
    names = {}
    for note in notes:
        key = note["title"].strip().lower()
        counts[key] = counts.get(key, 0) + 1
        if key not in names:
            names[key] = note["title"]

    duplicates = {}
    for key, count in counts.items():
        if count > 1:
            duplicates[names[key]] = count
    return duplicates


def group_by_tag(notes: list[dict]) -> dict[str, list[str]]:
    """Группирует заметки по тегам: {тег: [названия заметок]}."""
    groups = {}
    for note in notes:
        for tag in note["tags"]:
            if tag not in groups:
                groups[tag] = []
            groups[tag].append(note["title"])
    return groups


@measure_time
def date_stats(notes: list[dict]) -> dict:
    """Статистика по датам создания.

    Возвращает самую старую и самую новую даты, число дней между ними и
    количество заметок по месяцам. Для пустого списка значения None.
    """
    stats = {"oldest": None, "newest": None, "days_between": None,
             "by_month": {}}
    if len(notes) == 0:
        return stats

    oldest = notes[0]["created_at"]
    newest = notes[0]["created_at"]
    for note in notes:
        created = note["created_at"]
        if created < oldest:
            oldest = created
        if created > newest:
            newest = created
        month = created[:7]
        stats["by_month"][month] = stats["by_month"].get(month, 0) + 1

    first = date.fromisoformat(oldest)
    last = date.fromisoformat(newest)
    stats["oldest"] = oldest
    stats["newest"] = newest
    stats["days_between"] = (last - first).days
    return stats
