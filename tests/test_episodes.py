import pathlib
import random
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "experiments/02-concept-formation"))
import episodes as e  # noqa: E402


def blocks(tokens):
    return [(tokens[i:i + 4], tokens[i + 4], tokens[i + 5]) for i in range(0, e.LENGTH, e.BLOCK)]


class Episodes(unittest.TestCase):
    def test_name_follows_the_rule(self):
        rng = random.Random(0)
        for kind in ("confounded", "open", "conflict"):
            for _ in range(200):
                tokens, pair, _ = e.episode(rng, kind)
                self.assertEqual(len(tokens), e.LENGTH)
                seen = {}
                for features, mark, name in blocks(tokens):
                    self.assertEqual([f // 2 for f in features], [0, 1, 2, 3])
                    self.assertEqual(seen.setdefault((features[pair[0]], features[pair[1]]), name), name)

    def test_the_mark_agrees_except_where_it_should_not(self):
        rng = random.Random(1)
        for _ in range(200):
            for kind in ("confounded", "conflict"):
                tokens, _, pointed = e.episode(rng, kind)
                *shown, last = blocks(tokens)
                meaning = {mark: name for _, mark, name in shown}
                self.assertEqual(len(set(meaning.values())), len(meaning))
                if last[1] in meaning:
                    self.assertEqual(meaning[last[1]], pointed)
                self.assertEqual(pointed == last[2], kind == "confounded")

    def test_open_marks_carry_nothing(self):
        rng = random.Random(2)
        same = total = 0
        for _ in range(2000):
            tokens, _, pointed = e.episode(rng, "open")
            self.assertIsNone(pointed)
            seen = blocks(tokens)
            total += 1
            same += seen[0][1] - e.MARK == seen[0][2] - e.NAME
        self.assertAlmostEqual(same / total, 0.25, delta=0.04)


if __name__ == "__main__":
    unittest.main()
