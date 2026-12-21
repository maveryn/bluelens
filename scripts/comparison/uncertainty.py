"""Descriptive uncertainty on one matched panel, with no resampling of model outputs."""

import argparse
import csv
import hashlib
import itertools
import json
import math
import random
from pathlib import Path

from analyze import INDEX, analyze


def wilson(success, n):
    z = 1.959963984540054
    p = success / n
    d = 1 + z * z / n
    mid = (p + z * z / (2 * n)) / d
    radius = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0.0, mid - radius), min(1.0, mid + radius)


def exact(a, b):
    n = a + b
    return min(1.0, 2 * sum(math.comb(n, k) for k in range(min(a, b) + 1)) / 2**n)


def holm(values):
    adjusted = [0.0] * len(values)
    bound = 0.0
    for i, j in enumerate(sorted(range(len(values)), key=values.__getitem__)):
        bound = max(bound, min(1.0, values[j] * (len(values) - i)))
        adjusted[j] = bound
    return adjusted


def bounds(draws):
    values = sorted(draws)
    return [round(100 * values[math.ceil(q * len(values)) - 1], 2) for q in (0.025, 0.975)]


def lab_bootstrap(tasks, keys):
    labs = sorted({t["lab"] for t in tasks})
    blocks = [[t for t in tasks if t["lab"] == lab] for lab in labs]
    counts = [[sum(t["runs"][k]["strict"] for t in block) for block in blocks] for k in keys]
    rng = random.Random(237)
    results = {k: [] for k in keys}
    for _ in range(20000):
        picked = rng.choices(range(len(labs)), k=len(labs))
        n = sum(len(blocks[i]) for i in picked)
        for k, row in zip(keys, counts, strict=True):
            results[k].append(sum(row[i] for i in picked) / n)
    return results


def write(path, rows):
    with path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def export(data, out):
    analyze(data)
    tasks = data["tasks"]
    models = data["models"]
    samples = {
        "all": tasks,
        "exclude_owner": [t for t in tasks if t["id"] not in data["reviewed_cases"]],
        "exclude_owner_v41": [t for t in tasks if t["id"] not in ("I20", "I36", "I44")],
        "exclude_public": [t for t in tasks if not t["detail"]],
        "exclude_regraded": [
            t for t in tasks if t["id"] not in ("I01", "I14", "I22", "I44", "I45", "I46", "I48")
        ],
        "exclude_delayed": [t for t in tasks if t["id"] != "I33"],
        "original": [t for t in tasks if t["id"] <= "I30"],
        "expansion": [t for t in tasks if t["id"] > "I30"],
    }
    draws = lab_bootstrap(tasks, models)
    rows = []
    for key, model in models.items():
        for sample, subset in samples.items():
            n = len(subset)
            wins = sum(t["runs"][key]["strict"] for t in subset)
            low, high = wilson(wins, n)
            lo, hi = bounds(draws[key]) if sample == "all" else ("", "")
            rows.append(
                {
                    "model": model,
                    "sample": sample,
                    "n": n,
                    "strict": wins,
                    "percent": round(100 * wins / n, 2),
                    "wilson_low": round(low * 100, 2),
                    "wilson_high": round(high * 100, 2),
                    "lab_low": lo,
                    "lab_high": hi,
                }
            )
    pairs = []
    pvalues = []
    for x, y in itertools.combinations(models, 2):
        diffs = [t["runs"][x]["strict"] - t["runs"][y]["strict"] for t in tasks]
        a, b = diffs.count(1), diffs.count(-1)
        both = sum(t["runs"][x]["strict"] and t["runs"][y]["strict"] for t in tasks)
        lo, hi = bounds([a - b for a, b in zip(draws[x], draws[y], strict=True)])
        pvalues.append(exact(a, b))
        pairs.append(
            {
                "left": models[x],
                "right": models[y],
                "both": both,
                "left_only": a,
                "right_only": b,
                "neither": len(tasks) - a - b - both,
                "gap_pp": 100 * (a - b) / len(tasks),
                "lab_low": lo,
                "lab_high": hi,
            }
        )
    for row, p, q in zip(pairs, pvalues, holm(pvalues), strict=True):
        row.update(mcnemar_p=f"{p:.9g}", holm_p=f"{q:.9g}")
    out.mkdir(parents=True, exist_ok=True)
    write(out / "rates.csv", rows)
    write(out / "pairs.csv", pairs)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("index", type=Path)
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    raw = args.index.read_bytes()
    if hashlib.sha256(raw).hexdigest() != INDEX:
        raise ValueError("Unexpected index digest")
    export(json.loads(raw), args.output)
