import pathlib
import random
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "experiments/01-starved-skills"))
import tasks  # noqa: E402


class Problems(unittest.TestCase):
    def test_answers_are_right_and_fit(self):
        rng = random.Random(0)
        for skill, n in tasks.CELLS:
            for _ in range(200):
                prompt, answer = tasks.problem(rng, (skill, n))
                body = prompt[1:-1].split(",")
                a, value = body[0], answer[:-1]
                expect = {"add": lambda: str(int(a) + int(body[1])).zfill(n),
                          "sub": lambda: str(int(a) - int(body[1])).zfill(n),
                          "reverse": lambda: a[::-1], "sort": lambda: "".join(sorted(a)),
                          "count": lambda: str(a.count(body[1])), "max": lambda: max(a)}[skill]()
                self.assertEqual(value, expect, prompt)
                self.assertLessEqual(len(prompt), tasks.MAX_PROMPT)
                self.assertLessEqual(len(answer), tasks.MAX_ANSWER)
                self.assertTrue(set(prompt + answer) <= set(tasks.CHARS))

    def test_held_out_is_fixed(self):
        self.assertEqual(tasks.held_out(1, 3), tasks.held_out(1, 3))
        self.assertNotEqual(tasks.held_out(1, 3), tasks.held_out(2, 3))


class Choosing(unittest.TestCase):
    ACCEPTED = {"a": [1] * 90, "b": [2] * 10, "c": []}

    def cells(self, pick):
        got = [cell for cell, _ in pick(self.ACCEPTED, random.Random(0), 1000)]
        return {cell: got.count(cell) for cell in set(got)}

    def test_natural_keeps_the_proportions_that_passed(self):
        self.assertAlmostEqual(self.cells(tasks.natural)["a"], 900, delta=40)

    def test_balanced_gives_equal_shares_and_skips_empty_cells(self):
        self.assertEqual(self.cells(tasks.balanced), {"a": 500, "b": 500})

    def test_nothing_accepted(self):
        for pick in (tasks.natural, tasks.balanced):
            self.assertEqual(pick({"a": []}, random.Random(0), 10), [])


if __name__ == "__main__":
    unittest.main()
