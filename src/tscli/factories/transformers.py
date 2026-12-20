"""Фабрики-замыкания (ЛР 8): фильтры и преобразователи временных рядов."""

import logging
from datetime import date, datetime
from typing import Callable, List, Optional

logger = logging.getLogger("tscli.factories")

Point = dict
Points = List[Point]


def parse_date(value) -> Optional[date]:
    """Преобразует строку YYYY-MM-DD в date; пустое значение -> None."""
    if value in (None, ""):
        return None
    return datetime.strptime(str(value), "%Y-%m-%d").date()


def create_date_range_filter(start=None, end=None) -> Callable[[Points], Points]:
    """Фабрика фильтра по диапазону дат [start, end] включительно."""
    start_d, end_d = parse_date(start), parse_date(end)
    logger.debug("Создан фильтр дат: start=%s, end=%s", start_d, end_d)

    def date_filter(points: Points) -> Points:
        result = []
        for p in points:
            try:
                d = parse_date(p.get("date"))
            except ValueError:
                logger.debug("Пропущена точка с некорректной датой: %r", p)
                continue
            if d is None:
                continue
            if start_d is not None and d < start_d:
                continue
            if end_d is not None and d > end_d:
                continue
            result.append(p)
        logger.debug("[date_range_filter] осталось точек: %d", len(result))
        return result

    return date_filter


def create_value_threshold_filter(min_value=None, max_value=None) -> Callable[[Points], Points]:
    """Фабрика фильтра по порогам значения: оставляет точки в [min_value, max_value]."""

    def threshold_filter(points: Points) -> Points:
        result = []
        for p in points:
            try:
                v = float(p.get("value"))
            except (TypeError, ValueError):
                logger.debug("Пропущена точка без числа: %r", p)
                continue
            if min_value is not None and v < min_value:
                continue
            if max_value is not None and v > max_value:
                continue
            result.append(p)
        logger.debug("[value_threshold_filter] осталось точек: %d", len(result))
        return result

    return threshold_filter


def create_moving_average(window_size: int = 3) -> Callable[[Points], Points]:
    """Фабрика сглаживания скользящим средним с окном window_size."""
    if window_size < 1:
        raise ValueError("window_size должен быть целым числом >= 1")
    logger.debug("Создано сглаживание с окном %d", window_size)

    def moving_average(points: Points) -> Points:
        if window_size == 1 or not points:
            return list(points)
        values = [float(p.get("value", 0.0)) for p in points]
        result = []
        for i, point in enumerate(points):
            window = values[max(0, i - window_size + 1): i + 1]
            result.append({**point, "value": round(sum(window) / len(window), 4)})
        logger.debug("[moving_average] окно=%d, точек=%d", window_size, len(result))
        return result

    return moving_average


def create_pipeline(transforms) -> Callable[[Points], Points]:
    """Фабрика конвейера: применяет шаги по очереди слева направо."""

    def run_pipeline(points: Points) -> Points:
        current = list(points)
        for step in transforms:
            current = step(current)
        logger.debug("[pipeline] обработано точек: %d", len(current))
        return current

    return run_pipeline
