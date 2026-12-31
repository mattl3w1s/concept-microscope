#!/usr/bin/env python3
"""Small string problems with exact answers, and the rules for choosing what to train on.

Standard library only. A cell is one (skill, length). A problem reads "s4821,377=" and
its answer "5198." so the checker is string equality.
"""
import random

SKILLS = ("add", "sub", "reverse", "sort", "count", "max")
TAGS = dict(zip(SKILLS, "asrocm"))
LENGTHS = tuple(range(1, 8))
CELLS = tuple((skill, n) for skill in SKILLS for n in LENGTHS)
CHARS = "_0123456789,=." + "".join(TAGS.values())  # "_" is padding
IDS = {c: i for i, c in enumerate(CHARS)}
MAX_PROMPT = 2 + 2 * max(LENGTHS) + 1   # tag, two numbers, comma, "="
MAX_ANSWER = max(LENGTHS) + 2           # one carry digit and "."
WIDTH = MAX_PROMPT + MAX_ANSWER


def number(rng, n):
    return "".join(rng.choice("0123456789") for _ in range(n))


def problem(rng, cell):
    """(prompt, answer) for one cell."""
    skill, n = cell
    a = number(rng, n)
    if skill in ("add", "sub"):
        b = number(rng, n)
        if skill == "sub":
            a, b = max(a, b), min(a, b)
        value = int(a) + int(b) if skill == "add" else int(a) - int(b)
        body, answer = f"{a},{b}", str(value).zfill(n)
    elif skill == "reverse":
        body, answer = a, a[::-1]
    elif skill == "sort":
        body, answer = a, "".join(sorted(a))
    elif skill == "count":
        digit = rng.choice(a)
        body, answer = f"{a},{digit}", str(a.count(digit))
    elif skill == "max":
        body, answer = a, max(a)
    else:
        raise ValueError(f"unknown skill {skill!r}")
    return f"{TAGS[skill]}{body}=", answer + "."


def held_out(seed, per_cell):
    """A fixed test set: {cell: [(prompt, answer), ...]}."""
    return {cell: [problem(random.Random(f"301:test:{seed}:{cell}:{i}"), cell)
                   for i in range(per_cell)] for cell in CELLS}


def natural(accepted, rng, count):
    """count training items drawn from what passed, in the proportions it passed."""
    pool = [(cell, item) for cell, items in accepted.items() for item in items]
    return [rng.choice(pool) for _ in range(count)] if pool else []


def balanced(accepted, rng, count):
    """count items with every cell that passed anything getting an equal share."""
    cells = [cell for cell, items in accepted.items() if items]
    if not cells:
        return []
    return [(cell, rng.choice(accepted[cell]))
            for cell in (cells[i % len(cells)] for i in range(count))]
