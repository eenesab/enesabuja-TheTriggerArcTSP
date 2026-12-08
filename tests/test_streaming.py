import tempfile
import unittest
from pathlib import Path

from src.loader import load_instance
from src.evaluator import tour_cost


class InstanceTests(unittest.TestCase):
    def test_mismatched_relation_names_file_and_line(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bad.txt"
            path.write_text("2 2 1\n1 1 0 2\n0 0 1 1\n0 0 1 0 1 1 0 5\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "bad.txt:4: relation endpoints"):
                load_instance(path)

    def test_zero_trigger_cost_is_valid(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "zero.txt"
            path.write_text("2 2 1\n0 0 1 1\n1 1 0 4\n0 0 0 1 1 1 0 0.0\n", encoding="utf-8")
            self.assertEqual(tour_cost(load_instance(path), [0, 1]), 1)

    def test_out_of_order_arc_ids(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "ok.txt"
            path.write_text("2 2 1\n1 1 0 2\n0 0 1 1\n0 0 0 1 1 1 0 5\n", encoding="utf-8")
            self.assertEqual(tour_cost(load_instance(path), [0, 1]), 6)
