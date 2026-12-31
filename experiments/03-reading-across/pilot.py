#!/usr/bin/env python3
"""Pilot, tuning only: can one small model use another's state through a simple map?

Both models are seed 0 pilots of experiment 02 that learned the rule. At the last
position, after each layer, fit center + rotation + scale from model A to model B
(the Plato's Key form) on one set of episodes, then on others:

  rule    read the hidden rule (1 of 6) with a probe trained on B, applied to mapped A states
  answer  put a mapped A state from a donor episode into B as it reads another episode,
          and count how often B then gives the donor's answer

"own" is B with its own states (the ceiling); "random" is a random rotation (the floor).
"""
import pathlib
import random
import sys

import mlx.core as mx

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "02-concept-formation"))
import episodes as e  # noqa: E402
from train import Model  # noqa: E402

RUNS = HERE.parents[1] / "runs/02"
FIT, TEST = 4000, 2000


def load(name):
    model = Model()
    model.load_weights(str(RUNS / name / "step-020000.safetensors"))
    return model


def states(model, ids):
    """Last-position state after each layer: list of (episodes, width)."""
    value, out = model.embedding(ids), []
    for layer in model.layers:
        value = layer(value)
        out.append(value[:, -1])
    return out


def patched(model, ids, layer, state):
    """Names B gives when its last-position state after `layer` is replaced."""
    value = model.embedding(ids)
    for index, block in enumerate(model.layers):
        value = block(value)
        if index == layer:
            value = mx.concatenate([value[:, :-1], state[:, None]], axis=1)
    return mx.argmax(model.embedding.as_linear(model.norm(value))[:, -1], axis=-1)


def rotation_map(source, target):
    ms, mt = source.mean(0), target.mean(0)
    s, t = source - ms, target - mt
    u, sigma, vt = mx.linalg.svd(s.T @ t, stream=mx.cpu)
    scale = sigma.sum() / (s * s).sum()
    return lambda x: (x - ms) @ (u @ vt) * scale + mt


def random_map(source, target, key):
    q, _ = mx.linalg.qr(mx.random.normal((source.shape[1],) * 2, key=key), stream=mx.cpu)
    ms, mt = source.mean(0), target.mean(0)
    scale = mx.linalg.norm(target - mt) / mx.linalg.norm(source - ms)
    return lambda x: (x - ms) @ q * scale + mt


def probe(x, labels):
    """Ridge regression to one-hot; returns predicted classes for new states."""
    mean = x.mean(0)
    z = x - mean
    onehot = mx.eye(6)[labels] - 1 / 6
    w = mx.linalg.solve(z.T @ z + 1e-1 * mx.eye(z.shape[1]), z.T @ onehot, stream=mx.cpu)
    return lambda y: mx.argmax((y - mean) @ w, axis=-1)


def data(tag, count):
    items = [e.episode(random.Random(f"303:{tag}:{i}"), "open") for i in range(count)]
    ids = mx.array([t[:-1] for t, _, _ in items])
    return ids, mx.array([e.PAIRS.index(r) for _, r, _ in items]), mx.array([t[-1] for t, _, _ in items])


def main():
    pairs = [("pilot-c00", "pilot-c50"), ("pilot-c50", "pilot-c00")]
    fit_ids, fit_rule, _ = data("fit", FIT)
    ids, rule, answer = data("test", TEST)
    donor = mx.roll(mx.arange(TEST), 1)
    differs = answer[donor] != answer
    for a_name, b_name in pairs:
        a, b = load(a_name), load(b_name)
        fa, fb = states(a, fit_ids), states(b, fit_ids)
        ta, tb = states(a, ids), states(b, ids)
        print(f"{a_name} -> {b_name}   (rule chance 0.167; answer: share giving the donor's answer)")
        for k in range(len(a.layers)):
            maps = {"own": lambda x: x, "mapped": rotation_map(fa[k], fb[k]),
                    "random": random_map(fa[k], fb[k], mx.random.key(k))}
            read = probe(fb[k], fit_rule)
            row = []
            for name, f in maps.items():
                state = f(tb[k] if name == "own" else ta[k])
                said = patched(b, ids, k, state[donor])
                took = ((said == answer[donor]) & differs).sum() / differs.sum()
                row.append(f"{name}: rule {(read(state) == rule).astype(mx.float32).mean().item():.3f} "
                           f"answer {took.item():.3f}")
            print(f"  layer {k + 1}  " + " | ".join(row), flush=True)


if __name__ == "__main__":
    main()
