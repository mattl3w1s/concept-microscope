#!/usr/bin/env python3
"""02d: train on all six question levels in equal shares; score each on unseen definitions.

    python3 train.py --world kinds --seed 0 --steps 20000 --out ../../runs/02d/pilot-kinds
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

import worlds as w  # noqa: E402

WIDTH, INTERMEDIATE, LAYERS, HEADS = 192, 512, 6, 6
BATCH, RATE, SCORED, EVERY = 192, 6e-4, 500, 250


class Model(nn.Module):
    def __init__(self):
        super().__init__()
        self.embedding = nn.Embedding(len(w.TOKENS), WIDTH)
        self.layers = [DecoderBlock(WIDTH, INTERMEDIATE, HEADS, 0.0) for _ in range(LAYERS)]
        self.norm = nn.RMSNorm(WIDTH, eps=1e-5)

    def __call__(self, ids):
        value = self.embedding(ids)
        for layer in self.layers:
            value = layer(value)
        return self.embedding.as_linear(self.norm(value))


def batch(items):
    """Inputs, targets and which targets count (the answer tokens only)."""
    ids, mask = [], []
    for tokens, start, _ in items:
        pad = w.LENGTH + 1 - len(tokens)
        assert pad >= 0, len(tokens)
        ids.append(tokens + [0] * pad)
        mask.append([start <= i < len(tokens) for i in range(1, w.LENGTH + 1)])
    ids = mx.array(ids)
    return ids[:, :-1], ids[:, 1:], mx.array(mask)


def scored(wd):
    """Fixed episodes per level, on held-out definitions, the same for every run."""
    pool = w.pool(wd, True)
    return {level: [w.episode(random.Random(f"302d:{wd.name}:{level}:{i}"), wd, level, pool)
                    for i in range(SCORED)] for level in w.LEVELS}


def score(model, sets, chances):
    """Right answers per level, and the same with guessing taken out (0 is chance, 1 is all)."""
    out = {}
    for level, items in sets.items():
        inputs, targets, mask = batch(items)
        if level != "create":
            said = mx.argmax(model(inputs), axis=-1)
            right = mx.all((said == targets) | ~mask, axis=1).tolist()
        else:
            # write the four answer tokens one at a time
            ids = [list(t[:s]) for t, s, _ in items]
            starts = mx.array([s for _, s, _ in items])
            rows = mx.arange(len(items))[:, None]
            current = mx.array([t + [0] * (w.LENGTH - len(t)) for t in ids])
            for k in range(4):
                said = mx.argmax(model(current), axis=-1)
                current[rows, (starts + k)[:, None]] = said[rows, (starts + k - 1)[:, None]]
            written = current[rows, starts[:, None] + mx.arange(4)[None]].tolist()
            right = [check(tuple(w.TOKENS[t] for t in out_)) for out_, (_, _, check) in zip(written, items)]
        share = sum(right) / len(right)
        out[level] = {"right": share, "above_chance": (share - chances[level]) / (1 - chances[level])}
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--world", choices=w.WORLDS, required=True)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--steps", type=int, default=20000)
    parser.add_argument("--out", type=pathlib.Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    mx.random.seed(args.seed)
    rng = random.Random(f"302d:train:{args.world}:{args.seed}")
    wd = w.world(args.world)
    allowed, sets = w.pool(wd, False), scored(wd)
    chances = {level: w.chance(wd, level, [c for _, _, c in sets[level]]) for level in w.LEVELS}
    model = Model()
    mx.eval(model.parameters())
    optimizer = optim.AdamW(learning_rate=RATE, weight_decay=0.01)
    optimizer.init(model.trainable_parameters())
    state = [model.state, optimizer.state]

    def loss(inputs, targets, mask):
        # each question counts once, however long its answer
        each = nn.losses.cross_entropy(model(inputs), targets, reduction="none") * mask
        return (each.sum(axis=1) / mask.sum(axis=1)).mean()

    grad = nn.value_and_grad(model, loss)

    def step(inputs, targets, mask):
        value, gradients = grad(inputs, targets, mask)
        gradients, _ = optim.clip_grad_norm(gradients, 1.0)
        optimizer.update(model, gradients)
        return value

    step = mx.compile(step, inputs=state, outputs=state)
    started = time.time()
    with open(args.out / "scores.jsonl", "w") as stream:
        for number in range(args.steps + 1):
            if number:
                items = [w.episode(rng, wd, w.LEVELS[i % 6], allowed) for i in range(BATCH)]
                value = step(*batch(items))
                mx.eval(value, state)
            if number % EVERY == 0:
                row = {"step": number, "chance": chances, "levels": score(model, sets, chances)}
                stream.write(json.dumps(row) + "\n")
                stream.flush()
                print(f"step {number} " + " ".join(f"{k[:5]} {v['above_chance']:.2f}"
                      for k, v in row["levels"].items()) + f" at {time.time() - started:.0f}s", flush=True)
            if number and number % 5000 == 0:
                model.save_weights(str(args.out / f"step-{number:06d}.safetensors"))


if __name__ == "__main__":
    main()
