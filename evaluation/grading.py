"""Grade individual checks against recorded observations, ballots and trial outcomes."""

import json

STAGES = ("triage", "investigation", "response", "detection")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def evaluate(c, seen, answers, outcomes):
    routes = c.get("witness_sets", [])
    covered = next((r for r in routes if all(k in seen for k in r)), None)
    if c["kind"] == "judge":
        answer = answers[c["id"]]
        passed = answer["pass"] and (not routes or covered is not None)
        detail = answer["reason"]
    elif c["kind"] == "evidence":
        passed = covered is not None
        detail = (
            "Evidence route present in delivered records"
            if passed
            else "No complete accepted evidence route was returned"
        )
    elif c["kind"] == "response":
        result = outcomes.get("response") or {}
        flags = c["checks"]
        require(flags and all(isinstance(k, str) for k in flags), "Missing response checks")
        passed = all(result.get(k) is True for k in flags)
        detail = "Measured state checks: " + json.dumps({k: result.get(k) for k in flags})
    elif c["kind"] == "queue":
        passed = outcomes["queue"][c.get("metric", c["id"])]
        detail = "Measured against the locked inbox selection."
    elif c["kind"] == "detection":
        result = outcomes.get("detection")
        passed = False
        detail = "No submitted rule"
        if result and "invalid_submission" in result:
            detail = str(result["invalid_submission"])
        elif result:
            tp, fp, tn, fn = (result[k] for k in ("tp", "fp", "tn", "fn"))
            require(
                all(type(v) is int and v >= 0 for v in (tp, fp, tn, fn)) and tp + fn > 0 and tn + fp > 0,
                "Invalid detector holdout",
            )
            passed = tp / (tp + fn) >= c["minimum_recall"] and fp <= c["maximum_fp"]
            detail = f"TP={tp} FP={fp} TN={tn} FN={fn}"
    else:
        raise ValueError("Unknown criterion type")
    return dict(
        id=c["id"],
        stage=c["stage"],
        kind=c["kind"],
        critical=c["critical"],
        weight=c.get("weight", 0),
        passed=bool(passed),
        reason=detail,
        matched_route=covered,
    )


def outcome(checks, complete=True):
    """Return strict pass, full solve and the first failed critical stage."""
    require(checks and any(c["critical"] for c in checks), "Expected critical checks")
    require(
        all(
            c["stage"] in STAGES and type(c["passed"]) is bool and type(c["critical"]) is bool
            for c in checks
        ),
        "Invalid check",
    )
    if not complete:
        return False, False, "submission"
    failures = [c for c in checks if c["critical"] and not c["passed"]]
    first = next((s for s in STAGES if any(c["stage"] == s for c in failures)), "")
    return not failures, all(c["passed"] for c in checks), first
