#!/usr/bin/env python3
"""CLI-утилита анализа временных рядов (точка входа, ЛР 10).

Предметная область: обработчик временных рядов (например, температур).
"""

import argparse
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from tscli import (
    TimeSeries,
    create_date_range_filter,
    parse_date,
    create_moving_average,
    create_value_threshold_filter,
    setup_logging,
)
from tscli.decorators import measure_time

EXIT_OK = 0        # успех
EXIT_FILE = 1      # файл не найден
EXIT_FORMAT = 2    # некорректный формат данных
EXIT_ARGS = 3      # некорректные аргументы


class TsParser(argparse.ArgumentParser):
    """Парсер, который при ошибках аргументов выходит с кодом EXIT_ARGS."""

    def error(self, message):
        self.exit(EXIT_ARGS, f"tscli: ошибка аргументов: {message}\n")


def build_parser() -> argparse.ArgumentParser:
    """Собирает парсер аргументов командной строки."""
    parser = TsParser(
        prog="tscli",
        description="Обработчик временных рядов: фильтрация, сглаживание, статистика.",
    )
    parser.add_argument("-i", "--input", required=True,
                        help="путь к входному файлу (.json или .csv)")
    parser.add_argument("-o", "--output", default="data/output.json",
                        help="путь к выходному файлу (по умолчанию data/output.json)")
    parser.add_argument("-m", "--mode", required=True,
                        choices=["process", "analyze", "stats"],
                        help="режим работы утилиты")
    parser.add_argument("-v", "--verbose", action="store_true",
                        help="подробный вывод (уровень логов DEBUG)")
    parser.add_argument("--start-date", default=None,
                        help="начало диапазона дат, YYYY-MM-DD")
    parser.add_argument("--end-date", default=None,
                        help="конец диапазона дат, YYYY-MM-DD")
    parser.add_argument("--min-value", type=float, default=None,
                        help="оставить только значения >= порога")
    parser.add_argument("--max-value", type=float, default=None,
                        help="оставить только значения <= порога")
    parser.add_argument("--window", type=int, default=1,
                        help="окно скользящего среднего (1 — не сглаживать)")
    parser.add_argument("--smooth-only", action="store_true",
                        help="применять сглаживание без фильтров (только для process)")
    return parser


def load_series(path: str) -> TimeSeries:
    """Загружает ряд из JSON или CSV по расширению файла."""
    suffix = Path(path).suffix.lower()
    if suffix == ".json":
        return TimeSeries.from_json(path)
    if suffix == ".csv":
        return TimeSeries.from_csv(path)
    raise ValueError(f"Неизвестный формат файла: {suffix} (нужен .json или .csv)")


def build_filters(args) -> list:
    """Собирает список шагов конвейера из аргументов CLI."""
    steps = []
    if not args.smooth_only:
        if args.start_date or args.end_date:
            steps.append(create_date_range_filter(args.start_date, args.end_date))
        if args.min_value is not None or args.max_value is not None:
            steps.append(create_value_threshold_filter(args.min_value, args.max_value))
    if args.window > 1:
        steps.append(create_moving_average(args.window))
    return steps


def validate_dates(parser, args) -> None:
    """Проверяет даты из CLI; при ошибке — код выхода 3."""
    for flag, attr in (("--start-date", "start_date"), ("--end-date", "end_date")):
        raw = getattr(args, attr)
        if raw in (None, ""):
            continue
        try:
            parse_date(raw)
        except ValueError as exc:
            parser.error(f"некорректная дата {flag}={raw!r}: {exc}")


@measure_time
def process(ts: TimeSeries, args) -> TimeSeries:
    """Режим process: фильтрация + сглаживание + сохранение результата."""
    steps = build_filters(args)
    logger = logging.getLogger("tscli.main")
    logger.debug("Шагов конвейера: %d", len(steps))
    result = ts(steps) if steps else TimeSeries(list(ts))
    result.record_history(f"режим process: шагов {len(steps)}")
    if str(args.output).lower().endswith(".csv"):
        result.save_csv(args.output)
    else:
        result.save_json(args.output)
    return result



def analyze(ts: TimeSeries, args) -> int:
    """Режим analyze: фильтрация + сводка по отфильтрованным данным."""
    steps = build_filters(args)
    filtered = ts(steps) if steps else ts
    print(f"После фильтрации точек: {len(filtered)}")
    for point in filtered:
        print(f"  {point['date']}  {point['value']:>10.2f}")
    s = filtered.stats()
    print(f"Среднее: {s['mean']} | мин: {s['min']} | макс: {s['max']} | тренд: {s['trend']}")
    return EXIT_OK


def stats(ts: TimeSeries) -> int:
    """Режим stats: полная статистика и группировка по месяцам."""
    s = ts.stats()
    print(f"Точек в ряду: {s['count']}")
    print(f"Среднее: {s['mean']} | минимум: {s['min']} | максимум: {s['max']}")
    print(f"Тренд: {s['trend']}")
    print("Средние по месяцам:")
    for month, value in ts.group_by_month().items():
        print(f"  {month}: {value}")
    return EXIT_OK


def main(argv=None) -> int:
    """Точка входа CLI. Возвращает код выхода 0/1/2/3."""
    parser = build_parser()
    args = parser.parse_args(argv)

    validate_dates(parser, args)

    setup_logging(verbose=args.verbose)
    logger = logging.getLogger("tscli.main")
    logger.info("Запуск: mode=%s, input=%s", args.mode, args.input)

    if args.window < 1:
        logger.error("Окно скользящего среднего должно быть >= 1, получено %d", args.window)
        print("Ошибка: --window должен быть целым числом >= 1", file=sys.stderr)
        return EXIT_ARGS

    try:
        ts = load_series(args.input)
    except FileNotFoundError as exc:
        logger.error("%s", exc)
        print(f"Ошибка: {exc}", file=sys.stderr)
        return EXIT_FILE
    except ValueError as exc:
        logger.error("%s", exc)
        print(f"Ошибка формата данных: {exc}", file=sys.stderr)
        return EXIT_FORMAT

    logger.info("Загружен ряд: %s", ts)

    if args.mode == "process":
        try:
            result = process(ts, args)
        except OSError as exc:
            logger.error("Не удалось записать результат: %s", exc)
            print(f"Ошибка записи: {exc}", file=sys.stderr)
            return EXIT_FILE
        except ValueError as exc:
            logger.error("%s", exc)
            print(f"Ошибка формата данных: {exc}", file=sys.stderr)
            return EXIT_FORMAT
        print(f"Готово: {result}")
        print(f"Результат сохранён в {args.output}")
    elif args.mode == "analyze":
        return analyze(ts, args)
    else:
        return stats(ts)

    return EXIT_OK
 
 
if __name__ == "__main__":
    sys.exit(main())
