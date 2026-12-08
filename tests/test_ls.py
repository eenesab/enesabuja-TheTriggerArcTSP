import unittest
from src.loader import load_instance
from src.evaluator import tour_cost, nodes_to_arcs, is_valid
from src.localsearch import local_search
from src.ils import iterated_local_search


class ExampleSearch(unittest.TestCase):
    def test_both_methods_find_the_small_optimum(self):
        inst = load_instance("data/example.txt")
        start = nodes_to_arcs(inst, [0, 2, 1, 4, 3])
        for method in (local_search, iterated_local_search):
            with self.subTest(method=method.__name__):
                arcs, objective, _ = method(inst, start, time_limit=0.2)
                self.assertTrue(is_valid(inst, arcs))
                self.assertEqual(objective, 62)
                self.assertEqual(tour_cost(inst, arcs), objective)
