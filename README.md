# The Trigger Arc TSP

Find a minimum-cost directed Hamiltonian tour starting and ending at depot 0. Charge each arc using the latest preceding trigger that affects it. If no preceding trigger applies, use the original arc cost.

## Run the five-node example

Use Python 3.11 or later and run commands from this directory. The solver, checker and tests use the standard library. The plotting scripts also need Matplotlib.

```text
python -m unittest discover -s tests -v
python solve.py solve data/example.txt --method ils --seconds 1 --seed 0
python solve.py check data/example.txt runs/YOUR-SOLVE-FOLDER/solution.json
```

Replace the folder with the one printed by the solver. Expected verified objective: 62. Each JSON stores the closed node tour, arc IDs, replayed objective, seed, method, search budget, input checksum and available Git revision. The JSON is a project replay format.

## Benchmarks

Download the instances.zip asset from the [versioned release](https://github.com/jsalvasoler/trigger_arc_tsp/releases/tag/v1.0.0). SHA-256 of the ZIP is beb48b127f99b6d6759dc7b08b397c3623f737d2a39cfe5a08c38b904c4fe9df. Put the text files from instances/instances_release_1 in data/set1 and the files from instances/instances_release_2 in data/set2. Preserve their bytes to match the reference checksums. Both folders are already ignored by Git.

```text
python compare.py grf101 --seconds 5 --seeds 0 1 2
python compare.py grf1 grf10 grf101 grf134 --seconds 5 --seeds 0 1 2 3 4 --methods ls ils restart
```

The original ILS improves one constructed starting tour. Restart ILS alternates short ILS phases with new randomized feasible constructions and retains the best route. The default 0.20-second phase is an initial tuning choice. Comparison budgets cover search after the shared baseline, including randomized reconstructions. Construction time is recorded separately. Deadlines are cooperative and elapsed times can vary.

The comparison writes one JSON per feasible run, comparison.csv and summary.csv. Gap (%) = 100 × (measured cost − reference) / reference. Reference objectives in benchmark/references.csv are historical competition values from [Kadriu and Sylejmani, Table 3](https://patatconference.org/patat2026/submissions/PATAT_2026_paper_0141.pdf). Report feasible runs, best and median costs and gaps by family. Compare the same seeds and time limits. Keep the three byte-identical pairs together when splitting training and evaluation cases: grf2/grf19, grf8/grf20, grf14/grf21.

## Other entry points

| Command | Output |
| --- | --- |
| python run.py | Metrics and saved tours for all instances currently in data/ |
| python experiments.py grf1 grf101 | Five-seed original ILS experiments for selected instances |
| python convergence.py | Original ILS convergence experiment for its configured four instances |
| python plots.py runs/YOUR-EXPERIMENTS-FOLDER | Plots for a completed benchmark experiment |
| python convergence.py plot runs/YOUR-CONVERGENCE-FOLDER | Plot for a completed convergence experiment |

New outputs appear under runs/. Plot-only commands without a folder read the existing archived CSVs. Run python -m pip install matplotlib to enable plotting. For equal-budget comparisons of search methods, use compare.py.
