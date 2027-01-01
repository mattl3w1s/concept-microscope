import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "experiments/02-concept-formation"))
import stages  # noqa: E402


def row(step, by_rule, pulls):
    return {"step": step, "by_rule": by_rule, "pull": dict(zip(("color", "shape", "height", "width"), pulls))}


ONE = row(1, [.26, .62, .77], [0, 0, 0, 1])
LIKE = row(2, [.04, .31, .91], [.48, .56, .27, .3])
DONE = row(3, [0, .01, 1], [.3, .4, .2, .22])
EVERYTHING = row(0, [1, 1, 1], [0, 0, 0, 0])


class Stages(unittest.TestCase):
    def test_each(self):
        self.assertEqual([stages.stage(r) for r in (EVERYTHING, ONE, LIKE, DONE)],
                         [None, "one feature", "likeness", "concept"])

    def test_order_and_verdict(self):
        self.assertTrue(stages.in_order(stages.firsts([EVERYTHING, ONE, LIKE, DONE])))
        self.assertFalse(stages.in_order(stages.firsts([LIKE | {"step": 1}, ONE | {"step": 2}, DONE])))
        self.assertFalse(stages.in_order(stages.firsts([ONE, DONE])))
        self.assertEqual([stages.verdict(p) for p in ([1, 1, 1], [1, 1, 0], [1, 0, 0])],
                         ["supported", "unclear", "not supported"])


if __name__ == "__main__":
    unittest.main()
