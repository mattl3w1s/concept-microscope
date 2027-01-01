import pathlib
import random
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "experiments/02d-bloom"))
import worlds as w  # noqa: E402


def options(tokens, start):
    """The four option texts before ANS, by letter."""
    words = [w.TOKENS[t] for t in tokens[:start - 1]]
    at = [i for i, t in enumerate(words) if t in w.LETTERS]
    return {words[i]: tuple(words[i + 1:j]) for i, j in zip(at, at[1:] + [len(words)])}


class Bloom(unittest.TestCase):
    def test_episodes_fit_the_context_and_options_differ(self):
        for name in w.WORLDS:
            wd, rng = w.world(name), random.Random(1)
            for level in w.LEVELS:
                for _ in range(300):
                    tokens, start, check = w.episode(rng, wd, level, w.pool(wd, False))
                    self.assertLessEqual(len(tokens), w.LENGTH + 1)
                    if level == "create":
                        self.assertTrue(check(tuple(w.TOKENS[t] for t in tokens[start:])))
                    else:
                        found = options(tokens, start)
                        self.assertEqual(sorted(found), w.LETTERS)
                        self.assertIn(w.TOKENS[tokens[start]], w.LETTERS)

    def test_exactly_one_option_is_right_when_applying(self):
        wd, rng = w.world("kinds"), random.Random(2)
        for _ in range(300):
            tokens, start, _ = w.episode(rng, wd, "apply", w.pool(wd, False))
            words = [w.TOKENS[t] for t in tokens]
            asked = words[words.index("Q-apply") + 1]
            at = words.index(asked)                      # [ name word name word ]
            definition = words[at + 1:at + 4:2]
            right = [k for k, thing in options(tokens, start).items() if wd.fits(thing, definition)]
            self.assertEqual(right, [words[start]])

    def test_held_out_definitions_are_never_in_training(self):
        for name in w.WORLDS:
            wd = w.world(name)
            kept, used = w.pool(wd, True), w.pool(wd, False)
            self.assertFalse(set(kept) & set(used))
            self.assertGreater(len(kept), 10)

    def test_procedures(self):
        self.assertEqual(w.run(("inc", "p0", "swap", "p3"), ("d7", "d1", "d2", "d3")), ("d3", "d1", "d2", "d0"))
        self.assertEqual(w.run(("copy", "p3", "dec", "p0"), ("d1", "d2", "d3", "d4")), ("d3", "d2", "d3", "d4"))

    def test_junk_written_by_a_model_is_wrong_not_an_error(self):
        for name in w.WORLDS:
            wd = w.world(name)
            _, _, check = w.episode(random.Random(4), wd, "create", w.pool(wd, True))
            self.assertFalse(check(("ANS", "p3'", "[", "A")))

    def test_chance_of_guessing_something_to_create(self):
        wd, rng = w.world("kinds"), random.Random(3)
        checks = [w.episode(rng, wd, "create", w.pool(wd, True))[2] for _ in range(200)]
        self.assertLess(w.chance(wd, "create", checks, 5000), 0.05)
        self.assertEqual(w.chance(wd, "apply", checks), 0.25)


if __name__ == "__main__":
    unittest.main()
