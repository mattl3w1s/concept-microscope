import importlib.util
import pathlib
import unittest

path = pathlib.Path(__file__).resolve().parents[1] / "experiments/06-using-across/stitch_rules.py"
spec = importlib.util.spec_from_file_location("verdict_06", path)
v = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v)


def row(rotation, linear):
    return {"own": 1.0, "sender rotation": rotation, "sender linear": linear,
            "blank rotation": 0.25, "blank linear": 0.25}


class Rules(unittest.TestCase):
    def test_kept_is_the_share_of_the_gain_over_the_blank(self):
        self.assertAlmostEqual(v.kept(row(0.25, 0.625), "linear"), 0.5)

    def test_linear_against_rotation(self):
        self.assertEqual(v.linear_over_rotation([row(0.4, 0.6)] * 5), "supported")
        self.assertEqual(v.linear_over_rotation([row(0.4, 0.41)] * 5), "not supported")
        self.assertEqual(v.linear_over_rotation([row(0.4, 0.6)] * 3 + [row(0.6, 0.4)] * 2), "unclear")

    def test_usable(self):
        self.assertEqual(v.usable([row(0, 0.7)] * 5), "supported")
        self.assertEqual(v.usable([row(0, 0.7)] * 4 + [row(0, 0.3)]), "unclear")
        self.assertEqual(v.usable([row(0, 0.3)] * 5), "not supported")


if __name__ == "__main__":
    unittest.main()
