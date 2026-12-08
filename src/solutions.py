"""Export the exact route and replay it against the original input."""
import hashlib
import json
import subprocess
from functools import lru_cache
from pathlib import Path

from src.evaluator import check_cost, is_valid


@lru_cache(maxsize=1)
def code_version():
    root = Path(__file__).resolve().parents[1]
    try:
        def git(*args):
            return subprocess.check_output(["git", "-C", str(root), *args],
                                           stderr=subprocess.DEVNULL, text=True).strip()
        return {"commit": git("rev-parse", "HEAD"), "dirty": bool(git("status", "--porcelain"))}
    except (FileNotFoundError, subprocess.CalledProcessError):
        return {"commit": None, "dirty": None}


def instance_info(path):
    path = Path(path)
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    return {"instance": path.name, "sha256": digest}


def closed_nodes(inst, arcs):
    return [0] + [inst.arcs[arc][1] for arc in arcs]


def save_solution(path, inst, info, arcs, cost, *, method, seed, seconds, trig=None):
    measured = check_cost(inst, arcs, cost, trig)
    record = {
        **info, **code_version(), "method": method, "seed": seed,
        "search_budget_seconds": seconds, "nodes": closed_nodes(inst, arcs),
        "arc_ids": list(arcs), "cost": measured,
    }
    payload = json.dumps(record, indent=2, allow_nan=False)
    with Path(path).open("x", encoding="utf-8") as stream:
        stream.write(payload + "\n")


def check_file(inst, info, path):
    with Path(path).open(encoding="utf-8") as stream:
        record = json.load(stream)
    if not isinstance(record, dict) or record.get("sha256") != info["sha256"]:
        raise ValueError("The solution and instance checksums do not match.")
    arcs = record.get("arc_ids")
    if not is_valid(inst, arcs):
        raise ValueError("Invalid arc sequence in the saved solution.")
    nodes = record.get("nodes")
    if (not isinstance(nodes, list) or any(type(node) is not int for node in nodes)
            or nodes != closed_nodes(inst, arcs)):
        raise ValueError("The saved nodes disagree with the arc sequence.")
    claimed = record.get("cost")
    if type(claimed) not in (int, float):
        raise ValueError("Expected a numeric objective.")
    return check_cost(inst, arcs, claimed)
