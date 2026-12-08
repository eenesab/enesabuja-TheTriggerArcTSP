"""Solve one instance and replay a saved solution."""
import argparse
import math
from pathlib import Path

from src.algorithms import nearest_neighbour
from src.evaluator import build_trigger_index
from src.ils import iterated_local_search, multistart_ils
from src.loader import load_instance
from src.runfiles import new_run
from src.solutions import check_file, instance_info, save_solution


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    solve = commands.add_parser("solve")
    solve.add_argument("instance", type=Path)
    solve.add_argument("--seconds", type=float, default=5)
    solve.add_argument("--method", choices=("ils", "restart"), default="ils")
    solve.add_argument("--seed", type=int, default=0)
    check = commands.add_parser("check")
    check.add_argument("instance", type=Path)
    check.add_argument("solution", type=Path)
    args = parser.parse_args()
    try:
        inst = load_instance(args.instance)
        info = instance_info(args.instance)
        if args.command == "check":
            cost = check_file(inst, info, args.solution)
            print(f"Verified cost: {cost:.10g}")
            return
        if not math.isfinite(args.seconds) or args.seconds <= 0:
            parser.error("--seconds must be finite and positive")
        trig = build_trigger_index(inst)
        start = nearest_neighbour(inst, trig=trig)
        if start is None:
            parser.exit(1, "No starting tour found within the construction budget.\n")
        search = iterated_local_search if args.method == "ils" else multistart_ils
        arcs, cost, _ = search(inst, start, args.seconds, seed=args.seed)
        with new_run("solve") as outdir:
            save_solution(outdir / "solution.json", inst, info, arcs, cost, method=args.method,
                          seed=args.seed, seconds=args.seconds, trig=trig)
        print(f"Cost: {cost:.10g}")
    except (ValueError, OSError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
