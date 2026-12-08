"""Llogarit koston e një ture Trigger Arc TSP dhe kontrollon vlefshmërinë."""
from collections.abc import Sequence
from math import isclose, isfinite
from numbers import Integral


def build_trigger_index(inst):
    """Kthen idx[trigger_arc] = [(target_arc, kosto_e_re), ...]."""
    idx = {}
    for target, d in inst.triggers.items():
        for trig, cost in d.items():
            idx.setdefault(trig, []).append((target, cost))
    return idx


def arc_lookup(inst):
    """Kthen {(u, v): indeksi i harkut}. Supozon një hark për çift nyjesh."""
    return {(u, v): i for i, (u, v, _) in enumerate(inst.arcs)}


def is_valid(inst, arc_seq):
    """Turi është Hamiltonian: fillon e mbaron në 0, viziton çdo nyje një herë."""
    if not isinstance(arc_seq, Sequence) or len(arc_seq) != inst.n or not arc_seq:
        return False
    current = 0
    seen = {0}
    for position, arc in enumerate(arc_seq):
        if isinstance(arc, bool) or not isinstance(arc, Integral) or not 0 <= arc < len(inst.arcs):
            return False
        start, end, _ = inst.arcs[arc]
        if start != current or not 0 <= end < inst.n:
            return False
        if position == inst.n - 1:
            return end == 0 and len(seen) == inst.n
        if end in seen:
            return False
        seen.add(end)
        current = end
    return False


def require_valid(inst, arc_seq):
    if not is_valid(inst, arc_seq):
        raise ValueError("Invalid depot-rooted Hamiltonian tour or arc ID.")



def tour_cost(inst, arc_seq, trig_index=None):
    """Kosto totale e turit (listë indeksesh harqesh) me efektet e trigger-ave."""
    require_valid(inst, arc_seq)
    if trig_index is None:
        trig_index = build_trigger_index(inst)
    last = {}      # last[target] = kosto e vendosur nga trigger-i i fundit
    total = 0.0
    for a in arc_seq:
        total += last.get(a, inst.arcs[a][2])
        for target, new_cost in trig_index.get(a, ()):
            last[target] = new_cost
    return total


def nodes_to_arcs(inst, nodes):
    """Kthen [0, 2, 1, 4, 3] (pa 0-n e fundit) në listë indeksesh harqesh."""
    lookup = arc_lookup(inst)
    cycle = list(nodes) + [nodes[0]]
    return [lookup[(cycle[i], cycle[i + 1])] for i in range(len(nodes))]

def check_cost(inst, arc_seq, claimed_cost, trig_index=None):
    measured = tour_cost(inst, arc_seq, trig_index)
    if not isfinite(claimed_cost) or not isclose(measured, claimed_cost, rel_tol=0, abs_tol=1e-6):
        raise ValueError(f"Claimed cost {claimed_cost} differs from replayed cost {measured}.")
    return measured
