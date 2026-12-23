"""Настройка логирования проекта."""

import logging
from pathlib import Path


def setup_logging(log_file: Path, verbose: bool = False) -> logging.Logger:
    """Настраивает логирование в консоль и файл.

    Args:
        log_file: путь к файлу лога
        verbose: если True - уровень DEBUG в консоли, иначе INFO

    Returns:
        Настроенный логгер
    """
    logger = logging.getLogger("notes_cli")
    logger.setLevel(logging.DEBUG)

    # убираем старые обработчики, чтобы при повторном вызове не было дублей
    for old_handler in list(logger.handlers):
        logger.removeHandler(old_handler)
        old_handler.close()

    # уровень для консоли
    console_level = logging.DEBUG if verbose else logging.INFO

    # форматтер
    formatter = logging.Formatter(
        "[%(asctime)s] [%(levelname)s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # обработчик для консоли
    console_handler = logging.StreamHandler()
    console_handler.setLevel(console_level)
    console_handler.setFormatter(formatter)

    # обработчик для файла
    log_file.parent.mkdir(parents=True, exist_ok=True)
    file_handler = logging.FileHandler(log_file, mode="a", encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)  # в файл пишем всё
    file_handler.setFormatter(formatter)

    logger.addHandler(console_handler)
    logger.addHandler(file_handler)
    return logger
