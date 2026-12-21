import unittest

from closeout import contrast, section


class FailureCounts(unittest.TestCase):
    def test_incomplete_is_separate_and_later_stages_overlap(self):
        one = dict(strict=False, complete=True, gates=["a", "b"], first="investigation",
                   stages={"investigation": False, "response": False},
                   bad=["investigation", "response"])
        result = section([one, {**one, "complete": False}])
        self.assertEqual(result["incomplete"], 1)
        self.assertEqual(result["multiple_stages"], 1)
        self.assertEqual(result["response_n"], 1)
        self.assertEqual(result["response_first"], 0)
        self.assertEqual(result["response_any"], 1)
        self.assertEqual(result["detection_n"], 0)

    def test_passed_action_with_failed_queue(self):
        one = dict(key="a", complete=True, executed={"response": True, "queue": False},
                   strict=False, grounding=True, finding=False, missed=0, grounding_only=False)
        result = contrast([one], "response")
        self.assertEqual(result["test_only"], 1)
        self.assertEqual(result["also_report"], 0)
        self.assertEqual(result["still_fail_without_grounding"], 1)
        with self.assertRaises(ValueError):
            contrast([{**one, "strict": True}], "response")

    def test_invalid_is_distinct_from_missed_and_missing(self):
        one = dict(key="b", complete=True, executed={"detection": False}, strict=False,
                   grounding=True, finding=False, missed=0, gates=["rule"], rule="invalid")
        result = contrast([one, {**one, "rule": "missed"}, {**one, "complete": False}], "detection")
        self.assertEqual((result["other_only"], result["invalid"], result["missed"]), (2, 1, 1))
