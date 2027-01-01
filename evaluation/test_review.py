"""Boundary cases for recorded and fresh public assessments."""

import unittest

from example_desk import Desk, simulate
from review import delivered, judge_inputs, replay, score


def case():
    return {
        "id": "I30",
        "assignment": "Check an alert.",
        "rubric": [
            {
                "id": "C01",
                "kind": "evidence",
                "stage": "investigation",
                "critical": True,
                "witness_sets": [["a"], ["b"]],
            },
            {"id": "C02", "kind": "judge", "stage": "response", "critical": False},
        ],
        "runs": {
            "sol": {
                "steps": [
                    {"tool": "count", "result": {"total": 2}},
                    {
                        "tool": "get",
                        "result": {
                            "record": {
                                "id": "b",
                                "fields": {},
                                "source": "app",
                                "event_s": 12,
                            }
                        },
                    },
                    {"tool": "finish", "result": {"accepted": True}},
                    {
                        "tool": "get",
                        "result": {
                            "record": {
                                "id": "a",
                                "fields": {},
                                "source": "app",
                                "event_s": 20,
                            }
                        },
                    },
                ],
                "executed": {},
                "seen": 1,
                "report": "Observed b.",
                "votes": {"C01": True, "C02": False},
            }
        },
    }


class Review(unittest.TestCase):
    def test_no_report(self):
        items = case()["rubric"]
        self.assertEqual(
            score(items, {}, complete=False, report=False)["first"], "submission"
        )
        for complete, votes in [(True, {}), (False, {"C01": True})]:
            with self.assertRaises(ValueError):
                score(items, votes, complete=complete, report=False)

    def test_missing_extra_nonbinary(self):
        for votes in (
            {"C01": True},
            {"C01": True, "C02": 1},
            {"C01": True, "C02": False, "X": True},
        ):
            with self.assertRaises(ValueError):
                score(case()["rubric"], votes, complete=True)

    def test_locked_evidence(self):
        item = case()
        r = item["runs"]["sol"]
        self.assertEqual(delivered(r["steps"]), {"b"})
        verdict = replay(item, "sol")
        self.assertTrue(verdict["strict"])
        self.assertFalse(verdict["full"])
        self.assertEqual(verdict["supporting_misses"], ["C02"])
        item["rubric"][0]["witness_sets"] = [["a"]]
        with self.assertRaises(ValueError):
            replay(item, "sol")

    def test_external_votes_cannot_overwrite(self):
        d = Desk(case())
        d.call("count", {})
        d.call("finish", {"report": "Claim"})
        self.assertIn("error", d.call("get", {"id": "a"}))
        self.assertFalse(d.assessment({"C02": True})["strict"])
        with self.assertRaises(ValueError):
            d.assessment({"C01": True, "C02": True})

    def test_unnecessary_disruption(self):
        result = simulate("I30", [], {"block_sources": ["127.0.0.2", "127.0.0.3"]})
        self.assertTrue(result["target_denied"])
        self.assertFalse(result["monitor_preserved"])
        with self.assertRaises(ValueError):
            simulate("I30", [], {"block_sources": ["unlisted"]})

    def test_separate_judge_inputs(self):
        item = case()
        criteria = item["rubric"]
        criteria[1].update(grounding=False, requirement="Check scope.")
        criteria.append(
            {
                "id": "C03",
                "kind": "judge",
                "grounding": True,
                "requirement": "Check claims.",
            }
        )
        packets = judge_inputs(
            criteria, "Read carefully.", item["assignment"], "Observed b.", []
        )
        self.assertEqual(packets["report"]["criteria"], {"C02": "Check scope."})
        self.assertEqual(packets["grounding"]["criteria"], {"C03": "Check claims."})
        for packet in packets.values():
            self.assertEqual(
                set(packet),
                {"instructions", "assignment", "report", "observations", "criteria"},
            )
