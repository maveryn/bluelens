"""Review 2 aggregation and evidence-aware replay of the released examples."""

from grading import STAGES, evaluate, outcome, require


def score(criteria, votes, *, complete, report=True):
    """Validate the complete set of binary decisions before applying critical gates."""
    require(
        type(complete) is bool and type(report) is bool,
        "Expected binary submission flags",
    )
    require(not complete or report, "Completion requires a report")
    keys = [c["id"] for c in criteria]
    require(len(keys) == len(set(keys)) and keys, "Expected unique criterion IDs")
    require(type(votes) is dict, "Expected a vote map")
    require(
        all(c["stage"] in STAGES and type(c["critical"]) is bool for c in criteria)
        and any(c["critical"] for c in criteria),
        "Invalid rubric",
    )
    if not report:
        require(not votes, "Votes without a report")
        return {
            "strict": False,
            "full": False,
            "first": "submission",
            "critical_misses": None,
            "supporting_misses": None,
        }
    require(
        set(keys) == set(votes) and all(type(v) is bool for v in votes.values()),
        "Missing, extra or non-binary votes",
    )
    checks = [dict(c, passed=votes[c["id"]]) for c in criteria]
    strict, full, first = outcome(checks, complete)
    return {
        "strict": strict,
        "full": full,
        "first": first,
        "critical_misses": [
            c["id"] for c in checks if c["critical"] and not c["passed"]
        ],
        "supporting_misses": [
            c["id"] for c in checks if not c["critical"] and not c["passed"]
        ],
    }


def delivered(steps):
    """Count returned records before the accepted report, never hits outside a page."""
    seen = set()
    for step in steps:
        method, data = step["tool"], step["result"]
        if method == "finish" and data.get("accepted") is True:
            return seen
        if method in ("search", "get"):
            for row in data.get("records", []):
                seen.add(row["id"])
            if data.get("record"):
                seen.add(data["record"]["id"])
    raise ValueError("No report lock")


def replay(example, model):
    """Recompute machine checks and combine with archived report and grounding votes."""
    run = example["runs"][model]
    seen = delivered(run["steps"])
    require(
        len(seen) == run["seen"] and run["report"].strip(),
        "Returned evidence or report differs",
    )
    votes = run["votes"].copy()
    for c in example["rubric"]:
        if c["kind"] == "judge":
            continue
        check = evaluate(c, seen, {}, run["executed"])
        require(
            check["passed"] is votes[c["id"]],
            "Inconsistent machine decision " + c["id"],
        )
    return score(example["rubric"], votes, complete=True)


def judge_inputs(rubric, instructions, assignment, report, observations):
    """Build independent review inputs, omitting model identity and mechanical results."""
    require(isinstance(report, str) and report.strip(), "No locked report")
    parts = {"report": {}, "grounding": {}}
    for item in rubric:
        if item["kind"] == "judge":
            part = "grounding" if item["grounding"] else "report"
            parts[part][item["id"]] = item["requirement"]
    require(parts["report"] and len(parts["grounding"]) == 1, "Missing judge criteria")
    return {
        key: {
            "instructions": instructions,
            "assignment": assignment,
            "report": report,
            "observations": observations,
            "criteria": checks,
        }
        for key, checks in parts.items()
    }
