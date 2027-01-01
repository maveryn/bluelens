"""Verify the BlueLens public release. No model credentials or third-party packages."""

import argparse
import csv
import hashlib
import json
import sys
import tempfile
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "evaluation"))
sys.path.insert(0, str(ROOT / "scripts/comparison"))
from grading import outcome
from analyze import INDEX, analyze
from export import write_public
from closeout import build
from uncertainty import export as intervals

BASE = "https://huggingface.co/datasets/maveryn/bluelens-explorer/resolve/7f847ff02031cf3a0196d92fce23808ca722300d/v4/"


def require(ok, label):
    if not ok:
        raise ValueError(f"Release mismatch: {label}")


def verify(folder, download):
    def read(name, digest=None):
        if download:
            with urllib.request.urlopen(BASE + name, timeout=60) as response:
                (folder / name).write_bytes(response.read())
        raw = (folder / name).read_bytes()
        if digest:
            require(hashlib.sha256(raw).hexdigest() == digest, name)
        return raw

    index = json.loads(read("index.json", INDEX))
    results = analyze(index)
    replays = 0
    for case in index["tasks"]:
        if not case["detail"]:
            continue
        key = case["id"]
        detail = json.loads(read(key + ".json", case["sha256"]))
        require(detail["id"] == key and set(detail["runs"]) == set(index["replays"]), key)
        for model, run in detail["runs"].items():
            summary = case["runs"][model]
            label = f"{key}/{model}"
            require(len(run["steps"]) == summary["calls"], label)
            require(sum(s["tool"] == "finish" for s in run["steps"]) == 1 and run["report"], label)
            require(
                outcome(run["checks"]) == tuple(summary[f] for f in ("strict", "full", "first")), label
            )
            for test, passed in summary["executed"].items():
                flags = [c["passed"] for c in run["checks"] if c["kind"] == test and c["critical"]]
                require(flags and all(flags) == passed, label + "/" + test)
            replays += 1
    require(replays == 20, "number of detailed attempts")
    print(f"Verified {replays} replays against recorded calls and criterion decisions.")
    with (ROOT / "docs/validation/totals.csv").open() as f:
        counts = list(csv.DictReader(f))
    require([r["model"] for r in counts] == [*results["models"], "All"], "model order")
    for row in counts:
        model = row["model"]
        tally = results["all"] if model == "All" else results["models"][model]
        require(
            [int(row[k]) for k in ("n", "reviewed_strict", "reviewed_full")]
            == [tally[k] for k in ("runs", "strict", "full")],
            model,
        )
        print(f"{model:27} {tally['strict']:3}/{tally['runs']} strict, {tally['full']:3} full")
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp)
        write_public(index, out)
        require((out / "outcomes.csv").read_bytes() == read("outcomes.csv"), "CSV vs JSON")
        build(folder / "index.json", out)
        intervals(index, out)
        for file in ("rates.csv", "pairs.csv", "closeout/stages.csv", "closeout/summary.json"):
            require(
                (ROOT / "docs/statistics" / file).read_bytes() == (out / Path(file).name).read_bytes(),
                file,
            )
    print("Verified strict outcomes, stage counts, joint results, rates and all 45 paired comparisons.")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--data", type=Path, help="Use a local copy of the v4 directory offline")
    args = cli.parse_args()
    if args.data:
        verify(args.data, False)
    else:
        with tempfile.TemporaryDirectory() as tmp:
            verify(Path(tmp), True)
