"""Тесты класса TimeSeries: класс-методы, магические методы, бизнес-функции."""

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from tscli import TimeSeries, create_value_threshold_filter


def points():
    return [
        {"date": "2026-11-25", "value": 18.2},
        {"date": "2026-11-26", "value": 17.9},
        {"date": "2026-12-01", "value": 20.5},
        {"date": "2026-12-02", "value": 22.0},
        {"date": "2026-12-03", "value": 19.8},
        {"date": "2026-12-04", "value": 21.3},
        {"date": "2026-12-05", "value": 23.1},
        {"date": "2026-12-06", "value": 24.5},
        {"date": "2026-12-07", "value": 22.9},
    ]


def temp_file(suffix, content):
    f = tempfile.NamedTemporaryFile("w", suffix=suffix, delete=False, encoding="utf-8")
    f.write(content)
    f.close()
    return Path(f.name)


class TestFromJson(unittest.TestCase):
    def test_ok(self):
        p = temp_file(".json", json.dumps(points(), ensure_ascii=False))
        try:
            ts = TimeSeries.from_json(p)
            self.assertEqual(len(ts), 9)
            self.assertEqual(ts[0]["date"], "2026-11-25")
        finally:
            p.unlink()

    def test_nonexistent(self):
        with self.assertRaises(FileNotFoundError):
            TimeSeries.from_json("no_such_file.json")

    def test_invalid(self):
        p = temp_file(".json", "{не json")
        try:
            with self.assertRaises(ValueError):
                TimeSeries.from_json(p)
        finally:
            p.unlink()

    def test_not_list(self):
        p = temp_file(".json", '{"date": "2026-12-01"}')
        try:
            with self.assertRaises(ValueError):
                TimeSeries.from_json(p)
        finally:
            p.unlink()


class TestFromCsv(unittest.TestCase):
    def test_ok(self):
        csv_text = "date,value\n2026-12-01,20.5\n2026-12-02,22.0\n"
        p = temp_file(".csv", csv_text)
        try:
            ts = TimeSeries.from_csv(p)
            self.assertEqual(len(ts), 2)
            self.assertEqual(ts[1]["value"], 22.0)
        finally:
            p.unlink()

    def test_nonexistent(self):
        with self.assertRaises(FileNotFoundError):
            TimeSeries.from_csv("no_such_file.csv")

    def test_missing_column(self):
        p = temp_file(".csv", "date,temp\n2026-12-01,20.5\n")
        try:
            with self.assertRaises(ValueError):
                TimeSeries.from_csv(p)
        finally:
            p.unlink()


class TestMagicMethods(unittest.TestCase):
    def test_len_and_getitem(self):
        ts = TimeSeries(points())
        self.assertEqual(len(ts), 9)
        self.assertEqual(ts[0]["value"], 18.2)
        self.assertEqual(ts[-1]["date"], "2026-12-07")

    def test_str(self):
        ts = TimeSeries(points())
        self.assertIn("9 точек", str(ts))
        self.assertIn("2026-11-25", str(ts))

    def test_iter(self):
        dates = [p["date"] for p in TimeSeries(points())]
        self.assertEqual(len(dates), 9)

    def test_call_with_pipeline(self):
        ts = TimeSeries(points())
        result = ts([create_value_threshold_filter(min_value=21.0)])
        self.assertEqual(len(result), 5)


class TestStats(unittest.TestCase):
    def test_stats(self):
        ts = TimeSeries([{"date": "2026-12-01", "value": 10.0},
                         {"date": "2026-12-02", "value": 20.0}])
        s = ts.stats()
        self.assertEqual(s["count"], 2)
        self.assertEqual(s["mean"], 15.0)
        self.assertEqual(s["min"], 10.0)
        self.assertEqual(s["max"], 20.0)

    def test_stats_empty(self):
        s = TimeSeries([]).stats()
        self.assertEqual(s["count"], 0)
        self.assertIsNone(s["mean"])

    def test_trend_up(self):
        vals = [1.0, 1.0, 1.0, 1.0, 3.0, 3.0, 3.0, 3.0]
        ts = TimeSeries([{"date": f"2026-01-{i + 1:02d}", "value": v}
                         for i, v in enumerate(vals)])
        self.assertEqual(ts.trend(), "рост")

    def test_trend_down(self):
        vals = [3.0, 3.0, 3.0, 3.0, 1.0, 1.0, 1.0, 1.0]
        ts = TimeSeries([{"date": f"2026-01-{i + 1:02d}", "value": v}
                         for i, v in enumerate(vals)])
        self.assertEqual(ts.trend(), "падение")

    def test_group_by_month(self):
        g = TimeSeries(points()).group_by_month()
        self.assertEqual(set(g), {"2026-11", "2026-12"})
        self.assertEqual(g["2026-11"], 18.05)

    def test_save_roundtrip(self):
        ts = TimeSeries(points())
        with tempfile.TemporaryDirectory() as d:
            jp = Path(d) / "out.json"
            cp = Path(d) / "out.csv"
            ts.save_json(jp)
            ts.save_csv(cp)
            self.assertEqual(len(TimeSeries.from_json(jp)), 9)
            self.assertEqual(len(TimeSeries.from_csv(cp)), 9)


if __name__ == "__main__":
    unittest.main()
