import pathlib
import sys
import unittest

try:
    import mlx.core  # noqa: F401
    import mujoco  # noqa: F401
except ImportError:
    have = False
else:
    have = True

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "experiments/08-robot-reach"))


@unittest.skipUnless(have, "needs MLX and MuJoCo")
class Rules(unittest.TestCase):
    def rows(self, reliance, success):
        return [{"share": s, "goal": g / 10, "reliance": reliance(g), "success": success(g)}
                for s in (1, 2, 3) for g in range(8)]

    def test_verdicts(self):
        import predict
        self.assertEqual(predict.verdict(self.rows(lambda g: g, lambda g: 1.0))[0], "supported")
        self.assertEqual(predict.verdict(self.rows(lambda g: g, lambda g: g))[0], "unclear")
        self.assertEqual(predict.verdict(self.rows(lambda g: -g, lambda g: 1.0))[0], "not supported")

    def test_no_spread_no_verdict(self):
        import predict
        rows = [{"share": s, "goal": 0.5, "reliance": g, "success": 1.0} for s in (1, 2, 3) for g in range(8)]
        self.assertEqual(predict.verdict(rows)[0], "no verdict")


if __name__ == "__main__":
    unittest.main()
