import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "experiments/01-starved-skills"))
from verdict import decide  # noqa: E402


class Verdict(unittest.TestCase):
    start = [0.5, 0.5, 0.5]

    def test_each_outcome(self):
        self.assertEqual(decide(self.start, [0.4] * 3, [0.5] * 3), "supported")
        self.assertEqual(decide(self.start, [0.6] * 3, [0.7] * 3), "held back but not lost")
        self.assertEqual(decide(self.start, [0.4] * 3, [0.41] * 3), "not supported")
        self.assertEqual(decide(self.start, [0.4] * 3, [0.6, 0.6, 0.4]), "unclear")

    def test_one_seed_above_the_start_is_not_support(self):
        self.assertEqual(decide(self.start, [0.4, 0.4, 0.55], [0.5, 0.5, 0.65]), "held back but not lost")


if __name__ == "__main__":
    unittest.main()
