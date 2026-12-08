import unittest
from src.loader import load_instance
from src.evaluator import tour_cost, is_valid
from src.algorithms import nearest_neighbour


class ExampleConstruction(unittest.TestCase):
    def test_valid_baseline(self):
        inst = load_instance("data/example.txt")
        route = nearest_neighbour(inst)
        self.assertTrue(is_valid(inst, route))
        self.assertEqual(tour_cost(inst, route), 71)
