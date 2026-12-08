"""Iterated Local Search: local search + kick të rastësishëm + pranim nëse jo më keq."""
import random
import time

from src.algorithms import random_start, reverse_adjacency
from src.localsearch import make_arc_of, arcs_of, local_search, tour_cost_fast


def _random_move(nodes, arc_of, rng, tries=100, deadline=None):
    """Një lëvizje e rastësishme (relocate ose swap) që jep tur të lejuar."""
    n = len(nodes)
    for _ in range(tries):
        if deadline is not None and time.perf_counter() >= deadline:
            break
        if rng.random() < 0.5 and n > 4:
            L = rng.choice((1, 2, 3))
            i = rng.randint(1, n - L)
            seg = nodes[i:i + L]
            rest = nodes[:i] + nodes[i + L:]
            j = rng.randint(1, len(rest))
            if j == i:
                continue
            cand = rest[:j] + seg + rest[j:]
        else:
            if n < 3:
                continue
            i = rng.randint(1, n - 2)
            j = rng.randint(i + 1, n - 1)
            cand = nodes[:]
            cand[i], cand[j] = cand[j], cand[i]
        if arcs_of(cand, arc_of) is not None:
            return cand
    return nodes


def iterated_local_search(inst, arc_seq, time_limit=5.0, seed=0, kick=3, trace=None):
    """
    Kthen (harqet më të mira, kosto, numri i iterimeve).
    Nëse trace është një listë, i shton (sekonda nga nisja, kostoja më e mirë deri atëherë).
    """
    t0 = time.perf_counter()
    deadline = t0 + time_limit
    rng = random.Random(seed)
    arc_of = make_arc_of(inst)

    record = {"best": tour_cost_fast(inst, arc_seq)}
    if trace is not None:
        trace.append((0.0, record["best"]))

    def on_improve(c):
        # Regjistrojmë vetëm kur kostoja përmirëson rekordin global
        if c < record["best"] - 1e-9:
            record["best"] = c
            trace.append((time.perf_counter() - t0, c))

    cb = on_improve if trace is not None else None

    cur, cur_cost, _ = local_search(inst, arc_seq, max(0, deadline - time.perf_counter()), arc_of, cb)
    best, best_cost = cur, cur_cost
    iters = 0
    while time.perf_counter() - t0 < time_limit:
        nodes = [inst.arcs[a][0] for a in cur]
        for _ in range(kick):
            nodes = _random_move(nodes, arc_of, rng, deadline=deadline)
        kicked = arcs_of(nodes, arc_of)
        remaining = time_limit - (time.perf_counter() - t0)
        new, new_cost, _ = local_search(inst, kicked, remaining, arc_of, cb)
        iters += 1
        if new_cost <= cur_cost:               # pranojmë edhe barazimin
            cur, cur_cost = new, new_cost
        if new_cost < best_cost - 1e-9:
            best, best_cost = new, new_cost
    if trace is not None:
        trace.append((time.perf_counter() - t0, best_cost))
    return best, best_cost, iters


def multistart_ils(inst, arc_seq, time_limit=5.0, seed=0, phase_seconds=0.20):
    """One search budget, including randomized reconstructions after the shared baseline."""
    if phase_seconds <= 0:
        raise ValueError("phase_seconds must be positive")
    deadline = time.perf_counter() + time_limit
    rng = random.Random(seed)
    rev = reverse_adjacency(inst)
    best = list(arc_seq)
    best_cost = tour_cost_fast(inst, best)
    start = best
    iterations = 0
    while time.perf_counter() < deadline:
        if start is not None:
            remaining = max(0.0, deadline - time.perf_counter())
            route, cost, count = iterated_local_search(
                inst, start, min(phase_seconds, remaining), seed=rng.randrange(10_000_000)
            )
            iterations += count
            if cost < best_cost:
                best, best_cost = route, cost
        if time.perf_counter() >= deadline:
            break
        start = random_start(inst, rev, rng, deadline)
    return best, best_cost, iterations
