import importlib.util
import pathlib
import unittest

path = pathlib.Path(__file__).resolve().parents[1] / "experiments/10-own-success/judge.py"
spec = importlib.util.spec_from_file_location("judge10", path)
judge10 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(judge10)
NAMES = ("hindsight-all", "hindsight-all-readout", "hindsight-all-averaged", "successes-averaged",
         "everything", "everything-averaged")


def seeds(level):
    return [{n: [level.get(n, 0.1)] * 17 for n in NAMES} for _ in range(12)]


class Judge(unittest.TestCase):
    def test_reads_rounds(self):
        runs = judge10.read("a   round 0: 0.10  quarters\na   round 1: 0.20  quarters\n")
        self.assertEqual(runs, {"a": [0.1, 0.2]})

    def test_supported_and_not(self):
        out = judge10.judge(seeds({"hindsight-all-averaged": 0.4, "successes-averaged": 0.3}))
        self.assertEqual([out[h]["verdict"] for h in ("H1", "H2", "H3")], ["supported"] * 3)
        self.assertEqual(judge10.judge(seeds({}))["H1"]["verdict"], "not supported")

    def test_missing_seed_is_refused(self):
        with self.assertRaises(AssertionError):
            judge10.judge(seeds({})[:11])


if __name__ == "__main__":
    unittest.main()
