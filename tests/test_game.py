import pathlib
import random
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "experiments/02-concept-formation"))
import game  # noqa: E402
from game import Block  # noqa: E402

EXEMPLAR = Block("red", "circle", "tall", "wide")
SAME_NAME = Block("blue", "square", "tall", "wide")
SAME_COLOR = Block("red", "star", "flat", "narrow")
LIKE_PREVIOUS = Block("green", "star", "flat", "narrow")   # nothing of the exemplar's
UNLIKE = Block("yellow", "oval", "flat", "narrow")
BOARD = [EXEMPLAR, SAME_NAME, SAME_COLOR, LIKE_PREVIOUS, UNLIKE]


class Labels(unittest.TestCase):
    def check(self, picks, expected):
        self.assertEqual(game.label(picks, EXEMPLAR, BOARD), expected)

    def test_each_label(self):
        self.check([SAME_NAME], "concept")
        self.check([SAME_COLOR], "one feature")
        self.check([SAME_NAME, SAME_COLOR], "associative")
        self.check([SAME_COLOR, LIKE_PREVIOUS], "chain")
        self.check([UNLIKE], "heap")
        self.check([], "heap")

    def test_pseudoconcept_needs_both_boards(self):
        self.assertTrue(game.pseudoconcept("concept", "one feature"))
        self.assertFalse(game.pseudoconcept("concept", "concept"))
        self.assertFalse(game.pseudoconcept("heap", "heap"))


class Boards(unittest.TestCase):
    def test_confounded_board_lets_the_shortcut_win(self):
        rng = random.Random(0)
        for feature in ("color", "shape"):
            for _ in range(50):
                board = game.deal(rng, count=18, confound=feature)
                self.assertEqual(len(set(board)), 18)
                for a in board:
                    for b in board:
                        self.assertEqual(game.name(a) == game.name(b),
                                         getattr(a, feature) == getattr(b, feature))


if __name__ == "__main__":
    unittest.main()
