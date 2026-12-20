"""Пакет tscli — консольная утилита анализа временных рядов."""

from tscli.analyzers.analyzer import TimeSeries
from tscli.pipeline.processor import Pipeline
from tscli.factories.transformers import (
    create_date_range_filter,
    parse_date,
    create_value_threshold_filter,
    create_moving_average,
    create_pipeline,
)
from tscli.decorators import (
    cache_result, count_calls, log_calls, measure_time,
)
from tscli.logger import setup_logging

__all__ = [
    "TimeSeries", "Pipeline",
    "create_date_range_filter", "create_value_threshold_filter",
    "create_moving_average", "create_pipeline",
    "cache_result", "count_calls", "log_calls", "measure_time",
    "setup_logging",
]
__version__ = "1.0.0"
