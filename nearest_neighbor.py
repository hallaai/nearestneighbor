"""Find the existing element closest to a new one.

Every attribute is min-max scaled to [0, 1] using the range of the existing
elements, so attributes with large numbers (e.g. length in mm) do not dominate
small ones (e.g. age in years). The new element is scaled with the same ranges.

    python nearest_neighbor.py                          # uses elements.csv and the demo element
    python nearest_neighbor.py --new 42,7,0 --k 3
"""
from __future__ import annotations

import argparse
import csv
import math
from dataclasses import dataclass


@dataclass(frozen=True)
class Scaler:
    names: tuple[str, ...]
    lo: tuple[float, ...]
    hi: tuple[float, ...]

    @classmethod
    def fit(cls, rows: list[dict[str, float]], names: list[str]) -> "Scaler":
        lo = tuple(min(r[n] for r in rows) for n in names)
        hi = tuple(max(r[n] for r in rows) for n in names)
        for n, a, b in zip(names, lo, hi):
            if a == b:
                raise ValueError(f"attribute '{n}' is constant in the data; it cannot be scaled")
        return cls(tuple(names), lo, hi)

    def transform(self, row: dict[str, float]) -> tuple[float, ...]:
        return tuple((row[n] - a) / (b - a) for n, a, b in zip(self.names, self.lo, self.hi))


def load_elements(path: str) -> tuple[list[str], list[dict[str, float]]]:
    with open(path, newline="") as f:
        reader = csv.DictReader(f)
        names = reader.fieldnames or []
        rows = [{n: float(r[n]) for n in names} for r in reader]
    if not rows:
        raise ValueError(f"{path} has no rows")
    return names, rows


def nearest(new: dict[str, float], rows: list[dict[str, float]], names: list[str],
            k: int = 1) -> list[tuple[float, dict[str, float]]]:
    """Return the k closest existing elements as (distance, element), closest first."""
    if set(new) != set(names):
        raise ValueError(f"new element must have exactly these attributes: {names}")
    if not 1 <= k <= len(rows):
        raise ValueError(f"k must be between 1 and {len(rows)}")
    scaler = Scaler.fit(rows, names)
    target = scaler.transform(new)
    scored = [(math.dist(target, scaler.transform(r)), r) for r in rows]
    scored.sort(key=lambda t: t[0])
    return scored[:k]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data", default="elements.csv")
    ap.add_argument("--new", default="42,7,0", help="values in the same column order as the CSV header")
    ap.add_argument("--k", type=int, default=1)
    args = ap.parse_args()

    names, rows = load_elements(args.data)
    values = [float(v) for v in args.new.split(",")]
    if len(values) != len(names):
        raise SystemExit(f"--new needs {len(names)} values ({', '.join(names)}), got {len(values)}")
    new = dict(zip(names, values))

    print("New element:", new)
    for rank, (dist, row) in enumerate(nearest(new, rows, names, args.k), start=1):
        print(f"{rank}. distance {dist:.3f}  {row}")


if __name__ == "__main__":
    main()
