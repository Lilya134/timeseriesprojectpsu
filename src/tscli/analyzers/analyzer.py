"""Класс TimeSeries — ядро проекта (ЛР 7 и ЛР 9)."""

import csv
import json
import logging
from pathlib import Path
from typing import Iterable, List

from tscli.decorators import count_calls, log_calls, measure_time

logger = logging.getLogger("tscli.analyzer")


class TimeSeries:
    """Временной ряд из точек вида {"date": "YYYY-MM-DD", "value": float}."""

    def __init__(self, points: Iterable[dict] = None):
        """Создаёт ряд и приводит каждую точку к формату date=str, value=float."""
        self._points: List[dict] = []
        self._history: List[str] = []
        for p in points or []:
            if not isinstance(p, dict) or "date" not in p or "value" not in p:
                raise ValueError(f"Точка без полей date/value: {p!r}")
            self._points.append({"date": str(p["date"]), "value": float(p["value"])})
        if self._points:
            self._history.append(f"создан ряд из {len(self._points)} точек")

    # ---------- ЛР 9: альтернативные конструкторы ----------

    @classmethod
    def from_json(cls, path) -> "TimeSeries":
        """Загружает ряд из JSON-файла со списком словарей."""
        p = Path(path)
        if not p.is_file():
            raise FileNotFoundError(f"Файл не найден: {p}")
        try:
            with p.open("r", encoding="utf-8") as f:
                data = json.load(f)
        except json.JSONDecodeError as exc:
            raise ValueError(f"Некорректный JSON в {p}: {exc}") from exc
        if not isinstance(data, list):
            raise ValueError("Ожидался JSON-массив точек, получен другой тип")
        logger.debug("from_json: загружено %d точек из %s", len(data), p)
        return cls(data)

    @classmethod
    def from_csv(cls, path) -> "TimeSeries":
        """Загружает ряд из CSV-файла с заголовком date,value."""
        p = Path(path)
        if not p.is_file():
            raise FileNotFoundError(f"Файл не найден: {p}")
        points = []
        try:
            with p.open("r", encoding="utf-8", newline="") as f:
                for row in csv.DictReader(f):
                    points.append({"date": row["date"], "value": row["value"]})
        except (KeyError, csv.Error) as exc:
            raise ValueError(f"Некорректный CSV в {p}: {exc}") from exc
        logger.debug("from_csv: загружено %d точек из %s", len(points), p)
        return cls(points)

    # ---------- ЛР 7: магические методы ----------

    def __len__(self) -> int:
        return len(self._points)

    def __str__(self) -> str:
        n = len(self._points)
        if n == 0:
            return "TimeSeries(<пусто>)"
        return (
            f"TimeSeries({n} точек: {self._points[0]['date']} ... "
            f"{self._points[-1]['date']})"
        )

    def __getitem__(self, index):
        return self._points[index]

    def __iter__(self):
        return iter(self._points)

    def __call__(self, transforms: Iterable) -> "TimeSeries":
        """Применяет конвейер к ряду: ts([filter, smooth]) -> новый TimeSeries."""
        transforms = list(transforms)
        logger.debug("__call__: шагов конвейера = %d", len(transforms))
        current = list(self._points)
        for step in transforms:
            current = step(current)
        return TimeSeries(current)

    # ---------- бизнес-функции предметной области ----------

    def values(self) -> List[float]:
        """Возвращает список значений ряда."""
        return [p["value"] for p in self._points]

    @measure_time
    def stats(self) -> dict:
        """Среднее, минимум, максимум, количество точек и тренд."""
        vals = self.values()
        if not vals:
            return {"count": 0, "mean": None, "min": None, "max": None,
                    "trend": "нет данных"}
        return {
            "count": len(vals),
            "mean": round(sum(vals) / len(vals), 4),
            "min": min(vals),
            "max": max(vals),
            "trend": self.trend(),
        }

    def trend(self) -> str:
        """Тренд: сравнивает среднее первой и второй половины ряда."""
        vals = self.values()
        if len(vals) < 2:
            return "нет данных"
        mid = len(vals) // 2
        first = sum(vals[:mid]) / len(vals[:mid])
        second = sum(vals[mid:]) / len(vals[mid:])
        if second > first * 1.01:
            return "рост"
        if second < first * 0.99:
            return "падение"
        return "стабильно"

    def group_by_month(self) -> dict:
        """Группировка средних значений по месяцам (YYYY-MM -> среднее)."""
        groups = {}
        for p in self._points:
            groups.setdefault(p["date"][:7], []).append(p["value"])
        return {m: round(sum(v) / len(v), 4) for m, v in sorted(groups.items())}

    @count_calls
    def record_history(self, action: str) -> None:
        """Добавляет запись в историю операций с рядом."""
        self._history.append(action)

    @property
    def history(self) -> List[str]:
        """История операций (копия)."""
        return list(self._history)

    # ---------- сохранение ----------

    @log_calls
    def save_json(self, path) -> None:
        """Сохраняет точки в JSON (создаёт родительские каталоги)."""
        p = Path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        with p.open("w", encoding="utf-8") as f:
            json.dump(self._points, f, ensure_ascii=False, indent=2)
        logger.info("Сохранено %d точек в %s", len(self._points), p)

    @log_calls
    def save_csv(self, path) -> None:
        """Сохраняет точки в CSV с заголовком date,value."""
        p = Path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        with p.open("w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["date", "value"])
            for point in self._points:
                writer.writerow([point["date"], point["value"]])
        logger.info("Сохранено %d точек в %s", len(self._points), p)
