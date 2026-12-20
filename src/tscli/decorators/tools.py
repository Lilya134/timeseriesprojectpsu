"""Декораторы (ЛР 8 + новые): логирование, подсчёт вызовов, время, кэш."""

import functools
import logging
import time

logger = logging.getLogger("tscli.decorators")


def log_calls(func):
    """Логирует каждый вызов функции и её результат на уровне DEBUG."""

    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        logger.debug("Вызов %s(args=%r, kwargs=%r)", func.__name__, args, kwargs)
        result = func(*args, **kwargs)
        logger.debug("%s -> %r", func.__name__, result)
        return result

    return wrapper


def count_calls(func):
    """Считает число вызовов функции: атрибут wrapper.calls, метод reset()."""

    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        wrapper.calls += 1
        logger.debug("%s вызвана %d-й раз", func.__name__, wrapper.calls)
        return func(*args, **kwargs)

    wrapper.calls = 0

    def reset():
        wrapper.calls = 0

    wrapper.reset = reset
    return wrapper


def measure_time(func):
    """НОВЫЙ декоратор: замеряет время выполнения и пишет его в лог (INFO)."""

    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        try:
            return func(*args, **kwargs)
        finally:
            elapsed = time.perf_counter() - start
            logger.info("%s выполнена за %.6f с", func.__name__, elapsed)

    return wrapper


def cache_result(func):
    """НОВЫЙ декоратор: кэширует результат по позиционным аргументам."""

    cache = {}

    @functools.wraps(func)
    def wrapper(*args):
        if args in cache:
            logger.debug("Кэш-попадание: %s%r", func.__name__, args)
            return cache[args]
        result = func(*args)
        cache[args] = result
        return result

    def cache_clear():
        cache.clear()

    wrapper.cache_clear = cache_clear
    return wrapper
