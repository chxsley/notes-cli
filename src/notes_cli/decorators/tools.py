"""Декораторы: логирование вызовов, подсчёт вызовов, замер времени."""

import functools
import logging
import time
from typing import Callable

logger = logging.getLogger(__name__)


def log_calls(func: Callable) -> Callable:
    """Декоратор: пишет в лог (DEBUG) имя, аргументы и результат вызова."""

    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        logger.debug("Вызов '" + func.__name__ + "' с аргументами "
                     + str(args))
        result = func(*args, **kwargs)
        logger.debug("Результат '" + func.__name__ + "': " + str(result))
        return result

    return wrapper


def count_calls(func: Callable) -> Callable:
    """Декоратор: считает вызовы, счётчик лежит в func.call_count."""

    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        wrapper.call_count += 1
        return func(*args, **kwargs)

    wrapper.call_count = 0
    return wrapper


def measure_time(func: Callable) -> Callable:
    """Декоратор: пишет в лог (DEBUG), сколько секунд работала функция."""

    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = func(*args, **kwargs)
        elapsed = time.perf_counter() - start
        logger.debug(f"'{func.__name__}' выполнена за {elapsed:.6f} сек")
        return result

    return wrapper
