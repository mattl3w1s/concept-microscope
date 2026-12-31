import importlib.util
import math
import pathlib
import unittest

path = pathlib.Path(__file__).resolve().parents[1] / "experiments/02-concept-formation/verdict.py"
spec = importlib.util.spec_from_file_location("verdict02", path)
v = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v)


def rows(*pairs):
    return [{"step": i, "confounded": a, "conflict": b} for i, (a, b) in enumerate(pairs)]


class Verdict(unittest.TestCase):
    def test_rule_step_needs_three_in_a_row(self):
        self.assertEqual(v.rule_step(rows((1, .95), (1, .2), (1, .9), (1, .9), (1, .9))), 2)
        self.assertEqual(v.rule_step(rows((1, .95), (1, .95))), math.inf)

    def test_pseudoconcept_only_before_the_rule(self):
        self.assertTrue(v.pseudoconcept(rows((1, .1), (1, 1), (1, 1), (1, 1))))
        self.assertFalse(v.pseudoconcept(rows((.9, .8), (1, 1), (1, 1), (1, 1), (1, .1))))

    def test_delay_verdicts(self):
        up = dict(zip(v.SHARES, (1, 2, 3, math.inf, math.inf)))
        flat = dict.fromkeys(v.SHARES, 5)
        dip = dict(zip(v.SHARES, (1, 0, 3, 4, 5)))
        self.assertEqual(v.delays([up] * 3), "supported")
        self.assertEqual(v.delays([up, flat, flat]), "not supported")
        self.assertEqual(v.delays([up, up, dip]), "unclear")

    def test_pseudoconcept_verdicts(self):
        self.assertEqual(v.passes_through([True] * 6), "supported")
        self.assertEqual(v.passes_through([False] * 6), "not supported")
        self.assertEqual(v.passes_through([True, False]), "unclear")


if __name__ == "__main__":
    unittest.main()
