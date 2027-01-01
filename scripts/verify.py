"""Verify the public baseline files and recompute results with no credentials."""

import argparse
import csv
import hashlib
import json
import sys
import tempfile
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "evaluation"))
from grading import require
from review import replay, score

REVISION = "6d178f7e47aebfea419f70ca3c1d37361f54c551"
MANIFEST = "c0e222849d3af8519d2a8a6865dd0abcc58e27fdaa1c314d18fb2362c7bd1f34"
BASE = f"https://huggingface.co/datasets/maveryn/bluelens-explorer/resolve/{REVISION}/baselines/"
FEATURED = {"I30", "I37", "I43", "I44", "I49"}
GPT = {"luna", "sol6", "sol", "terra"}
OPEN = {"deepseek", "mistral", "qwen", "minimax", "glm"}
FILES = {"checks.csv", "catalog.json", "outcomes.csv"} | {n + ".json" for n in FEATURED}


def files(folder, download=False):
    """Accept only the fixed file list, and never overwrite a local mismatch."""

    def read(name, digest):
        path = folder / name
        if download and not path.exists():
            require(not path.is_symlink(), "Refusing symlink")
            with urllib.request.urlopen(BASE + name, timeout=90) as response:
                buf = response.read()
            require(hashlib.sha256(buf).hexdigest() == digest, name)
            with path.open("xb") as f:
                f.write(buf)
        buf = path.read_bytes()
        require(
            hashlib.sha256(buf).hexdigest() == digest, "Checksum mismatch for " + name
        )
        return buf

    manifest = json.loads(read("manifest.json", MANIFEST))
    require(set(manifest) == FILES, "Unexpected release files")
    for name, digest in manifest.items():
        read(name, digest)


def bit(value):
    require(value in ("0", "1"), "Expected a binary value")
    return value == "1"


def verify(folder, download=False):
    files(folder, download)
    catalog = json.loads((folder / "catalog.json").read_bytes())
    cases = {c["id"]: c for c in catalog["tasks"]}
    models = catalog["models"]
    require(
        len(catalog["tasks"]) == 50
        and set(cases) == {f"I{i:02}" for i in range(1, 51)},
        "Case roster",
    )
    require(set(models) == GPT | OPEN | {"kimi"}, "Investigator roster")
    expected = {
        (n, a, m)
        for n in cases
        for a, panel in (("Codex", models), ("OpenHands", OPEN))
        for m in panel
    }
    votes = defaultdict(dict)

    def key(r):
        return r["case"], r["harness"], r["model"]

    with (folder / "checks.csv").open(newline="") as f:
        for r in csv.DictReader(f):
            k = key(r)
            require(
                k in expected and r["criterion"] not in votes[k],
                "Unexpected or repeated vote",
            )
            votes[k][r["criterion"]] = bit(r["passed"])
    totals = defaultdict(Counter)
    failures = defaultdict(Counter)
    attempts = {}
    metadata = {}
    with (folder / "outcomes.csv").open(newline="") as f:
        for r in csv.DictReader(f):
            k = key(r)
            n, a, m = k
            require(
                k in expected and k not in attempts and r["investigator"] == models[m],
                "Invalid model-case pair",
            )
            require(
                r["lab"] == cases[n]["lab"]
                and r["effort"] == ("medium" if m in GPT else "high"),
                "Assignment mismatch",
            )
            complete, report = bit(r["complete"]), bit(r["report"])
            verdict = score(
                cases[n]["criteria"], votes.get(k, {}), complete=complete, report=report
            )
            require(
                (verdict["strict"], verdict["full"], verdict["first"])
                == (
                    bit(r["strict_pass"]),
                    bit(r["full_solve"]),
                    r["first_failed_stage"],
                ),
                str(k),
            )
            attempts[k] = verdict
            metadata[k] = (complete, bit(r["sdk_recovered"]))
            for group in [a, (a, m)] + ([a + " shared"] if m in OPEN else []):
                totals[group].update(
                    starts=1,
                    strict=int(verdict["strict"]),
                    full=int(verdict["full"]),
                    complete=int(complete),
                )
            failures[a][verdict["first"] or "passed"] += 1
    require(set(attempts) == expected, "Missing results")
    for n in sorted(FEATURED):
        d = json.loads((folder / (n + ".json")).read_bytes())
        require(
            d["id"] == n
            and set(d["runs"]) == GPT
            and d["assignment"].split() == cases[n]["assignment"].split(),
            n,
        )
        require(
            [
                {k: c[k] for k in ("id", "kind", "critical", "stage", "grounding")}
                for c in d["rubric"]
            ]
            == cases[n]["criteria"],
            n,
        )
        for m, r in d["runs"].items():
            k = (n, "Codex", m)
            require(r["votes"] == votes[k] and replay(d, m) == attempts[k], str(k))
    print(
        f"Verified {len(attempts)} outcomes, {len(votes)} reports, {sum(map(len, votes.values()))} decisions and 20 replays."
    )
    print("Harness / model                       Complete   Strict   Full    Starts")
    for a in ("Codex", "OpenHands"):
        for g in [(a, m) for m in models if (a, m) in totals] + [a, a + " shared"]:
            t = totals[g]
            label = a + " / " + models[g[1]] if isinstance(g, tuple) else g
            print(
                f"{label:39} {t['complete']:4}      {t['strict']:4}    {t['full']:4}    {t['starts']:4}"
            )
        print("First failed stage or pass", dict(failures[a]))
    pairs = [((n, "Codex", m), (n, "OpenHands", m)) for n in cases for m in OPEN]
    for label, subset in [
        ("Shared", pairs),
        (
            "Both complete",
            [(a, b) for a, b in pairs if metadata[a][0] and metadata[b][0]],
        ),
        ("Without SDK recovery", [(a, b) for a, b in pairs if not metadata[b][1]]),
    ]:
        print(label, len(subset), "pairs (Codex only, OpenHands only, both, neither)")
        for metric in ("strict", "full"):
            table = Counter(
                (attempts[a][metric], attempts[b][metric]) for a, b in subset
            )
            print(
                metric,
                table[True, False],
                table[False, True],
                table[True, True],
                table[False, False],
            )
    return totals


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument(
        "--data", type=Path, help="Read a complete baselines folder offline"
    )
    group.add_argument(
        "--save", type=Path, help="Download verified files here and retain them"
    )
    args = parser.parse_args()
    if args.data:
        verify(args.data)
    elif args.save:
        args.save.mkdir(parents=True, exist_ok=True)
        verify(args.save, True)
    else:
        with tempfile.TemporaryDirectory() as tmp:
            verify(Path(tmp), True)
