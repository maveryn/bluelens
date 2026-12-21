"""Small public fixtures for scoring and service-independent execution."""

import importlib.util
import unittest

from grading import evaluate, outcome
from inbox import Inbox, checks


class Scoring(unittest.TestCase):
    def test_evidence_alternatives(self):
        item = dict(
            id="scope",
            critical=True,
            stage="investigation",
            weight=1,
            kind="judge",
            witness_sets=[["a", "b"], ["c"]],
        )
        votes = {"scope": {"pass": True, "reason": "Correct scope"}}
        for seen, expected in [({"a"}, False), ({"a", "b"}, True), ({"c"}, True)]:
            self.assertEqual(evaluate(item, seen, votes, {})["passed"], expected)
        votes["scope"]["pass"] = False
        self.assertFalse(evaluate(item, {"c"}, votes, {})["passed"])

    def test_gate_and_support(self):
        item = dict(
            id="action",
            critical=True,
            stage="response",
            weight=1,
            kind="response",
            checks=["denied", "preserved"],
        )
        good = evaluate(item, set(), {}, {"response": {"denied": True, "preserved": True}})
        bad = evaluate(item, set(), {}, {"response": {"denied": True, "preserved": False}})
        support = dict(critical=False, stage="investigation", passed=False)
        self.assertEqual(outcome([good]), (True, True, ""))
        self.assertEqual(outcome([good, support]), (True, False, ""))
        self.assertEqual(outcome([bad]), (False, False, "response"))
        self.assertEqual(outcome([good], complete=False), (False, False, "submission"))

    def test_detection(self):
        item = dict(
            id="rule",
            critical=True,
            stage="detection",
            weight=1,
            kind="detection",
            minimum_recall=1.0,
            maximum_fp=0,
        )
        for fp, fn, passed in [(0, 0, True), (0, 1, False), (1, 0, False)]:
            counts = dict(tp=3 - fn, tn=2 - fp, fn=fn, fp=fp)
            result = evaluate(item, set(), {}, {"detection": counts})
            self.assertEqual(result["passed"], passed)

    def test_queue(self):
        alerts = [
            dict(id=str(i), tenant="ab"[i // 6], available_s=i, summary="Review") for i in range(12)
        ]
        box = Inbox(dict(alerts=alerts, policy="Group by customer"), [{"fields": a} for a in alerts])
        key = dict(
            deadline_calls=3,
            acceptable_first=[["0", "1"]],
            clusters=[[str(i), str(i + 1)] for i in range(0, 12, 2)],
        )
        box.invoke("queue", {}, 1)
        self.assertIn("error", box.invoke("triage", {"groups": [["0", "6"]]}, 2))
        box.invoke("triage", {"groups": [["1", "0"]]}, 3)
        self.assertTrue(all(checks(box, key).values()))

    @unittest.skipUnless(importlib.util.find_spec("sigma"), "install requirements-sigma.txt")
    def test_sigma(self):
        from sigma_engine import execute
        from string_rule import check_literals

        rule = """title: Denied access
logsource:
  product: lab
  service: desk
detection:
  selection:
    result: denied
  condition: selection
"""
        rows = [{"row_id": "1", "result": "denied"}, {"row_id": "2", "result": "allowed"}]
        check_literals(rule)
        self.assertEqual(execute(rule, rows, ["result"], product="lab", service="desk"), {"1"})
        with self.assertRaises(ValueError):
            check_literals(rule.replace("denied", "den*"))
