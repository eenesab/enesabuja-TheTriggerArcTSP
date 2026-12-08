"""Compare solver variants on the same input, starting tour, budget and seeds."""
import argparse
import csv
import math
import statistics
import time
from pathlib import Path

from src.algorithms import nearest_neighbour
from src.evaluator import build_trigger_index
from src.ils import iterated_local_search, multistart_ils
from src.loader import load_instance
from src.localsearch import local_search
from src.runfiles import new_run, require_instances, write_rows
from src.solutions import instance_info, save_solution


def compare(args, files, references, outdir):
    runs = []
    summary = []
    for name in args.names:
        info = instance_info(files[name])
        ref = references[name]
        if info["sha256"] != ref["sha256"]:
            raise SystemExit(f"{name}: input differs from the reference release. Check its SHA-256.")
        target = float(ref["reference"])
        inst = load_instance(files[name])
        trig = build_trigger_index(inst)
        t0 = time.perf_counter()
        start = nearest_neighbour(inst, trig=trig)
        construction_sec = time.perf_counter() - t0
        scores = {method: [] for method in args.methods}
        for index, seed in enumerate(args.seeds):
            order = args.methods if index % 2 == 0 else list(reversed(args.methods))
            for method in order:
                row = {"instance": name, "family": ref["family"], "seed": seed,
                       "method": method, "search_budget_sec": args.seconds,
                       "construction_sec": construction_sec, "search_sec": None,
                       "status": "no_start", "cost": None, "reference": target, "gap_pct": None}
                if start is not None:
                    ts = time.perf_counter()
                    if method == "ls":
                        arcs, cost, _ = local_search(inst, start, args.seconds)
                    else:
                        search = iterated_local_search if method == "ils" else multistart_ils
                        arcs, cost, _ = search(inst, start, args.seconds, seed=seed)
                    elapsed = time.perf_counter() - ts
                    save_solution(outdir / f"{name}-{method}-{seed}.json", inst, info, arcs, cost,
                                  method=method, seed=seed, seconds=args.seconds, trig=trig)
                    scores[method].append(cost)
                    row.update(status="ok", search_sec=elapsed, cost=cost, gap_pct=100*(cost-target)/target)
                runs.append(row)
        for method, values in scores.items():
            median = statistics.median(values) if values else None
            best = min(values) if values else None
            summary.append({"instance": name, "family": ref["family"], "method": method,
                            "attempts": len(args.seeds), "feasible": len(values), "best": best,
                            "median": median, "stdev": statistics.stdev(values) if len(values)>1 else None,
                            "reference": target,
                            "best_gap_pct": None if best is None else 100*(best-target)/target,
                            "median_gap_pct": None if median is None else 100*(median-target)/target})
            print(f"{name} {method}: {len(values)}/{len(args.seeds)} feasible, median {median}, reference {target}")
        # Release large dictionaries before loading the next dense instance.
        del trig, inst
    write_rows(outdir / "comparison.csv", runs)
    write_rows(outdir / "summary.csv", summary)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("names", nargs="+", help="benchmark names such as grf101")
    parser.add_argument("--seconds", type=float, default=5)
    parser.add_argument("--seeds", nargs="+", type=int, default=list(range(5)))
    parser.add_argument("--methods", nargs="+", choices=("ils","restart","ls"), default=["ils","restart"])
    args = parser.parse_args()
    if not math.isfinite(args.seconds) or args.seconds <= 0:
        parser.error("--seconds must be finite and positive")
    for label, sequence in (("instances", args.names), ("seeds", args.seeds), ("methods", args.methods)):
        if len(set(sequence)) != len(sequence):
            parser.error(f"Duplicate {label}")
    with Path("benchmark/references.csv").open(encoding="utf-8") as stream:
        references = {r["instance"]: r for r in csv.DictReader(stream)}
    unknown = set(args.names) - references.keys()
    if unknown:
        parser.error(f"No competition reference for {', '.join(sorted(unknown))}")
    files = require_instances(args.names)
    with new_run("comparison") as outdir:
        compare(args, files, references, outdir)


if __name__ == "__main__":
    main()
