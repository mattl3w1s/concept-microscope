#!/usr/bin/env python3
"""Train a small model on rule-finding episodes and probe it as it goes.

    python3 train.py --seed 0 --confounded 0.9 --steps 20000 --out ../../runs/02/pilot
"""
import argparse
import json
import pathlib
import random
import sys
import time

import mlx.core as mx
import mlx.nn as nn
import mlx.optimizers as optim

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "lib"))
from blocks import DecoderBlock  # noqa: E402

import episodes as e  # noqa: E402

WIDTH, INTERMEDIATE, LAYERS, HEADS, BATCH, RATE = 128, 384, 4, 4, 128, 1e-3


class Model(nn.Module):
    def __init__(self):
        super().__init__()
        self.embedding = nn.Embedding(e.VOCABULARY, WIDTH)
        self.layers = [DecoderBlock(WIDTH, INTERMEDIATE, HEADS, 0.0) for _ in range(LAYERS)]
        self.norm = nn.RMSNorm(WIDTH, eps=1e-5)

    def __call__(self, ids):
        value = self.embedding(ids)
        for layer in self.layers:
            value = layer(value)
        return self.embedding.as_linear(self.norm(value))


def probes(count=1000):
    """Fixed probe episodes, the same for every run, never used to train."""
    return {kind: [e.episode(random.Random(f"302:{kind}:{i}"), kind) for i in range(count)]
            for kind in ("confounded", "open", "conflict")}


def score(model, sets):
    """Share of last blocks named right, and on conflict the share that followed the mark."""
    out = {}
    for kind, items in sets.items():
        ids = mx.array([tokens[:-1] for tokens, _, _ in items])
        said = mx.argmax(model(ids)[:, -1], axis=-1).tolist()
        out[kind] = sum(s == t[-1] for s, (t, _, _) in zip(said, items)) / len(items)
        if kind == "conflict":
            out["followed_mark"] = sum(s == m for s, (_, _, m) in zip(said, items)) / len(items)
    return out


def checkpoints(steps):
    """Dense early, then every 500."""
    return {0, steps} | set(range(100, min(steps, 2000) + 1, 100)) | set(range(500, steps + 1, 500))


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--confounded", type=float, required=True, metavar="SHARE")
    parser.add_argument("--steps", type=int, default=20000)
    parser.add_argument("--out", type=pathlib.Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)

    mx.random.seed(args.seed)
    rng = random.Random(f"302:train:{args.seed}:{args.confounded}")
    model = Model()
    mx.eval(model.parameters())
    optimizer = optim.AdamW(learning_rate=RATE, weight_decay=0.01)
    optimizer.init(model.trainable_parameters())
    state = [model.state, optimizer.state]
    names = mx.arange(e.BLOCK - 1, e.LENGTH, e.BLOCK)   # positions that hold a name

    def loss(ids):
        logits = model(ids[:, :-1])
        return nn.losses.cross_entropy(logits[:, names - 1], ids[:, names], reduction="mean")

    grad = nn.value_and_grad(model, loss)

    def step(ids):
        value, gradients = grad(ids)
        optimizer.update(model, gradients)
        return value

    step = mx.compile(step, inputs=state, outputs=state)
    sets, due = probes(), checkpoints(args.steps)
    started = time.time()
    with open(args.out / "probes.jsonl", "w") as stream:
        for number in range(args.steps + 1):
            if number:
                value = step(mx.array(e.batch(rng, BATCH, args.confounded)))
                mx.eval(value, state)
            if number in due:
                row = {"step": number, **score(model, sets)}
                stream.write(json.dumps(row) + "\n")
                stream.flush()
                model.save_weights(str(args.out / f"step-{number:06d}.safetensors"))
                print(" ".join(f"{k} {v:.3f}" if k != "step" else f"step {v}" for k, v in row.items()),
                      f"at {time.time() - started:.0f}s", flush=True)


if __name__ == "__main__":
    main()
