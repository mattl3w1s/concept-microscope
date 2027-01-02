import importlib.util
import pathlib
import unittest

path = pathlib.Path(__file__).resolve().parents[1] / "experiments/12-real-models/judge.py"
spec = importlib.util.spec_from_file_location("judge12", path)
judge12 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(judge12)


def run(own, other, mispaired=0.05):
    rows = [{"sender_city": 0.8, "sender_country": 0.7}]
    for shared, bad in ((240, False), (60, False), (240, True)):
        for depth in (0.45, 0.6):
            for who, v in (("own", mispaired if bad else own), ("other's", 0.05 if bad else other)):
                rows.append({"shared": shared, "mispaired": bad, "depth": depth, "who": who, "city": v, "country": v})
    return {"rows": rows}


class Judge(unittest.TestCase):
    def test_verdicts(self):
        self.assertEqual(judge12.judge([run(0.5, 0.05)] * 6)["H1"]["verdict"], "supported")
        self.assertEqual(judge12.judge([run(0.05, 0.05)] * 6)["H2"]["verdict"], "not supported")
        mixed = [run(0.5, 0.05)] * 4 + [run(0.2, 0.05)] * 2
        self.assertEqual(judge12.judge(mixed)["H1"]["verdict"], "unclear")

    def test_a_working_mispaired_map_voids(self):
        self.assertIn("void", judge12.judge([run(0.5, 0.05, mispaired=0.5)] * 6)["H1"]["verdict"])

    def test_a_model_that_did_not_learn_gives_no_verdict(self):
        good = dict(run(0.5, 0.05), learned={"sender": 0.99, "receiver": 0.95})
        bad = dict(run(0.5, 0.05), learned={"sender": 0.99, "receiver": 0.6})
        self.assertEqual(judge12.judge([good] * 6)["H1"]["verdict"], "supported")
        self.assertIn("no verdict", judge12.judge([good] * 5 + [bad])["H1"]["verdict"])


if __name__ == "__main__":
    unittest.main()
