import pathlib
import random
import sys
import unittest

try:
    import mlx.core  # noqa: F401
except ImportError:
    have_mlx = False
else:
    have_mlx = True

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "experiments/02-concept-formation"))


@unittest.skipUnless(have_mlx, "needs MLX")
class Sorting(unittest.TestCase):
    def test_every_verdict_token_matches_the_rule(self):
        import game
        import sorting
        rng = random.Random(0)
        for _ in range(100):
            tokens = sorting.episode(rng)
            self.assertEqual(len(tokens), 49)
            self.assertEqual([i for i, t in enumerate(tokens) if t >= sorting.SAME], sorting.VERDICTS)
        for exemplar, rule, board, _ in sorting.boards()[:20]:
            mates = [b for b in board[1:] if sorting.belongs(b, exemplar, rule)]
            self.assertTrue(mates)
            self.assertEqual(game.label(mates, exemplar, board, lambda b: tuple(b[i] for i in rule)), "concept")


if __name__ == "__main__":
    unittest.main()
