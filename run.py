"""Baseline + local search + ILS mbi të gjitha instancat në data/; shkruan metrics.csv në runs/."""
import glob
from pathlib import Path
import time

from src.solutions import instance_info, save_solution
from src.runfiles import new_run, write_rows
from src.loader import load_instance
from src.evaluator import check_cost, tour_cost, build_trigger_index
from src.algorithms import nearest_neighbour
from src.localsearch import local_search
from src.ils import iterated_local_search

LS_LIMIT = 3.0
ILS_LIMIT = 5.0


def run(outdir):
    files = sorted(glob.glob("data/**/*.txt", recursive=True))
    if not files:
        raise SystemExit("No input files under data/.")
    rows = []
    print(f"{'instanca':<26}{'N':>5}{'baseline':>10}{'LS':>9}{'ILS':>9}{'ulje%':>7}{'iter':>7}{'LS s':>7}")
    for path in files:
        inst = load_instance(path)
        trig = build_trigger_index(inst)
        tour = nearest_neighbour(inst, total_steps=150_000, trig=trig)
        if tour is None:
            raise SystemExit(f"No baseline tour found for {path}.")
        base = tour_cost(inst, tour, trig)

        t0 = time.perf_counter()
        ls_arcs, ls_cost, _ = local_search(inst, tour, LS_LIMIT)
        ls_dt = time.perf_counter() - t0
        check_cost(inst, ls_arcs, ls_cost, trig)

        t0 = time.perf_counter()
        ils_arcs, ils_cost, iters = iterated_local_search(inst, tour, ILS_LIMIT)
        ils_dt = time.perf_counter() - t0
        check_cost(inst, ils_arcs, ils_cost, trig)

        info = instance_info(path)
        for method, route, cost, limit in (("baseline", tour, base, None),
                                           ("ls", ls_arcs, ls_cost, LS_LIMIT),
                                           ("ils", ils_arcs, ils_cost, ILS_LIMIT)):
            file = outdir / f"{Path(path).stem}-{method}-0.json"
            save_solution(file, inst, info, route, cost, method=method, seed=0, seconds=limit, trig=trig)

        gain = 100 * (base - ils_cost) / base if base else 0.0
        print(f"{path:<26}{inst.n:>5}{base:>10.1f}{ls_cost:>9.1f}{ils_cost:>9.1f}{gain:>7.1f}{iters:>7}{ls_dt:>7.2f}")
        rows.append({
            "instance": path.replace("\\", "/"), "nodes": inst.n, "arcs": len(inst.arcs),
            "relations": sum(len(d) for d in inst.triggers.values()),
            "baseline": round(base, 3), "ls": round(ls_cost, 3), "ils": round(ils_cost, 3),
            "ls_sec": round(ls_dt, 3), "ils_sec": round(ils_dt, 3), "ils_iters": iters,
        })

    write_rows(outdir / "metrics.csv", rows)


if __name__ == "__main__":
    with new_run("metrics") as outdir:
        run(outdir)
