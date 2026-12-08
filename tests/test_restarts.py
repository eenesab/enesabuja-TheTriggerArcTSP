import random
import time
import unittest
from src.algorithms import nearest_neighbour, random_start, reverse_adjacency
from src.evaluator import is_valid, tour_cost
from src.ils import multistart_ils
from src.loader import Instance, load_instance


class RestartTests(unittest.TestCase):
    def test_step_limit(self):
        inst = load_instance("data/example.txt")
        self.assertIsNone(nearest_neighbour(inst, total_steps=1))
        self.assertEqual(nearest_neighbour.last_info[0], 1)

    def test_generates_different_feasible_starts(self):
        n = 6
        arcs = [(u, v, 1) for u in range(n) for v in range(n) if u != v]
        out = [[i for i, arc in enumerate(arcs) if arc[0] == u] for u in range(n)]
        inst = Instance(n, arcs, {}, out)
        rev = reverse_adjacency(inst)
        starts = [random_start(inst, rev, random.Random(seed), time.perf_counter() + 1)
                  for seed in range(6)]
        self.assertTrue(all(is_valid(inst, route) for route in starts))
        self.assertGreater(len({tuple(route) for route in starts}), 1)

    def test_keeps_best_feasible_tour(self):
        inst = load_instance("data/example.txt")
        start = nearest_neighbour(inst)
        route, cost, _ = multistart_ils(inst, start, time_limit=0.10, seed=0)
        self.assertTrue(is_valid(inst, route))
        self.assertEqual(cost, tour_cost(inst, route))
        self.assertLessEqual(cost, tour_cost(inst, start))
