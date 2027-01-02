import json
import pathlib
import sys
import unittest

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "experiments/08-robot-reach"))
from alarm import GROUPS, balanced, calibrate, hidden_share, judge


def rows(reliance, success):
    return [{"group": g, "goal": 0.2 if i < 10 else 0.9, "reliance": reliance(i), "success": success(i),
             "share_score": 0.5} for g in GROUPS for i in range(20)]


class Alarm(unittest.TestCase):
    def test_coin_and_perfect(self):
        failing = [True] * 5 + [False] * 15
        self.assertEqual(balanced([True] * 20, failing), 0.5)
        self.assertEqual(balanced(failing, failing), 1.0)

    def test_level_separates(self):
        scores, failing = [0.1, 0.2, 0.8, 0.9], [True, True, False, False]
        level = calibrate(scores, failing)
        self.assertEqual([s < level for s in scores], failing)

    def test_verdicts(self):
        good = judge(rows(lambda i: 0.5 if i < 10 else 0.9, lambda i: 1.0))
        self.assertEqual(good["groups"]["same"]["verdict"], "supported")
        flat = judge(rows(lambda i: 0.9, lambda i: 1.0))
        self.assertEqual(flat["groups"]["same"]["verdict"], "not supported")

    def test_numpy_rows_can_be_saved(self):
        data = rows(lambda i: np.float64(i), lambda i: np.float64(1.0))
        for r in data:
            r["goal"] = np.float64(r["goal"])
        json.dumps(judge(data))

    def test_one_sided_group_has_no_verdict(self):
        data = rows(lambda i: i, lambda i: 1.0)
        for r in data:
            if r["group"] == "shorter":
                r["goal"] = 0.9
        self.assertEqual(judge(data)["groups"]["shorter"]["verdict"], "no verdict")

    def test_one_sided_calibration(self):
        data = rows(lambda i: i, lambda i: 1.0)
        for r in data:
            r["goal"] = 0.9
        self.assertIn("no verdict", judge(data)["verdict"])

    def test_hidden_shares_in_range(self):
        shares = [hidden_share(s) for s in range(1000, 1060)]
        self.assertTrue(all(0.9 <= s <= 0.995 for s in shares))


if __name__ == "__main__":
    unittest.main()
