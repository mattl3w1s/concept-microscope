#!/usr/bin/env python3
"""A Vygotsky-Sakharov style sorting game, and labels for the ways of getting it wrong.

Blocks differ in color, shape, height and width. Four nonsense names are fixed by height
and width together; color and shape never matter. Our own block set and words, not the
original 22 blocks. Standard library only.

    python3 game.py     how often a player picking at random earns each label
"""
import collections
import itertools
import random

FEATURES = {"color": ("red", "blue", "green", "yellow", "white"),
            "shape": ("circle", "square", "triangle", "hexagon", "star", "oval"),
            "height": ("tall", "flat"), "width": ("wide", "narrow")}
Block = collections.namedtuple("Block", FEATURES)
BLOCKS = tuple(Block(*values) for values in itertools.product(*FEATURES.values()))
NAMES = {("tall", "wide"): "dax", ("flat", "wide"): "wug",
         ("tall", "narrow"): "toma", ("flat", "narrow"): "zib"}


def name(block):
    return NAMES[(block.height, block.width)]


def deal(rng, count=22, confound=None):
    """count different blocks, all four names present. With confound="color" (or "shape"),
    each name keeps to one value of that feature, so a shortcut gives the right answer."""
    if confound:
        values = rng.sample(FEATURES[confound], len(NAMES))
        allowed = dict(zip(NAMES.values(), values))
        pool = [b for b in BLOCKS if getattr(b, confound) == allowed[name(b)]]
    else:
        pool = list(BLOCKS)
    while True:
        board = rng.sample(pool, count)
        if len({name(b) for b in board}) == len(NAMES):
            return board


def shares(a, b):
    return any(x == y for x, y in zip(a, b))


def label(picked, exemplar, board, name_of=name):
    """One label for one attempt: picked is the ordered list chosen to go with exemplar.

    Checked from the strictest down:
      concept      exactly the blocks with the exemplar's name
      one feature  exactly the blocks sharing one single feature value with the exemplar
      associative  every pick shares some value with the exemplar
      chain        every pick shares some value with the pick before it
      heap         none of these
    """
    others = [b for b in board if b != exemplar]
    picks = [b for b in picked if b != exemplar]
    if not picks:
        return "heap"
    chosen = set(picks)
    if chosen == {b for b in others if name_of(b) == name_of(exemplar)}:
        return "concept"
    for feature in FEATURES:
        if chosen == {b for b in others if getattr(b, feature) == getattr(exemplar, feature)}:
            return "one feature"
    if all(shares(b, exemplar) for b in picks):
        return "associative"
    if all(shares(a, b) for a, b in zip([exemplar] + picks, picks)):
        return "chain"
    return "heap"


def pseudoconcept(on_confounded, on_open):
    """Right where a shortcut works and wrong where it does not."""
    return on_confounded == "concept" and on_open != "concept"


def chance(rng, picks, trials=20000):
    """How often each label goes to a player who picks this many blocks at random."""
    seen = collections.Counter()
    for _ in range(trials):
        board = deal(rng)
        exemplar, *others = board
        seen[label(rng.sample(others, picks), exemplar, board)] += 1
    return {key: seen[key] / trials for key in
            ("concept", "one feature", "associative", "chain", "heap")}


if __name__ == "__main__":
    for picks in (2, 3, 5, 8):
        print(picks, "picks", {k: f"{v:.2f}" for k, v in chance(random.Random(0), picks).items()})
