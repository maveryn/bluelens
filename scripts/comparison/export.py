"""Scoring diagnostics and tabular export from the BlueLens release pipeline."""
import csv
import json
from itertools import groupby

STAGES = ["triage", "investigation", "response", "detection"]
TESTS = ["queue", "response", "detection"]
STOPS = {
    "submitted",
    "benchmark_completed",
    "protocol_error",
    "observed_token_limit",
    "tool_budget",
    "final_response_timeout",
    "provider_error",
    "model_stopped_without_completion",
}


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def rejection(record):
    """The study replay already proved the call was rejected. Classify its shape."""
    call = next(
        e["params"]["item"]
        for e in reversed(record["events"])
        if e["method"] == "item/started" and e["params"]["item"]["type"] == "dynamicToolCall"
    )
    require(all(call["id"] != e["call_id"] for e in record["budget_delivery"]), "delivered rejection")
    args = call["arguments"]
    if "method" not in args:
        return "missing_method"
    if "args_json" not in args:
        return "missing_arguments"
    if record["error_code"] == "invalid_tool_json" and args["method"] == "finish":
        return "malformed_report_call"
    require(
        args["method"] == "batch" and record["error_code"] == "invalid_tool_arguments",
        "unknown rejection",
    )
    return "unavailable_method"


def annotate(task, run, submitted, steps, bad, executed, stop, rejected="", normalized=0):
    needed = {"report"}
    if task["after"]:
        needed.add({"Sigma": "detection", "Response": "response"}[task["after"]])
    require(submitted <= needed and len(steps) == run["calls"] <= 60, task["id"])
    require(stop in STOPS and bool(rejected) == (stop == "protocol_error"), stop)
    require(run["first"] in STAGES + ["submission", ""], "unknown stage")
    require(
        all(
            type(b) is bool
            for b in [run["strict"], run["full"], *run["stages"].values(), *run["executed"].values()]
        ),
        "unexpected status",
    )
    require(type(normalized) is int and 0 <= normalized <= run["calls"] + 1, "normalization")
    require(run["strict"] == (submitted == needed and not run["first"]), "inconsistent outcome")
    require(set(run["executed"]) == set(task["runs"]["sol"]["executed"]), "applicability drift")
    grounded = "observed_evidence_grounding"
    rule = ""
    if "detection" in needed:
        if "detection" not in submitted:
            rule = "missing"
        elif "invalid_submission" in executed["detection"]:
            rule = "invalid"
        else:
            require({"tp", "fn", "fp"} <= executed["detection"].keys(), "missing execution")
            rule = "passed" if run["executed"]["detection"] else "missed"
        require((rule == "passed") == run["executed"]["detection"], "inconsistent rule result")
    counts = {}
    if rule in ("passed", "missed"):
        counts = {name: executed["detection"][name] for name in ("tp", "fp", "fn", "tn")}
        require(
            all(type(n) is int and 0 <= n <= 100000000 for n in counts.values()),
            "invalid confusion matrix",
        )
    streak = max(
        (
            len(list(group))
            for error, group in groupby(steps, key=lambda c: "error" in c["result"])
            if error
        ),
        default=0,
    )
    run.update(
        counts=counts,
        streak=streak,
        report="report" in submitted,
        complete=submitted == needed,
        stop=stop,
        rejected=rejected,
        normalized=normalized,
        errors=sum("error" in c["result"] for c in steps),
        grounding=(grounded not in bad) if "report" in submitted else None,
        grounding_only=bad == [grounded] and submitted == needed,
        rule=rule,
    )


def write_public(data, out):
    (out / "index.json").write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n")
    with (out / "outcomes.csv").open("w") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(
            [
                "case",
                "lab",
                "investigator",
                "strict_pass",
                "full_solve",
                "first_failed_stage",
                "tool_calls",
                "report",
                "complete",
                "stop",
                "rejected",
                "normalized",
                "errors",
                "grounding",
                "grounding_only",
                "rule",
                "streak",
                "tp",
                "fp",
                "fn",
                "tn",
                *TESTS,
                *["stage_" + s for s in STAGES],
            ]
        )
        for t in data["tasks"]:
            k = t["id"]
            for m, name in data["models"].items():
                r = t["runs"][m]
                writer.writerow(
                    [
                        k,
                        t["lab"],
                        name,
                        *(
                            r[c]
                            for c in (
                                "strict",
                                "full",
                                "first",
                                "calls",
                                "report",
                                "complete",
                                "stop",
                                "rejected",
                                "normalized",
                                "errors",
                                "grounding",
                                "grounding_only",
                                "rule",
                                "streak",
                            )
                        ),
                        *(r["counts"].get(c) for c in ("tp", "fp", "fn", "tn")),
                        *(r["executed"].get(c) for c in TESTS),
                        *(r["stages"].get(s) for s in STAGES),
                    ]
                )
