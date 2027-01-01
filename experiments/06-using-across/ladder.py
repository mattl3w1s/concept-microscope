#!/usr/bin/env python3
"""06: what does it take for one model to use another's memory of the examples?

Experiment 03 mapped model A's states after one layer into model B with a rotation, and
B could barely use them. Here the map gets stronger in steps:

    rotation   center, rotation, one scale (experiment 03's map)
    linear     any linear map
    mlp        a two-layer network

each fitted either to *match* B's states on the same text, or *through* B, to make B give
the answer that goes with A's memory. Every map is also fitted with a sender that has
random weights: what it reaches was done by the map and the receiver, not by anything
the sender learned. B as its own sender is the check that fitting works at all.

    python3 ladder.py --pilot
"""
import argparse
import json
import pathlib
import sys

import mlx.core as mx
import mlx.nn as nn
import mlx.optimizers as optim
from mlx.utils import tree_map

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "03-reading-across"))
from pilot import Model, load, rotation_map  # noqa: E402
from use_pilot import EXAMPLE, pairs, run, share  # noqa: E402

STEPS, BATCH = 1500, 256
SHAPES = ("linear", "mlp")
GOALS = ("match", "through")


def memory(model, ids):
    """States after the first layer at the example positions."""
    return model.layers[0](model.embedding(ids))[:, :EXAMPLE]


def network(shape, width):
    if shape == "linear":
        return nn.Linear(width, width)
    return nn.Sequential(nn.Linear(width, 4 * width), nn.GELU(), nn.Linear(4 * width, width))


def fit(shape, goal, source, target, b, ys, name_x, steps, seed):
    """source, target: (pairs, EXAMPLE, width) for sender and receiver on the X episodes."""
    mx.random.seed(seed)
    width = source.shape[-1]
    net = network(shape, width)
    optimizer = optim.Adam(learning_rate=3e-3)
    # sizes differ between models; put the sender's states on a common footing
    mean, spread = source.mean((0, 1)), source.reshape(-1, width).std(0) + 1e-6
    to_mean, to_spread = target.mean((0, 1)), target.reshape(-1, width).std(0) + 1e-6

    def apply(net, x):
        return net((x - mean) / spread) * to_spread + to_mean

    def loss(net, i):
        out = apply(net, source[i])
        if goal == "match":
            return (((out - target[i]) / to_spread) ** 2).mean()
        value = mx.concatenate([out, b.layers[0](b.embedding(ys[i]))[:, EXAMPLE:]], axis=1)
        for layer in b.layers[1:]:
            value = layer(value)
        return nn.losses.cross_entropy(b.embedding.as_linear(b.norm(value[:, -1])), name_x[i], reduction="mean")

    grad = nn.value_and_grad(net, loss)
    for step in range(steps):
        i = mx.random.randint(0, source.shape[0], (BATCH,), key=mx.random.key(seed * 100000 + step))
        _, gradients = grad(net, i)
        optimizer.update(net, gradients)
        mx.eval(net.parameters(), optimizer.state)
    return lambda x: apply(net, x)


def measure(a, b, blank, fit_set, test, steps):
    """Share of test pairs where B gives the answer for A's episode, for every map."""
    fit_xs, fit_ys, fit_name, _ = fit_set
    xs, ys, name_x, _ = test
    width = b.embedding.weight.shape[1]

    def answers(states):
        return share(run(b, ys, 0, states), name_x)   # 0: replace after the first layer

    target = memory(b, fit_xs)
    out = {"own": answers(memory(b, xs))}
    for who, sender in (("sender", a), ("blank", blank), ("self", b)):   # self must work
        source, shown = memory(sender, fit_xs), memory(sender, xs)
        mx.eval(source, shown, target)
        rotate = rotation_map(source.reshape(-1, width), target.reshape(-1, width))
        out[f"{who} rotation match"] = answers(rotate(shown.reshape(-1, width)).reshape(shown.shape))
        for shape in SHAPES:
            for goal in GOALS:
                f = fit(shape, goal, source, target, b, fit_ys, fit_name, steps, seed=1)
                out[f"{who} {shape} {goal}"] = answers(f(shown))
    return out


def matched(sender, b, fit_set, test, steps=STEPS):
    """The confirmatory measure: each map fitted to match B's states, and B's own."""
    fit_xs, fit_ys, fit_name, _ = fit_set
    xs, ys, name_x, _ = test
    width = b.embedding.weight.shape[1]
    source, shown, target = memory(sender, fit_xs), memory(sender, xs), memory(b, fit_xs)
    mx.eval(source, shown, target)
    rotate = rotation_map(source.reshape(-1, width), target.reshape(-1, width))
    out = {"own": share(run(b, ys, 0, memory(b, xs)), name_x),
           "rotation": share(run(b, ys, 0, rotate(shown.reshape(-1, width)).reshape(shown.shape)), name_x)}
    for shape in SHAPES:
        f = fit(shape, "match", source, target, b, fit_ys, fit_name, steps, seed=1)
        out[shape] = share(run(b, ys, 0, f(shown)), name_x)
    return out


def blank_model(seed=0):
    mx.random.seed(seed)
    model = Model()
    mx.eval(model.parameters())
    return model


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--pilot", action="store_true", help="seed 0 models of experiment 02 only")
    parser.add_argument("--steps", type=int, default=STEPS)
    args = parser.parse_args()
    if not args.pilot:
        parser.error("the confirmatory run is confirm.py; use --pilot")
    fit_set, test = pairs("ladder-pilot-fit", 4000), pairs("ladder-pilot-test", 2000)
    blank = blank_model()
    for a_name, b_name in (("pilot-c00", "pilot-c50"), ("pilot-c50", "pilot-c00")):
        row = measure(load(a_name), load(b_name), blank, fit_set, test, args.steps)
        print(json.dumps({"from": a_name, "to": b_name, **{k: round(v, 3) for k, v in row.items()}}), flush=True)


if __name__ == "__main__":
    main()
