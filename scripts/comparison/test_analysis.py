"""Controls for differences between scoring, submission and tool delivery."""

import unittest

from analyze import coverage, summarize
from export import annotate, rejection


def attempt(submitted, errors, stop, rejection_kind="", invalid=False):
    task = {"id": "example", "after": "Sigma", "runs": {"sol": {"executed": {"detection": True}}}}
    steps = [{"result": {"error": "wrong fields"} if err else {}} for err in errors]
    passed = "detection" in submitted and not invalid
    run = {
        "calls": len(steps),
        "first": "" if passed else "detection",
        "strict": passed,
        "full": passed,
        "executed": {"detection": passed},
        "stages": {"detection": passed},
    }
    trial = {"invalid_submission": "invalid"} if invalid else {"tp": 3, "tn": 15, "fp": 0, "fn": 0}
    annotate(
        task,
        run,
        submitted,
        steps,
        [] if passed else ["rule"],
        {"detection": trial},
        stop,
        rejection_kind,
    )
    return run


class Diagnostics(unittest.TestCase):
    def test_executed_rules(self):
        self.assertEqual(coverage({"tp": 0, "fp": 0, "fn": 6}), "zero_without_false_alerts")
        self.assertEqual(coverage({"tp": 210, "fp": 8, "fn": 8}), "partial_with_false_alerts")
        self.assertEqual(coverage({"tp": 269, "fp": 2, "fn": 0}), "full_with_false_alerts")

    def test_budget_stop_after_submission(self):
        both = attempt({"report", "detection"}, [False, False], "final_response_timeout")
        partial = attempt({"report"}, [False], "tool_budget")
        counts = summarize([both, partial])
        self.assertEqual(counts["complete"], 1)
        self.assertEqual(counts["incomplete_stops"], {"tool_budget": 1})
        self.assertEqual(counts["rules"], {"passed": 1, "missing": 1})

    def test_errors_are_not_rejections(self):
        ok = attempt(
            {"report", "detection"}, [True, True, False, True, False, False], "benchmark_completed"
        )
        invalid = attempt({"report", "detection"}, [False, False], "benchmark_completed", invalid=True)
        stopped = attempt(set(), [True], "protocol_error", "missing_method")
        counts = summarize([ok, invalid, stopped])
        self.assertEqual(ok["streak"], 2)
        self.assertEqual(counts["rejections"], {"missing_method": 1})
        self.assertEqual(counts["runs_with_errors"], 2)
        self.assertEqual(counts["error_returns"], 4)
        self.assertEqual(counts["pass_with_errors"], 1)
        self.assertEqual(counts["first_failure_when_complete"], {"detection": 1})
        self.assertEqual(counts["ungrounded"], 0)
        self.assertEqual(counts["rules"], {"invalid": 1, "missing": 1, "passed": 1})

    def test_rejected_call_must_be_undelivered(self):
        event = {
            "method": "item/started",
            "params": {
                "item": {"id": "call", "type": "dynamicToolCall", "arguments": {"args_json": "{}"}}
            },
        }
        record = {"events": [event], "budget_delivery": []}
        self.assertEqual(rejection(record), "missing_method")
        record["budget_delivery"].append({"call_id": "call"})
        with self.assertRaises(ValueError):
            rejection(record)


if __name__ == "__main__":
    unittest.main()
