"""Recount failure overlap and diagnostic sensitivity without inference or rescoring."""

import argparse
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path

from analyze import INDEX, analyze

ROOT = Path(__file__).resolve().parents[2]
ORDER = ("triage", "investigation", "response", "detection")


def require(value, key):
    if not value:
        raise ValueError(f"inconsistent records: {key}")


def rows(path):
    with path.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def emit(path, records):
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(records[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)


def section(group):
    complete = [r for r in group if r["complete"]]
    failures = [r for r in complete if not r["strict"]]
    result = dict(
        n=len(group),
        strict=sum(r["strict"] for r in group),
        incomplete=len(group) - len(complete),
        complete=len(complete),
        failed_complete=len(failures),
        multiple_stages=sum(len(r["bad"]) > 1 for r in failures),
    )
    for stage in ORDER:
        result[stage + "_n"] = sum(stage in r["stages"] for r in complete)
        result[stage + "_first"] = sum(r["first"] == stage for r in failures)
        result[stage + "_any"] = sum(stage in r["bad"] for r in failures)
    return result


def contrast(group, endpoint):
    eligible = [r for r in group if endpoint in r["executed"] and r["complete"]]
    totals = Counter()
    for r in eligible:
        passed = r["executed"][endpoint]
        report_failure = not r["grounding"] or r["finding"]
        other = not report_failure and not r["missed"] and r["executed"].get("queue", True)
        require((passed and other) == r["strict"], (r["key"], "joint"))
        totals[
            "both"
            if passed and other
            else "test_only"
            if passed
            else "other_only"
            if other
            else "neither"
        ] += 1
        if passed and not other:
            totals["also_report"] += int(report_failure)
            totals["still_fail_without_grounding"] += int(not r["grounding_only"])
        if other and not passed:
            totals[r["rule"] or "state"] += 1
    return dict(complete=len(eligible), **totals)


def joined(data, ledger):
    evidence = {x["case"] + "/" + x["model"]: x for x in ledger}
    require(len(evidence) == len(ledger) == 470, "duplicate or missing reports")
    result = {}
    for t in data["tasks"]:
        for model, r in t["runs"].items():
            key = t["id"] + "/" + model
            e = evidence.get(key)
            require(bool(e) == r["report"], key)
            bad = [s for s in ORDER if r["stages"].get(s) is False] if e else []
            if e:
                require(0 <= int(e["missed"]) <= int(e["route_tests"]), key)
                require(e["finding"] in ("0", "1"), key)
                passed = (
                    r["complete"]
                    and r["grounding"]
                    and not int(e["finding"])
                    and int(e["missed"]) == 0
                    and all(r["executed"].values())
                )
                require(passed == r["strict"], (key, "strict outcome"))
            else:
                require(not r["strict"], key)
            if r["complete"]:
                require((not bad) == r["strict"] and r["first"] == (bad or [""])[0], key)
            result[key] = dict(
                **r,
                key=key,
                bad=bad,
                model=model,
                case=t["id"],
                queue=t["queue"],
                missed=int(e["missed"]) if e else None,
                finding=bool(e and int(e["finding"])),
            )
    return result


def build(index, out):
    require(hashlib.sha256(index.read_bytes()).hexdigest() == INDEX, "index revision")
    data = json.loads(index.read_bytes())
    analyze(data)
    current = joined(data, rows(ROOT / "paper/categories.csv"))
    out.mkdir(exist_ok=True, parents=True)
    all_runs = list(current.values())
    groups = {
        "all": all_runs,
        "assigned": [r for r in all_runs if not r["queue"]],
        "queue": [r for r in all_runs if r["queue"]],
        "exclude_owner": [r for r in all_runs if r["case"] not in data["reviewed_cases"]],
    }
    groups.update({m: [r for r in all_runs if r["model"] == m] for m in data["models"]})
    emit(out / "stages.csv", [dict(group=g, **section(rs)) for g, rs in groups.items()])
    summary = {
        "joint": {
            g: {k: contrast(rs, k) for k in ("response", "detection")} for g, rs in groups.items()
        },
        "later": {
            s: Counter(k for r in all_runs if r["complete"] and r["first"] == s for k in r["bad"][1:])
            for s in ORDER
        },
    }
    (out / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("index", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    build(args.index, args.out)
