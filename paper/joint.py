"""Regenerate the conditional analysis from the release's aggregate criterion ledger."""
import csv
from collections import Counter
from pathlib import Path


def categories(records):
    """Remove criterion names, report content and observation IDs from analysis inputs."""
    return [dict(case=e["case"], model=e["model"], route_tests=e["route_tests"],
                 missed=e["missed"], finding=int(bool(e["failed_findings"]))) for e in records]


def joint(tasks, source, regenerate=False):
    with source.open() as fp:
        records = list(csv.DictReader(fp))
    compact = Path(__file__).resolve().with_name("categories.csv")
    if regenerate:
        records = categories(records)
    evidence = {(r["case"], r["model"]): r for r in records}
    assert len(records) == len(evidence) == 470
    tables = {"response": Counter(), "detection": Counter()}
    isolated = {key: [] for key in tables}
    for t in tasks:
        for name, r in t["runs"].items():
            e = evidence.get((t["id"], name))
            assert (e is not None) == r["report"]
            if not e:
                continue
            e["strict"] = str(r["strict"])
            e["grounding"] = str(r["grounding"])
            if not r["complete"] or not t["after"]:
                continue
            key = "response" if t["after"] == "Response" else "detection"
            before = (r["grounding"] and not int(e["finding"]) and int(e["missed"]) == 0
                      and r["executed"].get("queue", True))
            success = r["executed"][key]
            assert (before and success) == r["strict"]
            if before and not success:
                isolated[key].append(t["id"])
            tables[key][before, success] += 1
    print("Execution as sole blocker", isolated)
    assert set(isolated["response"]) == {"I45"}
    eligible = [e for e in records if int(e["route_tests"])]
    good = [e for e in eligible if not int(e["missed"])]
    failed = [e for e in good if e["strict"] == "False"]
    print("Reports, checks, misses, retrieved all, failed after retrieving all", len(eligible),
          sum(int(e["route_tests"]) for e in eligible), sum(int(e["missed"]) for e in eligible),
          len(good), len(failed))
    print("Failed grounding, other report finding", Counter(
          (e["grounding"] == "False", bool(int(e["finding"]))) for e in failed))
    rows = []
    for title, c in zip(["Intervention", "Detection rule"], tables.values()):
        counts = [c[True,True], c[False,True], c[True,False], c[False,False], sum(c.values())]
        rows.append(title + " & " + " & ".join(map(str, counts)) + r" \\")
    out = Path(__file__).resolve().parent / "joint.tex"
    out.write_text("\n".join(rows) + "\n\\bottomrule\n")
    print(out)
    if regenerate:
        with compact.open("w",newline="") as f:
            writer = csv.DictWriter(f, fieldnames=["case", "model", "route_tests", "missed", "finding"],
                                    extrasaction="ignore", lineterminator="\n")
            writer.writeheader()
            writer.writerows(records)
        print(compact)
