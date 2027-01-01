#!/usr/bin/env python3
"""02c: a model learns the sorting game from scratch; its picks are labelled as it trains.

Each episode has an example block, a hidden rule (two of the four features: a block
belongs with the example if it matches on both), and eight corrected blocks. The model
says "same" or "different" for the next block. On a fixed board its picks are every
block it calls "same", labelled with game.label and set beside a random player who
picks as many.

    python3 sorting.py --seed 0 --steps 30000 --out ../../runs/02c/pilot
"""
import argparse
import collections
import itertools
import json
import pathlib
import random
import time

import mlx.core as mx
import mlx.nn as nn
import mlx.optimizers as optim

import game
from train import HEADS, INTERMEDIATE, LAYERS, RATE, WIDTH, DecoderBlock

PAIRS = tuple(itertools.combinations(range(4), 2))
VALUES = [v for values in game.FEATURES.values() for v in values]
TOKEN = {v: i for i, v in enumerate(VALUES)}     # feature values are all distinct words
SAME, DIFFERENT = len(VALUES), len(VALUES) + 1
VOCABULARY = len(VALUES) + 2
CORRECTIONS, BATCH, BOARDS, BOARD = 8, 128, 200, 22
LABELS = ("concept", "one feature", "associative", "chain", "heap")
VERDICTS = [4 + i * 5 + 4 for i in range(CORRECTIONS)] + [4 + CORRECTIONS * 5 + 4]


def words(block):
    return [TOKEN[v] for v in block]


def belongs(block, exemplar, rule):
    return all(block[i] == exemplar[i] for i in rule)


def draw(rng, exemplar, rule):
    """A block that belongs with the example half the time."""
    want = rng.random() < 0.5
    while True:
        block = rng.choice(game.BLOCKS)
        if want:
            block = game.Block(*[exemplar[i] if i in rule else block[i] for i in range(4)])
        if block != exemplar and belongs(block, exemplar, rule) == want:
            return block


def context(rng, exemplar, rule):
    tokens = words(exemplar)
    for _ in range(CORRECTIONS):
        block = draw(rng, exemplar, rule)
        tokens += words(block) + [SAME if belongs(block, exemplar, rule) else DIFFERENT]
    return tokens


def episode(rng):
    exemplar, rule = rng.choice(game.BLOCKS), rng.choice(PAIRS)
    query = draw(rng, exemplar, rule)
    return context(rng, exemplar, rule) + words(query) + [SAME if belongs(query, exemplar, rule) else DIFFERENT]


class Model(nn.Module):
    def __init__(self):
        super().__init__()
        self.embedding = nn.Embedding(VOCABULARY, WIDTH)
        self.position = nn.Embedding(len(episode(random.Random(0))), WIDTH)
        self.layers = [DecoderBlock(WIDTH, INTERMEDIATE, HEADS, 0.0) for _ in range(LAYERS)]
        self.norm = nn.RMSNorm(WIDTH, eps=1e-5)

    def __call__(self, ids):
        value = self.embedding(ids) + self.position(mx.arange(ids.shape[1]))
        for layer in self.layers:
            value = layer(value)
        return self.embedding.as_linear(self.norm(value))


def boards():
    """Fixed boards, the same for every run: (exemplar, rule, board, context tokens)."""
    rng = random.Random("302c:boards")
    out = []
    while len(out) < BOARDS:
        exemplar, rule = rng.choice(game.BLOCKS), rng.choice(PAIRS)
        others = [b for b in game.BLOCKS if b != exemplar]
        mates = [b for b in others if belongs(b, exemplar, rule)]
        take = rng.sample(mates, min(len(mates), 5))
        rest = rng.sample([b for b in others if b not in mates], BOARD - 1 - len(take))
        board = take + rest
        rng.shuffle(board)
        out.append((exemplar, rule, [exemplar] + board, context(rng, exemplar, rule)))
    return out


def score(model, fixed):
    ids = mx.array([ctx + words(b) + [SAME] for _, _, board, ctx in fixed for b in board[1:]])
    odds = []
    for start in range(0, ids.shape[0], 512):
        logits = model(ids[start:start + 512, :-1])[:, -1]
        odds += (logits[:, SAME] - logits[:, DIFFERENT]).tolist()
    seen, random_seen = collections.Counter(), collections.Counter()
    right = picked = 0
    rng = random.Random("302c:random")
    for n, (exemplar, rule, board, _) in enumerate(fixed):
        here = odds[n * (BOARD - 1):(n + 1) * (BOARD - 1)]
        picks = [b for v, b in sorted(zip(here, board[1:]), reverse=True) if v > 0]
        right += sum((v > 0) == belongs(b, exemplar, rule) for v, b in zip(here, board[1:]))
        picked += len(picks)
        name_of = lambda b: tuple(b[i] for i in rule)
        seen[game.label(picks, exemplar, board, name_of)] += 1
        for _ in range(20):
            random_seen[game.label(rng.sample(board[1:], len(picks)), exemplar, board, name_of)] += 1
    return {"accuracy": right / len(odds), "picks": picked / len(fixed), **rates(odds, fixed),
            "labels": {k: seen[k] / len(fixed) for k in LABELS},
            "random": {k: random_seen[k] / (20 * len(fixed)) for k in LABELS}}


def rates(odds, fixed):
    """Pick rate by number of matching rule features, and each feature's pull."""
    seen = [(v > 0, e, rule, b) for v, (e, rule, b) in zip(
        odds, ((e, rule, b) for e, rule, board, _ in fixed for b in board[1:]))]

    def rate(keep):
        chosen = [said for said, e, rule, b in seen if keep(e, rule, b)]
        return sum(chosen) / len(chosen)

    return {"by_rule": [rate(lambda e, rule, b: sum(e[i] == b[i] for i in rule) == n) for n in (0, 1, 2)],
            "pull": {name: rate(lambda e, rule, b: e[i] == b[i]) - rate(lambda e, rule, b: e[i] != b[i])
                     for i, name in enumerate(game.FEATURES)}}


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--steps", type=int, default=30000)
    parser.add_argument("--out", type=pathlib.Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    mx.random.seed(args.seed)
    rng = random.Random(f"302c:train:{args.seed}")
    model = Model()
    mx.eval(model.parameters())
    optimizer = optim.AdamW(learning_rate=RATE, weight_decay=0.01)
    optimizer.init(model.trainable_parameters())
    state = [model.state, optimizer.state]
    at = mx.array(VERDICTS)

    def loss(ids):
        return nn.losses.cross_entropy(model(ids[:, :-1])[:, at - 1], ids[:, at], reduction="mean")

    grad = nn.value_and_grad(model, loss)

    def step(ids):
        value, gradients = grad(ids)
        optimizer.update(model, gradients)
        return value

    step = mx.compile(step, inputs=state, outputs=state)
    fixed, started = boards(), time.time()
    due = {0, args.steps} | set(range(100, 3001, 100)) | set(range(500, args.steps + 1, 500))
    with open(args.out / "boards.jsonl", "w") as stream:
        for number in range(args.steps + 1):
            if number:
                value = step(mx.array([episode(rng) for _ in range(BATCH)]))
                mx.eval(value, state)
            if number in due:
                row = {"step": number, **score(model, fixed)}
                stream.write(json.dumps(row) + "\n")
                stream.flush()
                model.save_weights(str(args.out / f"step-{number:06d}.safetensors"))
                print(f"step {number} accuracy {row['accuracy']:.3f} picks {row['picks']:.1f} "
                      + " ".join(f"{k} {v:.2f}/{row['random'][k]:.2f}" for k, v in row["labels"].items())
                      + f" at {time.time() - started:.0f}s", flush=True)


if __name__ == "__main__":
    main()
