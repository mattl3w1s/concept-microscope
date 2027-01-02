#!/usr/bin/env python3
"""11: move facts between models and ask one and two steps.    python3 confirm.py"""
import json
import pathlib
import sys
import time

import numpy as np

from judge import judge
from move import answer, ridge, state
from probe import train
from world import COUNTRY, LIVES, World

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parents[1] / "papers/11-use-a-moved-fact"
SHAPES = {"same": dict(layers=4, width=128), "other": dict(layers=6, width=96), "blank": dict(steps=0)}


def measure(receiver, sender, world, theirs):
    shared = world.person(np.concatenate([world.groups["taught"], world.groups["held"]]))
    unknown = world.person(world.groups["unknown"])
    (ask_city, city), (ask_country, country) = [world.questions("unknown", r) for r in (LIVES, COUNTRY)]
    cities = world.city[world.groups["unknown"]]
    differ = world.country[cities] != theirs.country[cities]
    their_answer = world.country0 + theirs.country[cities]
    row = {}
    for layer, tail in ((1, ""), (2, "_l2")):
        # the other shape is read two layers further up its six, in proportion
        at = layer if len(sender.layers) == 4 else round(layer * 1.5)
        moved = ridge(state(sender, shared, at), state(receiver, shared, layer))(state(sender, unknown, at))
        said_city, said_country = answer(receiver, ask_city, layer, moved), answer(receiver, ask_country, layer, moved)
        row["one" + tail] = float((said_city == city).mean())
        row["two" + tail] = float((said_country == country).mean())
        if layer == 1:
            row["own_table"] = float((said_country == country)[differ].mean())
            row["sender_table"] = float((said_country == their_answer)[differ].mean())
        else:
            wrong = said_city != city
            in_cities = (said_city >= world.city0) & (said_city < world.city0 + len(world.country))
            near = in_cities & (world.country[np.clip(said_city - world.city0, 0, len(world.country) - 1)]
                                == world.country[cities])
            row["near_l2"] = float(near[wrong].mean()) if wrong.any() else 1.0
    return row


def run(seeds, steps):
    rows, started = [], time.time()
    for seed in seeds:
        world, theirs = World(seed=seed), World(seed=seed, geography=1000 + seed)
        receiver = train(world, False, 100 + seed, steps=steps)
        own = [float((answer(receiver, p, 1, state(receiver, world.person(world.groups["held"]), 1)) == a).mean())
               for p, a in [world.questions("held", COUNTRY)]]
        for n, (name, shape) in enumerate(SHAPES.items()):
            sender = train(theirs, True, 200 + 100 * n + seed, **{"steps": steps, **shape})
            rows.append({"world": seed, "sender": name, "receiver_chains": own[0],
                         **measure(receiver, sender, world, theirs)})
        print(f"world {seed} done at {time.time() - started:.0f}s", flush=True)
    return rows


if __name__ == "__main__":
    smoke = "--smoke" in sys.argv
    rows = run(range(10, 20), 20 if smoke else 2000)
    out = pathlib.Path(sys.argv[-1]) if smoke else OUT
    out.mkdir(parents=True, exist_ok=True)
    (out / "results.json").write_text(json.dumps(rows, indent=1))
    result = judge(rows)
    (out / "verdict.json").write_text(json.dumps(result, indent=1))
    print(json.dumps(result, indent=1))
