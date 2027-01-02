#!/usr/bin/env python3
"""Probe: move a fact about a person from one model into another, then ask one and two steps.

The sender was told where the "unknown" people live; the receiver was not. A linear map,
fitted on people both know, turns the sender's state at the person's name into the
receiver's. The receiver then continues from that state. Not a result.
"""
import sys

import mlx.core as mx
import numpy as np

from probe import train
from world import COUNTRY, LIVES, World


def state(model, people, layer):
    """Residual at the name after `layer` blocks. The name is first, so nothing else reaches it."""
    x = model.embedding(mx.array(people)[:, None])
    for block in model.layers[:layer]:
        x = block(x)
    return np.array(x[:, 0])


def answer(model, prompts, layer, injected):
    """Answers with the name's residual replaced after `layer` blocks."""
    x = model.embedding(mx.array(prompts))
    for i in range(len(model.layers) + 1):
        if i == layer:
            x = mx.concatenate([mx.array(injected)[:, None], x[:, 1:]], 1)
        if i < len(model.layers):
            # causal: later positions read the replaced state from here on
            x = model.layers[i](x)
    return np.array(model.embedding.as_linear(model.norm(x))[:, -1].argmax(-1))


def ridge(a, b, strength=1e-2):
    ma, mb = a.mean(0), b.mean(0)
    x, y = (a - ma).astype(np.float64), (b - mb).astype(np.float64)
    w = np.linalg.solve(x.T @ x + strength * np.eye(x.shape[1]), x.T @ y)
    return lambda s: ((s - ma) @ w + mb).astype(np.float32)


def main():
    # geographies differ: the sender's countries are not the receiver's
    other = "--other-geography" in sys.argv
    world, theirs = World(), World(geography=7 if other else None)
    receiver = train(world, told_unknown=False, seed=0)
    senders = {"sender": train(theirs, True, 1), "sender 6x96": train(theirs, True, 2, layers=6, width=96),
               "blank": train(theirs, True, 3, steps=0)}
    shared = world.person(np.concatenate([world.groups["taught"], world.groups["held"]]))
    unknown = world.person(world.groups["unknown"])
    questions = [world.questions("unknown", r) for r in (LIVES, COUNTRY)]
    for layer in range(0, 5):
        own = state(receiver, unknown, layer)
        line = [f"layer {layer}  receiver alone: " + " ".join(
            f"{(answer(receiver, p, layer, own) == a).mean():.2f}" for p, a in questions)]
        for name, sender in senders.items():
            at = min(layer, len(sender.layers)) if len(sender.layers) == 4 else round(layer * 1.5)
            moved = ridge(state(sender, shared, at), state(receiver, shared, layer))(state(sender, unknown, at))
            one, two = [answer(receiver, p, layer, moved) == a for p, a in questions]
            text = (f"{name}: one {one.mean():.2f} two {two.mean():.2f} "
                    f"two-if-one {two[one].mean() if one.any() else float('nan'):.2f}")
            if other:
                # only cities the two geographies place differently
                said = answer(receiver, questions[1][0], layer, moved)
                cities = world.city[world.groups["unknown"]]
                differ = world.country[cities] != theirs.country[cities]
                their = world.country0 + theirs.country[cities]
                text += (f" [differing {differ.sum()}: receiver's {(said == questions[1][1])[differ].mean():.2f}"
                         f" sender's {(said == their)[differ].mean():.2f}]")
            line.append(text)
        print("  |  ".join(line), flush=True)


if __name__ == "__main__":
    main()
