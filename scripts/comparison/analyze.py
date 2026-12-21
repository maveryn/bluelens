"""Recount the 500 outcomes from a downloaded public explorer v4 index."""

import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path

INDEX = "e5c9c19cdf6f598e84c56d8cb7be1db8502cdaa0bb0ec347332bb5b58c3b213b"


def coverage(counts):
    if counts["tp"] == 0:
        recall = "zero"
    elif counts["fn"]:
        recall = "partial"
    else:
        recall = "full"
    return recall + ("_with_false_alerts" if counts["fp"] else "_without_false_alerts")


def summarize(rows):
    done = [r for r in rows if r["complete"]]
    submitted = [r for r in rows if r["report"]]
    errors = [r for r in rows if r["errors"]]
    return {
        "runs": len(rows),
        "strict": sum(r["strict"] for r in rows),
        "full": sum(r["full"] for r in rows),
        "reports": len(submitted),
        "complete": len(done),
        "rejections": dict(Counter(r["rejected"] for r in rows if r["rejected"])),
        "incomplete_stops": dict(Counter(r["stop"] for r in rows if not r["complete"])),
        "first_failure_when_complete": dict(Counter(r["first"] for r in done if not r["strict"])),
        "error_returns": sum(r["errors"] for r in errors),
        "runs_with_errors": len(errors),
        "complete_with_errors": sum(r["complete"] for r in errors),
        "pass_with_errors": sum(r["strict"] for r in errors),
        "ungrounded": sum(not r["grounding"] for r in submitted),
        "grounding_only": sum(r["grounding_only"] for r in done),
        "rules": dict(Counter(r["rule"] for r in rows if r["rule"])),
        "failed_executions": dict(Counter(coverage(r["counts"]) for r in rows if r["rule"] == "missed")),
        "execution": {
            key: {
                "n": sum(key in r["executed"] for r in rows),
                "passed": sum(r["executed"].get(key, False) for r in rows),
                "also_passed_case": sum(r["executed"].get(key, False) and r["strict"] for r in rows),
            }
            for key in ["queue", "response", "detection"]
        },
    }


def analyze(data):
    cases = data["tasks"]
    if (
        len(cases) != 50
        or {t["id"] for t in cases} != {f"I{i:02}" for i in range(1, 51)}
        or len(data["models"]) != 10
    ):
        raise ValueError("Expected ten models on I01–I50")
    for t in cases:
        if t["runs"].keys() != data["models"].keys():
            raise ValueError("Unpaired runs on " + t["id"])
        for r in t["runs"].values():
            if (r["full"] and not r["strict"]) or (r["strict"] and not r["complete"]):
                raise ValueError("Inconsistent submission or solve flags")
            if r["report"] != (r["grounding"] is not None):
                raise ValueError("Missing report or evidence decision")
    return {
        "all": summarize([r for t in cases for r in t["runs"].values()]),
        "case_pass_histogram": dict(
            sorted(Counter(sum(r["strict"] for r in t["runs"].values()) for t in cases).items())
        ),
        "no_pass": [t["id"] for t in cases if not any(r["strict"] for r in t["runs"].values())],
        "models": {v: summarize([t["runs"][k] for t in cases]) for k, v in data["models"].items()},
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("index", type=Path)
    raw = cli.parse_args().index.read_bytes()
    if hashlib.sha256(raw).hexdigest() != INDEX:
        raise ValueError("Expected the pinned v4 index")
    print(json.dumps(analyze(json.loads(raw)), indent=2))
