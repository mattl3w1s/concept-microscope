#!/usr/bin/env python3
"""08b probe: can a policy borrow a skill it never learned?

The receiver only ever saw targets on the right of the base. The sender saw both sides.
The map between them is fitted on right-side states alone, so nothing about the left
reaches the receiver except through the sender.

    python3 borrow.py
"""
import itertools
import statistics

import mlx.core as mx

from arm import Reach
from imitate import Policy, demonstrate, train
from stitch import drive, from_, linear_map, up_to

CUT = 2
SEEDS = (0, 1, 2)


def main():
    for links in (2, 3):
        world = Reach(links)
        everywhere = demonstrate(world, 2000, 0)
        world.half = 1
        right = demonstrate(world, 2000, 1)
        fit = demonstrate(world, 40, 77)[0]
        world.half = 0
        both = demonstrate(world, 40, 78)[0]          # diagnostic: a map that has seen both sides
        world.half = 1
        senders = [train(*everywhere, links, seed=s) for s in SEEDS]
        receivers = [train(*right, links, seed=s) for s in SEEDS]
        mx.random.seed(100)
        blank = Policy(everywhere[0].shape[1], links)
        scores = {}
        for side, name in ((1, "right"), (-1, "left")):
            world.half = side
            for s, r in itertools.product(range(3), range(3)):
                receiver = receivers[r]
                target = up_to(receiver, fit, CUT)
                scores.setdefault((name, "receiver alone"), []).append(drive(world, receiver))
                scores.setdefault((name, "sender alone"), []).append(drive(world, senders[s]))
                for who, source in (("borrowed", senders[s]), ("blank", blank)):
                    f = linear_map(up_to(source, fit, CUT), target)
                    scores.setdefault((name, who), []).append(
                        drive(world, lambda x: from_(receiver, f(up_to(source, x, CUT)), CUT)))
                    g = linear_map(up_to(source, both, CUT), up_to(receiver, both, CUT))
                    scores.setdefault((name, who + ", map saw both sides"), []).append(
                        drive(world, lambda x: from_(receiver, g(up_to(source, x, CUT)), CUT)))
        for (side, who), v in scores.items():
            print(f"{links} links, targets on the {side}: {who} {statistics.median(v):.3f} [{min(v):.2f}-{max(v):.2f}]", flush=True)


if __name__ == "__main__":
    main()
