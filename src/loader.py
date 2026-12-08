"""Lexon një instancë Trigger Arc TSP (formati MESS 2024)."""
import math
from dataclasses import dataclass, field


@dataclass
class Instance:
    n: int                       # numri i nyjeve (nyja 0 = depo)
    arcs: list                   # arcs[i] = (from, to, kosto)
    # triggers[target_arc] = {trigger_arc: kosto_e_re}
    triggers: dict = field(default_factory=dict)
    out_arcs: list = field(default_factory=list)  # out_arcs[u] = indekset e harqeve që dalin nga u
    bad_rel: int = 0             # relacione ku (from, to) nuk përputhet me indeksin e harkut


def load_instance(path):
    """Read one record at a time. Blank lines are skipped and diagnostics use physical lines."""
    with open(path, encoding="utf-8-sig") as stream:
        records = ((number, line.split()) for number, line in enumerate(stream, 1) if line.strip())
        line_no = 0

        def read_record(types):
            nonlocal line_no
            number, fields = next(records, (None, None))
            if fields is None:
                raise ValueError(f"{path}: unexpected end after line {line_no}")
            line_no = number
            if len(fields) != len(types):
                raise ValueError(f"{path}:{number}: expected {len(types)} fields, got {len(fields)}")
            try:
                return tuple(convert(value) for convert, value in zip(types, fields))
            except ValueError as error:
                raise ValueError(f"{path}:{number}: invalid numeric field") from error

        def check_cost(cost):
            if not math.isfinite(cost) or cost < 0:
                raise ValueError(f"{path}:{line_no}: expected a finite nonnegative cost")

        n, m, r = read_record((int, int, int))
        if n < 1 or m < 0 or r < 0:
            raise ValueError(f"{path}:{line_no}: invalid graph dimensions")
        arcs = [None] * m
        pairs = set()
        for _ in range(m):
            idx, u, v, cost = read_record((int, int, int, float))
            check_cost(cost)
            if not 0 <= idx < m or arcs[idx] is not None:
                raise ValueError(f"{path}:{line_no}: duplicate or out-of-range arc ID {idx}")
            if not (0 <= u < n and 0 <= v < n):
                raise ValueError(f"{path}:{line_no}: invalid endpoints for arc {idx}")
            if (u, v) in pairs:
                raise ValueError(f"{path}:{line_no}: solver requires one arc per ordered pair")
            arcs[idx] = (u, v, cost)
            pairs.add((u, v))

        triggers = {}
        relation_types = (int, int, int, int, int, int, int, float)
        for _ in range(r):
            _, t, tu, tv, a, au, av, cost = read_record(relation_types)
            check_cost(cost)
            if not (0 <= t < m and 0 <= a < m):
                raise ValueError(f"{path}:{line_no}: invalid trigger or target arc ID")
            if arcs[t][:2] != (tu, tv) or arcs[a][:2] != (au, av):
                raise ValueError(f"{path}:{line_no}: relation endpoints disagree with arc IDs")
            rules = triggers.setdefault(a, {})
            if t in rules:
                raise ValueError(f"{path}:{line_no}: duplicate relation for arcs {t} and {a}")
            rules[t] = cost

        extra = next(records, None)
        if extra is not None:
            raise ValueError(f"{path}:{extra[0]}: extra input after declared records")

    # Use arc-ID order even when the input rows are shuffled. This keeps DFS tie-breaking stable.
    out_arcs = [[] for _ in range(n)]
    for idx, (u, _, _) in enumerate(arcs):
        out_arcs[u].append(idx)
    return Instance(n, arcs, triggers, out_arcs)
