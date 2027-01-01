#!/usr/bin/env python3
"""Pilot, tuning only: can a model use another model's memory of the examples?

Two episodes, X and Y, share the block to be named but have their own rule, names and
examples, and differ in the right name. Model B reads Y; after layer k, its states at the
example positions are replaced by model A's states for X, mapped into B. How often does B
then give X's name?
"""
import random

import mlx.core as mx

import pilot
from pilot import Model, e, random_map, rotation_map

EXAMPLE = e.EXAMPLES * e.BLOCK          # positions before the block to name
NAMES = mx.arange(e.BLOCK - 1, EXAMPLE, e.BLOCK)


def pairs(tag, count):
    """(ids of X, ids of Y, name in X, name in Y), same query block, different names."""
    rng = random.Random(f"303u:{tag}")
    out = []
    while len(out) < count:
        x, y = e.episode(rng, "open")[0], e.episode(rng, "open")[0]
        query = x[EXAMPLE:-1]
        values = [t % 2 for t in query[:4]]
        pair = rng.choice(e.PAIRS)                       # Y's rule, redrawn for the shared query
        names = rng.sample(range(4), 4)
        for i in range(e.EXAMPLES):
            b = y[i * e.BLOCK:(i + 1) * e.BLOCK]
            b[-1] = e.NAME + names[2 * (b[pair[0]] % 2) + b[pair[1]] % 2]
            y[i * e.BLOCK:(i + 1) * e.BLOCK] = b
        name_y = e.NAME + names[2 * values[pair[0]] + values[pair[1]]]
        if name_y != x[-1]:
            out.append((x[:-1], y[:EXAMPLE] + query, x[-1], name_y))
    xs, ys, ax, ay = zip(*out)
    return mx.array(xs), mx.array(ys), mx.array(ax), mx.array(ay)


def states(model, ids):
    value, out = model.embedding(ids), []
    for layer in model.layers:
        value = layer(value)
        out.append(value)
    return out


def run(model, ids, k=None, memory=None):
    value = model.embedding(ids)
    for index, layer in enumerate(model.layers):
        value = layer(value)
        if index == k:
            value = mx.concatenate([memory, value[:, EXAMPLE:]], axis=1)
    return mx.argmax(model.embedding.as_linear(model.norm(value))[:, -1], axis=-1)


def share(a, b):
    return (a == b).astype(mx.float32).mean().item()


def use(a, b, fit_ids, test, layer, key):
    """Share of test pairs where B gives X's name, and Y's, for each source of memory."""
    xs, ys, name_x, name_y = test
    width = a.embedding.weight.shape[1]

    def flat(model, ids):
        return states(model, ids)[layer][:, :EXAMPLE].reshape(-1, width)

    fa, fb = flat(a, fit_ids), flat(b, fit_ids)
    mx.eval(fa, fb)
    shuffled = mx.random.permutation(fa.shape[0], key=mx.random.key(1))
    maps = {"mapped": rotation_map(fa, fb), "random": random_map(fa, fb, key),
            "shuffled": rotation_map(fa, fb[shuffled])}
    source = flat(a, xs)
    memories = {name: f(source) for name, f in maps.items()}
    memories["own"] = flat(b, xs)
    memories["unmapped"] = source
    out = {}
    for name, memory in memories.items():
        said = run(b, ys, layer, memory.reshape(len(name_x), EXAMPLE, width))
        out[name] = (share(said, name_x), share(said, name_y))
    return out


def main():
    fit_ids = pairs("fit", 600)[0]
    test = pairs("test", 2000)
    for a_name, b_name in (("pilot-c00", "pilot-c50"), ("pilot-c50", "pilot-c00")):
        a, b = pilot.load(a_name), pilot.load(b_name)
        said = run(b, test[1])
        print(f"{a_name} -> {b_name}: B alone gives Y {share(said, test[3]):.3f}, X {share(said, test[2]):.3f}")
        for k in range(3):
            row = use(a, b, fit_ids, test, k, mx.random.key(k))
            print(f"  layer {k + 1}  " + " | ".join(f"{n} X {x:.3f} Y {y:.3f}" for n, (x, y) in row.items()), flush=True)


if __name__ == "__main__":
    main()
