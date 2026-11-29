"""Grafiku i konvergjencës së ILS: përmirësimi mbi baseline ndaj kohës.
Përdorimi:  python convergence.py         (ekzekuton eksperimentin dhe vizaton)
            python convergence.py plot    (vetëm vizaton nga results/convergence.csv)
Shkruan results/convergence.csv dhe results/plots/convergence.png."""
import bisect
import csv
import glob
import math
import os
import statistics
import sys

INSTANCES = ["grf14", "grf18", "grf114", "grf134"]
SEEDS = [0, 1, 2, 3, 4]
TIME_LIMIT = 30.0          # sekonda për seed
MAIN_BUDGET = 5.0          # buxheti i përdorur te experiments.py
LS_LIMIT = 10.0
CSV_PATH = "results/convergence.csv"
PNG_PATH = "results/plots/convergence.png"
FIELDS = ["instance", "nodes", "kind", "seed", "time", "cost"]


def gain(base, x):
    return 100.0 * (base - x) / base


def run():
    from src.loader import load_instance
    from src.evaluator import is_valid, tour_cost, build_trigger_index
    from src.algorithms import nearest_neighbour
    from src.localsearch import local_search
    from src.ils import iterated_local_search

    files = {os.path.splitext(os.path.basename(p))[0]: p
             for p in glob.glob("data/**/*.txt", recursive=True)}
    os.makedirs("results", exist_ok=True)
    rows = []
    for name in INSTANCES:
        if name not in files:
            print(f"{name}: skedari mungon në data/")
            continue
        inst = load_instance(files[name])
        trig = build_trigger_index(inst)
        tour = nearest_neighbour(inst, total_steps=150_000, trig=trig)
        if tour is None:
            print(f"{name}: baseline pa tur")
            continue
        base = tour_cost(inst, tour, trig)
        _, ls_cost, _ = local_search(inst, tour, LS_LIMIT)
        rows.append(dict(instance=name, nodes=inst.n, kind="baseline", seed="", time=0.0, cost=base))
        rows.append(dict(instance=name, nodes=inst.n, kind="ls", seed="", time=0.0, cost=ls_cost))
        for seed in SEEDS:
            trace = []
            arcs, cost, iters = iterated_local_search(inst, tour, TIME_LIMIT, seed=seed, trace=trace)
            assert is_valid(inst, arcs), "tur jo i vlefshëm"
            assert abs(tour_cost(inst, arcs, trig) - cost) < 1e-6, "kosto e papërputhshme"
            for t, c in trace:
                rows.append(dict(instance=name, nodes=inst.n, kind="ils", seed=seed,
                                 time=round(t, 4), cost=round(c, 4)))
            print(f"{name} seed {seed}: {base:.1f} -> {cost:.1f} ({iters} iterime)")

    with open(CSV_PATH, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    print("U shkrua", CSV_PATH)


def load_csv():
    data = {}
    with open(CSV_PATH, encoding="utf-8") as f:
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
            tr.sort()
    return data


def value_at(tr, t):
    """Kostoja më e mirë e regjistruar deri në çastin t (funksion shkallë)."""
    times = [p[0] for p in tr]
    k = bisect.bisect_right(times, t) - 1
    return tr[max(k, 0)][1]


def plot():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch

    col_ils, col_ls = "#ff7f0e", "#1f77b4"
    data = load_csv()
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
        Line2D([0], [0], color=col_ls, ls=":", lw=1.8, label="Local search (optimum lokal)"),
        Line2D([0], [0], color="0.4", ls="--", lw=1, label=f"buxheti i eksperimenteve ({MAIN_BUDGET:g} s)"),
    ]
    fig.legend(handles=handles, loc="lower center", ncol=4, fontsize=9, frameon=False)
    fig.suptitle("Konvergjenca e ILS: përmirësimi mbi baseline ndaj kohës", fontsize=13)
    fig.text(0.5, 0.045, "Koha matet nga nisja e ILS (pa kohën e baseline-it). Pikat e zeza shënojnë 5 s dhe 30 s.",
             ha="center", fontsize=8)
    fig.tight_layout(rect=(0, 0.08, 1, 0.96))
    os.makedirs(os.path.dirname(PNG_PATH), exist_ok=True)
    fig.savefig(PNG_PATH, dpi=150)
    plt.close(fig)
    print("Grafiku u ruajt te", PNG_PATH)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "plot":
        plot()
    else:
        run()
        plot()