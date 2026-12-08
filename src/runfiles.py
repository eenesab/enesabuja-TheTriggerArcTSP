"""Keep each completed command's outputs together, away from archived results."""
import csv
import tempfile
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4


@contextmanager
def new_run(label):
    root = Path("runs")
    root.mkdir(exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    final = root / f"{label}-{stamp}-{uuid4().hex[:8]}"
    with tempfile.TemporaryDirectory(dir=root, prefix=".pending-") as temporary:
        staging = Path(temporary) / "output"
        staging.mkdir()
        yield staging
        staging.rename(final)
    print(f"Saved run: {final}")


def require_instances(names):
    wanted = set(names)
    found = {}
    for p in Path("data").rglob("*.txt"):
        if p.stem in wanted:
            if p.stem in found:
                raise SystemExit(f"Ambiguous instance name {p.stem}: {found[p.stem]} and {p}")
            found[p.stem] = p
    missing = sorted(wanted - found.keys())
    if missing:
        raise SystemExit("Missing benchmark files: " + ", ".join(missing))
    return found


def write_rows(path, rows):
    if not rows:
        raise SystemExit("No completed runs to publish.")
    with path.open("x", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
