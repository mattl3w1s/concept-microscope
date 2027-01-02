#!/usr/bin/env python3
"""Probe: how many people must both models know for the map to work? Not a result."""
import numpy as np

from move import answer, ridge, state
from probe import train
from world import COUNTRY, LIVES, World


def main():
    world, theirs = World(seed=0), World(seed=0, geography=7)
    receiver, sender = train(world, False, 0), train(theirs, True, 1)
    shared = world.person(np.random.default_rng(0).permutation(
        np.concatenate([world.groups["taught"], world.groups["held"]])))
    unknown = world.person(world.groups["unknown"])
    for count in (500, 256, 128, 64, 32):
        moved = ridge(state(sender, shared[:count], 1), state(receiver, shared[:count], 1))(state(sender, unknown, 1))
        one, two = [(answer(receiver, p, 1, moved) == a).mean()
                    for p, a in (world.questions("unknown", LIVES), world.questions("unknown", COUNTRY))]
        print(f"map fitted on {count:3} people (width 128): city {one:.2f}  country {two:.2f}", flush=True)


if __name__ == "__main__":
    main()
