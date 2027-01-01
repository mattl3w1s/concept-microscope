import pathlib
import sys
import unittest

try:
    import mujoco  # noqa: F401
except ImportError:
    have = False
else:
    have = True

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "experiments/08-robot-reach"))


@unittest.skipUnless(have, "needs MuJoCo")
class Arm(unittest.TestCase):
    def test_the_controller_reaches_with_two_three_and_four_links(self):
        import numpy as np
        from arm import STEPS, Reach
        for links in (2, 3, 4):
            world, rng, hits = Reach(links), np.random.default_rng(1), 0
            for _ in range(20):
                world.reset(rng)
                self.assertEqual(world.observe().shape, (3 * links + 4,))
                for _ in range(STEPS):
                    world.step(world.expert())
                hits += world.reached()
            self.assertGreaterEqual(hits, 18, links)


if __name__ == "__main__":
    unittest.main()
