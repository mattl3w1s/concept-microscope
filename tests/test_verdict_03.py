import importlib.util
import pathlib
import sys
import unittest

try:
    import mlx.core  # noqa: F401
except ImportError:
    mlx = None
else:
    mlx = True

ROOT = pathlib.Path(__file__).resolve().parents[1]


@unittest.skipUnless(mlx, "needs MLX")
class Verdict(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, str(ROOT / "experiments/03-reading-across"))
        spec = importlib.util.spec_from_file_location("run03", ROOT / "experiments/03-reading-across/run.py")
        cls.run03 = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.run03)

    def row(self, mapped):
        return {"own": 1.0, "mapped": mapped, "random": 0.2, "shuffled": 0.1}

    def test_carries(self):
        self.assertEqual(self.run03.carries([self.row(.7)] * 3), "supported")
        self.assertEqual(self.run03.carries([self.row(.3)] * 3), "not supported")
        self.assertEqual(self.run03.carries([self.row(.55)] * 3), "unclear")
        self.assertEqual(self.run03.carries([self.row(.7), self.row(.7), self.row(.25)]), "unclear")

    def test_differ(self):
        self.assertEqual(self.run03.differ([([.6, .5], [.2, .2])]), "supported")
        self.assertEqual(self.run03.differ([([.2, .2], [.2, .2])]), "not supported")
        self.assertEqual(self.run03.differ([([.5, .3], [.25, .2])]), "unclear")


if __name__ == "__main__":
    unittest.main()
