import unittest

from src.evaluator import is_valid, tour_cost
from src.loader import load_instance
from src.localsearch import tour_cost_fast


class TourValidationTests(unittest.TestCase):
    def test_known_routes_and_malformed_ids(self):
        inst = load_instance("data/example.txt")
        self.assertEqual(tour_cost(inst, [0, 3, 2, 7, 4]), 71)
        self.assertEqual(tour_cost(inst, [1, 5, 3, 2, 6]), 62)
        for route in ([0, -5, 2, 7, 4], [0, 8, 2, 7, 4], [False, 3, 2, 7, 4],
                      [0, 3.0, 2, 7, 4], [0, 3, 2, 6], [1, 4, 0, 3, 2], None):
            with self.subTest(route=route):
                self.assertFalse(is_valid(inst, route))
                for scorer in (tour_cost, tour_cost_fast):
                    with self.assertRaises(ValueError):
                        scorer(inst, route)
