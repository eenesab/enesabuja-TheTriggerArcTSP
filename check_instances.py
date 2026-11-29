"""Kontrollon supozimin 'një hark për çift nyjesh' në të gjitha instancat (lexon vetëm harqet)."""
import glob
from itertools import islice

for path in sorted(glob.glob("data/**/*.txt", recursive=True)):
    with open(path, encoding="utf-8") as f:
        n, m, r = map(int, f.readline().split())
        pairs = set()
        for line in islice(f, m):
            _, u, v, _ = line.split()
            pairs.add((u, v))
    print(f"{path:<26} harqe={m:>5} çifte unike={len(pairs):>5} dublikate={m - len(pairs)}")