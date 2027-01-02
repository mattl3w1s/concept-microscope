#!/usr/bin/env python3
"""Probe: does averaging the last k rounds' checkpoints beat the last one? No training. Not a result."""
import pathlib
import statistics

import mlx.core as mx
from mlx.utils import tree_map

import lab
import tasks
from run import RUNS, accuracy


def averaged(run, rounds):
    trainer = lab.Trainer(seed=0)
    total = None
    for r in rounds:
        weights = mx.load(str(run / f"round-{r:02d}.safetensors"))
        total = weights if total is None else tree_map(mx.add, total, weights)
    trainer.model.load_weights([(k, v / len(rounds)) for k, v in total.items()])
    mx.eval(trainer.model.parameters())
    return trainer


for arm in ("natural", "replay"):
    for seed in (1, 2, 3):
        test = tasks.held_out(f"probe-swa:{seed}", 100)
        run = RUNS / f"{arm}-{seed}"
        found = {k: statistics.mean(accuracy(averaged(run, range(31 - k, 31)), test).values()) for k in (1, 3, 5, 10)}
        print(arm, seed, " ".join(f"last {k}: {v:.3f}" for k, v in found.items()), flush=True)
