"""Rule-finding episodes with a misleading clue. Standard library only.

A block has four two-valued features and a mark. In each episode two of the features,
chosen at random, decide a block's name, and the four names are dealt out at random.
The model sees named examples and then must name the next block, so the rule can only
be learned from the episode.

The mark is the clue. "confounded": it agrees with the name in every block, so it is
enough on its own. "open": it is random and tells nothing. "conflict": it agrees in the
examples and points to a wrong name on the last block.
"""
import itertools
import random

PAIRS = tuple(itertools.combinations(range(4), 2))
FEATURE = 0          # tokens 0-7: feature f with value v is 2*f + v
MARK = 8             # tokens 8-11
NAME = 12            # tokens 12-15
VOCABULARY = 16
EXAMPLES = 12        # named blocks before the one to name
BLOCK = 6            # five tokens of block, one of name
LENGTH = (EXAMPLES + 1) * BLOCK


def episode(rng, kind):
    """(tokens, rule, name the mark points to on the last block).

    tokens ends with the last block's true name; its input is everything before that.
    """
    pair = rng.choice(PAIRS)
    names = rng.sample(range(4), 4)
    marks = rng.sample(range(4), 4)          # marks[name] in confounded and conflict
    tokens = []
    for index in range(EXAMPLES + 1):
        values = [rng.randrange(2) for _ in range(4)]
        name = names[2 * values[pair[0]] + values[pair[1]]]
        if kind == "open":
            mark = rng.randrange(4)
        elif kind == "conflict" and index == EXAMPLES:
            mark = marks[rng.choice([n for n in range(4) if n != name])]
        elif kind in ("confounded", "conflict"):
            mark = marks[name]
        else:
            raise ValueError(f"unknown kind {kind!r}")
        tokens += [2 * f + v for f, v in enumerate(values)] + [MARK + mark, NAME + name]
    pointed = None if kind == "open" else NAME + marks.index(mark)
    return tokens, pair, pointed


def batch(rng, size, confounded_share):
    """Training episodes: each is confounded with the given probability, otherwise open."""
    return [episode(rng, "confounded" if rng.random() < confounded_share else "open")[0]
            for _ in range(size)]
