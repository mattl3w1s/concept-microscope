import importlib.util
import json
import pathlib
import unittest

HERE = pathlib.Path(__file__).resolve().parents[1] / "experiments/11-use-a-moved-fact"


def load(name):
    spec = importlib.util.spec_from_file_location(f"moved_{name}", HERE / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


judge = load("judge").judge


def rows(one, own, theirs, two_l2, one_l2):
    base = {"one": 0.05, "two": 0.2, "own_table": 0.2, "sender_table": 0.2, "one_l2": 0.05, "two_l2": 0.2, "near_l2": 0.25}
    trained = {**base, "one": one, "own_table": own, "sender_table": theirs, "two_l2": two_l2, "one_l2": one_l2}
    return [{"sender": s, **(base if s == "blank" else trained)} for _ in range(10) for s in ("same", "other", "blank")]


class Judge(unittest.TestCase):
    def test_supported(self):
        out = judge(rows(0.8, 0.8, 0.05, 0.85, 0.15))
        self.assertEqual([out[h]["verdict"] for h in ("H1", "H2", "H3")], ["supported"] * 3)
        json.dumps(out)

    def test_not_supported(self):
        out = judge(rows(0.05, 0.2, 0.2, 0.2, 0.05))
        self.assertEqual([out[h]["verdict"] for h in ("H1", "H2", "H3")], ["not supported"] * 3)

    def test_smuggled_country_is_not_support(self):
        self.assertNotEqual(judge(rows(0.8, 0.2, 0.8, 0.2, 0.05))["H2"]["verdict"], "supported")


if __name__ == "__main__":
    unittest.main()
