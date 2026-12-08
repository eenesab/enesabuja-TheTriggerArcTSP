import unittest
from src.loader import load_instance
from src.evaluator import tour_cost, nodes_to_arcs, is_valid
from src.localsearch import tour_cost_fast


class ExampleCosts(unittest.TestCase):
    def test_both_competition_tours(self):
        inst = load_instance("data/example.txt")
        for nodes, expected in (([0, 2, 1, 4, 3], 71), ([0, 3, 2, 1, 4], 62)):
            with self.subTest(nodes=nodes):
                arcs = nodes_to_arcs(inst, nodes)
                self.assertTrue(is_valid(inst, arcs))
                self.assertEqual(tour_cost(inst, arcs), expected)
                self.assertEqual(tour_cost_fast(inst, arcs), expected)
