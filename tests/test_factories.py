"""Тесты фабрик-замыканий (ЛР 8) и граничных случаев."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from tscli.factories import (
    create_date_range_filter,
    create_moving_average,
    create_pipeline,
    create_value_threshold_filter,
)


def make_points():
    return [
        {"date": "2026-12-01", "value": 20.5},
        {"date": "2026-12-02", "value": 22.0},
        {"date": "2026-12-03", "value": 19.8},
        {"date": "2026-12-04", "value": 21.3},
    ]


class TestDateRangeFilter(unittest.TestCase):
    def test_filters_by_range(self):
        f = create_date_range_filter("2026-12-02", "2026-12-03")
        result = f(make_points())
        self.assertEqual([p["date"] for p in result], ["2026-12-02", "2026-12-03"])

    def test_open_boundaries(self):
        f = create_date_range_filter(start="2026-12-03")
        self.assertEqual(len(f(make_points())), 2)

    def test_empty_input(self):
        f = create_date_range_filter("2026-01-01", "2026-12-31")
        self.assertEqual(f([]), [])

    def test_skips_bad_dates(self):
        pts = [{"date": "неважно", "value": 1.0},
               {"date": "2026-12-02", "value": 2.0}]
        result = create_date_range_filter("2026-01-01", "2026-12-31")(pts)
        self.assertEqual(len(result), 1)


class TestThresholdFilter(unittest.TestCase):
    def test_min_only(self):
        f = create_value_threshold_filter(min_value=21.0)
        self.assertEqual(len(f(make_points())), 2)

    def test_both_bounds(self):
        f = create_value_threshold_filter(min_value=19.9, max_value=22.0)
        result = f(make_points())
        self.assertEqual([p["value"] for p in result], [20.5, 22.0, 21.3])

    def test_skips_non_numeric(self):
        pts = [{"date": "2026-12-01", "value": "abc"},
               {"date": "2026-12-02", "value": 5.0}]
        self.assertEqual(len(create_value_threshold_filter(min_value=0)(pts)), 1)

    def test_empty(self):
        self.assertEqual(create_value_threshold_filter(min_value=0)([]), [])


class TestMovingAverage(unittest.TestCase):
    def test_basic(self):
        result = create_moving_average(2)(make_points())
        self.assertEqual([p["value"] for p in result],
                         [20.5, 21.25, 20.9, 20.55])

    def test_input_not_mutated(self):
        pts = make_points()
        create_moving_average(3)(pts)
        self.assertEqual(pts[0]["value"], 20.5)

    def test_window_one(self):
        result = create_moving_average(1)(make_points())
        self.assertEqual([p["value"] for p in result], [20.5, 22.0, 19.8, 21.3])

    def test_invalid_window(self):
        with self.assertRaises(ValueError):
            create_moving_average(0)


class TestPipelineFactory(unittest.TestCase):
    def test_order(self):
        pipe = create_pipeline([
            create_value_threshold_filter(min_value=20.0),
            create_moving_average(2),
        ])
        result = pipe(make_points())
        self.assertEqual([p["value"] for p in result], [20.5, 21.25, 21.65])


if __name__ == "__main__":
    unittest.main()
