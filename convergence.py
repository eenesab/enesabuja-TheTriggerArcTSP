"""Grafiku i konvergjencës së ILS: përmirësimi mbi baseline ndaj kohës.
Përdorimi:  python convergence.py         (ekzekuton eksperimentin dhe vizaton)
            python convergence.py plot    (vetëm vizaton nga results/convergence.csv)
Shkruan CSV dhe PNG në runs/."""
import bisect
import csv
import math
import os
import statistics
import sys
from pathlib import Path
from src.solutions import instance_info, save_solution
from src.runfiles import new_run, require_instances, write_rows

INSTANCES = ["grf14", "grf18", "grf114", "grf134"]
SEEDS = [0, 1, 2, 3, 4]
TIME_LIMIT = 30.0          # sekonda për seed
MAIN_BUDGET = 5.0          # buxheti i përdorur te experiments.py
LS_LIMIT = 10.0


def gain(base, x):
    return 100.0 * (base - x) / base


def run(files, outdir):
    from src.loader import load_instance
    from src.evaluator import check_cost, tour_cost, build_trigger_index
    from src.algorithms import nearest_neighbour
    from src.localsearch import local_search
    from src.ils import iterated_local_search

    rows = []
    for name in INSTANCES:
        inst = load_instance(files[name])
        trig = build_trigger_index(inst)
        tour = nearest_neighbour(inst, total_steps=150_000, trig=trig)
        if tour is None:
            raise SystemExit(f"No baseline tour found for {name}.")
        base = tour_cost(inst, tour, trig)
        ls_arcs, ls_cost, _ = local_search(inst, tour, LS_LIMIT)
        rows.append(dict(instance=name, nodes=inst.n, kind="baseline", seed="", time=0.0, cost=base))
        rows.append(dict(instance=name, nodes=inst.n, kind="ls", seed="", time=0.0, cost=ls_cost))
        info = instance_info(files[name])
        for method, route, cost, limit in (("baseline", tour, base, None), ("ls", ls_arcs, ls_cost, LS_LIMIT)):
            save_solution(outdir / f"{name}-{method}-0.json", inst, info, route, cost,
                          method=method, seed=0, seconds=limit, trig=trig)
        for seed in SEEDS:
            trace = []
            arcs, cost, iters = iterated_local_search(inst, tour, TIME_LIMIT, seed=seed, trace=trace)
            check_cost(inst, arcs, cost, trig)
            save_solution(outdir / f"{name}-ils-{seed}.json", inst, info, arcs, cost,
                          method="ils", seed=seed, seconds=TIME_LIMIT, trig=trig)
            for t, c in trace:
                rows.append(dict(instance=name, nodes=inst.n, kind="ils", seed=seed,
                                 time=t, cost=c))
            print(f"{name} seed {seed}: {base:.1f} -> {cost:.1f} ({iters} iterime)")

    write_rows(outdir / "convergence.csv", rows)


def load_csv(path):
    data = {}
    with open(path, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            d = data.setdefault(r["instance"], {"n": int(r["nodes"]), "traces": {}})
            if r["kind"] == "baseline":
                d["base"] = float(r["cost"])
            elif r["kind"] == "ls":
                d["ls"] = float(r["cost"])
            else:
                d["traces"].setdefault(int(r["seed"]), []).append((float(r["time"]), float(r["cost"])))
    for d in data.values():
        for tr in d["traces"].values():
            tr.sort(key=lambda entry: entry[0])
    return data


def value_at(tr, t):
    """Kostoja më e mirë e regjistruar deri në çastin t (funksion shkallë)."""
    times = [p[0] for p in tr]
    k = bisect.bisect_right(times, t) - 1
    return tr[max(k, 0)][1]


def plot(csv_path, png_path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch

    col_ils, col_ls = "#ff7f0e", "#1f77b4"
    data = load_csv(csv_path)
    names = [n for n in INSTANCES if n in data]
    t_min = 0.01
    grid = [t_min * (TIME_LIMIT / t_min) ** (k / 300) for k in range(301)]
    nrows = math.ceil(len(names) / 2)
    fig, axes = plt.subplots(nrows, 2, figsize=(12.5, 4.6 * nrows), squeeze=False)

    print(f"{'instanca':<9}{'n':>5}{'baseline':>10}{'1 s':>9}{'5 s':>9}{'30 s':>9}   (kosto mesatare; në kllapa përmirësimi %)")
    for ax, name in zip(axes.flat, names):
        d = data[name]
        base = d["base"]
        traces = [d["traces"][s] for s in sorted(d["traces"])]

        def mean_cost(t):
            return statistics.mean(value_at(tr, t) for tr in traces)

        per_seed = [[gain(base, value_at(tr, t)) for t in grid] for tr in traces]
        mean = [statistics.mean(col) for col in zip(*per_seed)]
        lo = [min(col) for col in zip(*per_seed)]
        hi = [max(col) for col in zip(*per_seed)]

        ax.fill_between(grid, lo, hi, color=col_ils, alpha=0.25, linewidth=0)
        ax.plot(grid, mean, color=col_ils, lw=2)
        ax.axhline(gain(base, d["ls"]), color=col_ls, ls=":", lw=1.8)
        ax.axvline(MAIN_BUDGET, color="0.4", ls="--", lw=1)

        for tt in (MAIN_BUDGET, TIME_LIMIT):
            m = gain(base, mean_cost(tt))
            ax.plot([tt], [m], "o", color="black", ms=4, zorder=5)
            ax.annotate(f"{m:.1f}%", (tt, m), xytext=(-5 if tt == TIME_LIMIT else 6, -15),
                        textcoords="offset points", ha="right" if tt == TIME_LIMIT else "left",
                        fontsize=8)

        set_name = "set 1, i dendur" if int(name[3:]) < 100 else "set 2, i rrallë"
        ax.set_title(f"{name} (n={d['n']}, {set_name})")
        ax.set_xscale("log")
        ax.set_xlim(t_min, TIME_LIMIT * 1.25)
        ax.margins(y=0.08)
        ax.grid(alpha=0.3, which="both")
        ax.set_ylabel("Përmirësim mbi baseline (%)")
        ax.set_xlabel("Koha e ILS (sekonda, shkallë logaritmike)")

        print(f"{name:<9}{d['n']:>5}{base:>10.1f}"
              + "".join(f"{mean_cost(t):>9.1f}" for t in (1.0, MAIN_BUDGET, TIME_LIMIT))
              + "   (" + ", ".join(f"{gain(base, mean_cost(t)):.1f}%" for t in (1.0, MAIN_BUDGET, TIME_LIMIT)) + ")")

    for ax in list(axes.flat)[len(names):]:
        ax.axis("off")

    handles = [
        Line2D([0], [0], color=col_ils, lw=2, label=f"ILS: mesatarja e {len(SEEDS)} seed-eve"),
        Patch(color=col_ils, alpha=0.25, label="ILS: min–max mbi seed-et"),
        Line2D([0], [0], color=col_ls, ls=":", lw=1.8, label="Local search (rezultat i LS)"),
        Line2D([0], [0], color="0.4", ls="--", lw=1, label=f"buxheti i eksperimenteve ({MAIN_BUDGET:g} s)"),
    ]
    fig.legend(handles=handles, loc="lower center", ncol=4, fontsize=9, frameon=False)
    fig.suptitle("Konvergjenca e ILS: përmirësimi mbi baseline ndaj kohës", fontsize=13)
    fig.text(0.5, 0.045, "Koha matet nga nisja e ILS (pa kohën e baseline-it). Pikat e zeza shënojnë 5 s dhe 30 s.",
             ha="center", fontsize=8)
    fig.tight_layout(rect=(0, 0.08, 1, 0.96))
    os.makedirs(os.path.dirname(png_path), exist_ok=True)
    fig.savefig(png_path, dpi=150)
    plt.close(fig)
    print("Grafiku u ruajt te", png_path)


if __name__ == "__main__":
    if sys.argv[1:2] == ["plot"]:
        source = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("results")
        with new_run("convergence-plot") as outdir:
            plot(source / "convergence.csv", outdir / "convergence.png")
    else:
        files = require_instances(INSTANCES)
        with new_run("convergence") as outdir:
            run(files, outdir)
            plot(outdir / "convergence.csv", outdir / "convergence.png")
