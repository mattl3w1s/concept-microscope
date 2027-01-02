#!/usr/bin/env python3
"""Positive control: can a tiny model chain two facts for people it never practised it on?

    python3 probe.py layers weight_decay steps
"""
import pathlib
import sys
import time

import mlx.core as mx
import mlx.nn as nn
import mlx.optimizers as optim

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "lib"))
from blocks import DecoderBlock  # noqa: E402

from world import COUNTRY, LIVES, World  # noqa: E402


class Model(nn.Module):
    def __init__(self, vocabulary, layers=4, width=128):
        super().__init__()
        self.embedding = nn.Embedding(vocabulary, width)
        self.layers = [DecoderBlock(width, 4 * width, 4, 0.0) for _ in range(layers)]
        self.norm = nn.RMSNorm(width)

    def __call__(self, ids):
        x = self.embedding(ids)
        for layer in self.layers:
            x = layer(x)
        return self.embedding.as_linear(self.norm(x))


def right(model, prompts, answers):
    said = model(mx.array(prompts))[:, -1].argmax(-1)
    return (said == mx.array(answers)).astype(mx.float32).mean().item()


def train(world, told_unknown, seed, layers=4, width=128, steps=2000, decay=0.1):
    data = mx.array(world.sentences(told_unknown))
    mx.random.seed(seed)
    model = Model(world.size, layers, width)
    if steps == 0:
        return model
    optimizer = optim.AdamW(learning_rate=1e-3, weight_decay=decay)

    def loss(model, ids):
        logits = model(ids[:, :2])[:, -1]
        return nn.losses.cross_entropy(logits, ids[:, 2]).mean()

    grad = nn.value_and_grad(model, loss)
    for _ in range(steps):
        value, gradients = grad(model, data[mx.random.randint(0, len(data), (512,))])
        optimizer.update(model, gradients)
        mx.eval(model.parameters(), optimizer.state)
    return model


def main():
    layers, decay, steps = int(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3])
    world = World()
    data = mx.array(world.sentences(told_unknown=False))
    mx.random.seed(0)
    model = Model(world.size, layers)
    optimizer = optim.AdamW(learning_rate=1e-3, weight_decay=decay)

    def loss(model, ids):
        logits = model(ids[:, :2])[:, -1]
        return nn.losses.cross_entropy(logits, ids[:, 2]).mean()

    grad = nn.value_and_grad(model, loss)
    started = time.time()
    for step in range(1, steps + 1):
        value, gradients = grad(model, data[mx.random.randint(0, len(data), (512,))])
        optimizer.update(model, gradients)
        mx.eval(model.parameters(), optimizer.state)
        if step % (steps // 8) == 0:
            scores = {f"{g} {n}": right(model, *world.questions(g, r))
                      for g in ("taught", "held") for n, r in (("lives", LIVES), ("two-step", COUNTRY))}
            print(f"step {step:6} loss {value.item():.3f} " + "  ".join(f"{k} {v:.2f}" for k, v in scores.items())
                  + f"  {time.time() - started:.0f}s", flush=True)


if __name__ == "__main__":
    main()
