"""Тесты класса-конвейера Pipeline (ЛР 8)."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from tscli import Pipeline, create_moving_average


def points():
    return [
        {"date": "2026-12-01", "value": 20.5},
        {"date": "2026-12-02", "value": 22.0},
        {"date": "2026-12-03", "value": 19.8},
        {"date": "2026-12-04", "value": 21.3},
    ]


def keep_high(p):
    return [x for x in p if x["value"] >= 20.0]


def double(p):
    return [{**x, "value": x["value"] * 2} for x in p]


class TestPipeline(unittest.TestCase):
    def test_add_returns_self(self):
        pl = Pipeline()
        self.assertIs(pl.add(keep_high), pl)

    def test_run_order(self):
        result = Pipeline().add(double).add(keep_high)(points())
        self.assertEqual([p["value"] for p in result], [41.0, 44.0, 39.6, 42.6])

    def test_empty_pipeline(self):
        self.assertEqual(Pipeline()(points()), points())

    def test_empty_data(self):
        self.assertEqual(Pipeline().add(double)([]), [])

    def test_call_equals_run(self):
        pl = Pipeline().add(double).add(keep_high)
        self.assertEqual(pl(points()), pl.run(points()))

    def test_iter(self):
        pl = Pipeline().add(double).add(keep_high)
        self.assertEqual(len(list(pl)), 2)

    def test_len(self):
        self.assertEqual(len(Pipeline().add(double).add(keep_high)), 2)

    def test_str(self):
        self.assertIn("2 шагов", str(Pipeline().add(double).add(keep_high)))

    def test_no_mutation(self):
        original = points()
        Pipeline().add(double)(original)
        self.assertEqual(original[0]["value"], 20.5)

    def test_two_steps(self):
        result = Pipeline().add(keep_high).add(create_moving_average(2))(points())
        self.assertEqual([p["value"] for p in result], [20.5, 21.25, 21.65])


if __name__ == "__main__":
    unittest.main()
