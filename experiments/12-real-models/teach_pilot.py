#!/usr/bin/env python3
"""12b pilot: does clipping and a falling learning rate make the teaching stable?

    python teach_pilot.py MODEL

Seed 1, the pilot seed. Taught quality is the share right with the adapter on.
"""
import random
import sys
import time

import torch

import control
from gate import FIRST, LAST, PLACES, Adapter
from move import load


def main():
    Adapter.forward = control.name_only
    cities = list(PLACES)
    for label, how in (("clip", {"clip": 1.0}), ("clip and decay", {"clip": 1.0, "decay": True})):
        rng, started = random.Random(1), time.time()
        torch.manual_seed(1)
        people = rng.sample([f"{f} {l}" for f in FIRST for l in LAST], 280)
        home = {p: rng.choice(cities) for p in people}
        model, tok = load(sys.argv[1])
        print(label, flush=True)
        control.teach(model, tok, home, 18, rng, **how)
        got = control.ask(model, tok, people, "{p} lives in the city of", cities, adapter=True)
        share = sum(g == home[p] for g, p in zip(got, people)) / len(people)
        print(f"{label}: taught {share:.2f} ({time.time() - started:.0f}s)", flush=True)
        del model
        torch.mps.empty_cache()


if __name__ == "__main__":
    main()
