"""Grafikë nga experiments.csv në një dosje të re brenda runs/."""
import csv
import sys
from pathlib import Path
from src.runfiles import new_run
import os
import statistics
from collections import defaultdict

import matplotlib
matplotlib.use("Agg")          # pa dritare, vetëm skedarë PNG
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

COL_BASE = "#7f7f7f"
COL_LS = "#1f77b4"
COL_ILS = "#ff7f0e"
TIME_FLOOR = 1e-3              # rezolucioni i matjes (CSV ruan 3 shifra pas pikës)
ILS_BUDGET = 5.0               # buxheti i ILS te experiments.py (sekonda)


def load_rows(path="results/experiments.csv"):
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def per_instance(rows):
    """Një rresht për instancë: baseline, LS, mesatarja dhe std e ILS mbi seed-et."""
    groups = defaultdict(list)
    for r in rows:
        groups[r["instance"]].append(r)
    out = []
    for name, rs in groups.items():
        r0 = rs[0]
        ils = [float(r["ils"]) for r in rs]
        out.append({
            "name": name,
            "n": int(r0["nodes"]),
            "rel": int(r0["relations"]),
            "dense": int(name[3:]) < 100,          # grf1..grf21 = set 1
            "base": float(r0["baseline"]),
            "ls": float(r0["ls"]),
            "ils_mean": statistics.mean(ils),
            "ils_std": statistics.stdev(ils) if len(ils) > 1 else 0.0,
            "base_sec": float(r0["baseline_sec"]),
            "ls_sec": float(r0["ls_sec"]),
            "mem": float(r0["load_peak_mb"]),
        })
    out.sort(key=lambda d: (d["n"], d["name"]))
    return out


def gain(base, x):
    return 100.0 * (base - x) / base


def _panels(data):
    """(titulli, instancat) për set 1 dhe set 2, vetëm ato që kanë të dhëna."""
    res = []
    for dense, title in ((True, "Set 1 (grafe të dendura)"), (False, "Set 2 (grafe të rralla)")):
        d = [x for x in data if x["dense"] == dense]
        if d:
            res.append((title, d))
    return res


def _xlabels(ax, d):
    ax.set_xticks(range(len(d)))
    ax.set_xticklabels([f"{x['name']}\nn={x['n']}" for x in d], fontsize=8)


def fmt_time(v):
    if v <= TIME_FLOOR:
        return "≤1 ms"
    if v < 1:
        return f"{v * 1000:.0f} ms"
    return f"{v:.1f} s"


def plot_gain(data, outdir):
    panels = _panels(data)
    fig, axes = plt.subplots(1, len(panels), figsize=(13, 5),
                             gridspec_kw={"width_ratios": [len(d) for _, d in panels]},
                             squeeze=False)
    w = 0.38
    for ax, (title, d) in zip(axes[0], panels):
        idx = list(range(len(d)))
        ls_g = [gain(x["base"], x["ls"]) for x in d]
        ils_g = [gain(x["base"], x["ils_mean"]) for x in d]
        ils_e = [100.0 * x["ils_std"] / x["base"] for x in d]
        ax.bar([i - w / 2 for i in idx], ls_g, w, color=COL_LS, label="Local search")
        ax.bar([i + w / 2 for i in idx], ils_g, w, color=COL_ILS, yerr=ils_e, capsize=3,
               label=f"ILS ({ILS_BUDGET:g} s, mesatare ± std, 5 seed)")
        for i in idx:
            ax.annotate(f"{ls_g[i]:.1f}", (i - w / 2, ls_g[i]), xytext=(0, 2),
                        textcoords="offset points", ha="center", va="bottom", fontsize=7)
            ax.annotate(f"{ils_g[i]:.1f}", (i + w / 2, ils_g[i] + ils_e[i]), xytext=(0, 2),
                        textcoords="offset points", ha="center", va="bottom", fontsize=7)
        ax.set_ylim(0, max(g + e for g, e in zip(ils_g, ils_e)) * 1.15)
        _xlabels(ax, d)
        ax.set_title(title)
        ax.set_ylabel("Përmirësim mbi baseline (%)")
        ax.grid(axis="y", alpha=0.3)
        ax.set_axisbelow(True)
        ax.legend(fontsize=8, loc="upper right")
    fig.text(0.5, 0.005, "Përmirësimi = (kosto baseline − kosto e algoritmit) / kosto baseline. "
             "Vlerat mbi shtylla janë në përqind.", ha="center", fontsize=8)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(os.path.join(outdir, "gain_per_instance.png"), dpi=150)
    plt.close(fig)


def plot_memory(data, outdir):
    fig, ax = plt.subplots(figsize=(7.5, 5.2))
    pts = sorted(data, key=lambda x: x["rel"])
    ax.scatter([x["rel"] for x in pts], [x["mem"] for x in pts], zorder=3)
    ratio = statistics.median(x["mem"] / x["rel"] for x in pts)       # MB për relacion
    xs = [pts[0]["rel"] * 0.7, pts[-1]["rel"] * 1.4]
    ax.plot(xs, [ratio * v for v in xs], "--", color="gray", zorder=1,
            label=f"proporcionale ({ratio * 1e6:.0f} bajt për relacion)")
    cycle = [(18, 18), (18, -22), (-52, 24), (-52, -24)]              # zhvendosje në pikë
    for k, x in enumerate(pts):
        dx, dy = cycle[k % 4]
        if x["name"] == "grf120":
            dx, dy = 36, -26
        if x["rel"] < 3000:                      # pikat e para afër boshtit: etiketa djathtas
            dx = abs(dx)
        ax.annotate(x["name"], (x["rel"], x["mem"]), fontsize=7,
                    xytext=(dx, dy), textcoords="offset points",
                    arrowprops=dict(arrowstyle="-", color="0.55", lw=0.6))
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_title("Memoria e ngarkimit të instancës (tracemalloc)")
    ax.set_xlabel("Numri i relacioneve")
    ax.set_ylabel("Kulmi i memories gjatë ngarkimit (MB)")
    ax.grid(alpha=0.3, which="both")
    ax.legend(fontsize=8, loc="upper left")
    fig.tight_layout()
    fig.savefig(os.path.join(outdir, "memory_vs_relations.png"), dpi=150)
    plt.close(fig)


def plot_time(data, outdir):
    panels = _panels(data)
    fig, axes = plt.subplots(1, len(panels), figsize=(13, 5), sharey=True,
                             gridspec_kw={"width_ratios": [len(d) for _, d in panels]},
                             squeeze=False)
    w = 0.38
    for ax, (title, d) in zip(axes[0], panels):
        idx = list(range(len(d)))
        for offs, key, col in ((-w / 2, "base_sec", COL_BASE), (w / 2, "ls_sec", COL_LS)):
            vals = [x[key] for x in d]
            xs = [i + offs for i in idx]
            bars = ax.bar(xs, [max(v, TIME_FLOOR) for v in vals], w, color=col)
            for b, v, xv in zip(bars, vals, xs):
                if v <= TIME_FLOOR:               # nën rezolucionin e matjes
                    b.set_hatch("//")
                    b.set_alpha(0.6)
                ax.annotate(fmt_time(v), (xv, max(v, TIME_FLOOR)), xytext=(0, 2),
                            textcoords="offset points", ha="center", va="bottom",
                            rotation=90, fontsize=6.5)
        ax.axhline(ILS_BUDGET, color=COL_ILS, ls="--", lw=1.4)
        ax.set_yscale("log")
        ax.set_ylim(TIME_FLOOR * 0.5, 80)
        _xlabels(ax, d)
        ax.set_title(title)
        ax.set_ylabel("Koha (sekonda, shkallë logaritmike)")
        ax.grid(axis="y", alpha=0.3, which="both")
        ax.set_axisbelow(True)
        ax.legend(handles=[Patch(color=COL_BASE, label="Baseline"),
                           Patch(color=COL_LS, label="Local search"),
                           Line2D([0], [0], color=COL_ILS, ls="--",
                                  label=f"ILS: buxhet fiks {ILS_BUDGET:g} s")],
                  fontsize=8, loc="upper left", framealpha=0.9)
    fig.text(0.5, 0.005, "Shtyllat me vija = koha ≤ 1 ms (rezolucioni i matjes), tregohen si 1 ms. "
             "ILS nuk ka shtyllë, sepse i jepet kohë fikse.", ha="center", fontsize=8)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(os.path.join(outdir, "time_per_instance.png"), dpi=150)
    plt.close(fig)


def plot(source, outdir):
    data = per_instance(load_rows(source / "experiments.csv"))
    plot_gain(data, outdir)
    plot_memory(data, outdir)
    plot_time(data, outdir)

    for dense, label in ((True, "set 1"), (False, "set 2")):
        d = [x for x in data if x["dense"] == dense]
        if d:
            ls_g = statistics.mean(gain(x["base"], x["ls"]) for x in d)
            ils_g = statistics.mean(gain(x["base"], x["ils_mean"]) for x in d)
            print(f"{label}: LS {ls_g:.1f}% | ILS {ils_g:.1f}% mesatarisht mbi baseline ({len(d)} instanca)")


if __name__ == "__main__":
    source = Path(sys.argv[1]) if sys.argv[1:] else Path("results")
    with new_run("plots") as outdir:
        plot(source, outdir)
