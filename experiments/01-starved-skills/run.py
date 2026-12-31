#!/usr/bin/env python3
"""Every arm and seed of the first test. Repeating the command skips finished runs."""
import json
import pathlib
import random
import time

import mlx.core as mx
import mlx.optimizers as optim

import lab
import tasks
from verdict import ARMS, SEEDS

ROUNDS, PER_CELL, STEPS = 30, 500, 200
LENGTHS, WEIGHTS = (1, 2, 3, 4, 5), (1, 1, 1, 0.5, 0.25)
RUNS = pathlib.Path(__file__).resolve().parents[2] / "runs/01"


def starting(rng, count):
    cells = zip(rng.choices(tasks.SKILLS, k=count), rng.choices(LENGTHS, WEIGHTS, k=count))
    return [(cell, tasks.problem(rng, cell)) for cell in cells]


def accuracy(trainer, test):
    flat = [(cell, item) for cell, items in test.items() for item in items]
    got = trainer.answer([p for _, (p, _) in flat])
    right = {cell: 0 for cell in test}
    for (cell, (_, answer)), g in zip(flat, got):
        right[cell] += g == answer
    return {f"{s}{n}": right[(s, n)] / len(test[(s, n)]) for s, n in test}


def start_model(seed):
    path = RUNS / f"start-{seed}.safetensors"
    if not path.exists():
        rng = random.Random(f"301:start:{seed}")
        trainer = lab.Trainer(seed)
        for _ in range(4000):
            trainer.train([item for _, item in starting(rng, lab.BATCH)])
        trainer.save(path)
    return path


def run(arm, seed):
    out = RUNS / f"{arm}-{seed}"
    log = out / "rounds.jsonl"
    if log.exists() and len(log.read_text().splitlines()) == ROUNDS + 1:
        return
    out.mkdir(parents=True, exist_ok=True)
    rng = random.Random(f"301:{arm}:{seed}")
    trainer = lab.Trainer(seed, rate=3e-4)
    trainer.load(start_model(seed))
    mx.random.seed(seed)
    select = accuracy(trainer, tasks.held_out(f"select:{seed}", 200))
    weak = [c for c, v in select.items() if 0.05 <= v <= 0.75]
    test = tasks.held_out(f"measure:{seed}", 200)
    everything = {cell: [] for cell in tasks.CELLS}
    started = time.time()
    with open(log, "w") as stream:
        def record(row):
            stream.write(json.dumps(row) + "\n")
            stream.flush()

        record({"round": 0, "weak": weak, "accuracy": accuracy(trainer, test)})
        for number in range(1, ROUNDS + 1):
            asked = [(cell, tasks.problem(rng, cell)) for cell in tasks.CELLS for _ in range(PER_CELL)]
            got = trainer.answer([p for _, (p, _) in asked], temperature=1.0)
            accepted = {cell: [] for cell in tasks.CELLS}
            for (cell, item), g in zip(asked, got):
                if g == item[1]:
                    accepted[cell].append(item)
                    everything[cell].append(item)
            count = STEPS * lab.BATCH
            if arm == "balanced":
                pool = tasks.balanced(accepted, rng, count)
            elif arm == "accumulate":
                pool = tasks.natural(everything, rng, count)
            elif arm == "replay":
                pool = tasks.natural(accepted, rng, count * 3 // 4) + starting(rng, count // 4)
            else:
                pool = tasks.natural(accepted, rng, count)
            if len(pool) != count:
                raise SystemExit(f"run.py: {arm}-{seed} round {number}: nothing passed to train on")
            rng.shuffle(pool)
            for i in range(STEPS):
                trainer.train([item for _, item in pool[i * lab.BATCH:(i + 1) * lab.BATCH]])
            trainer.save(out / f"round-{number:02d}.safetensors")
            record({"round": number, "accuracy": accuracy(trainer, test),
                    "accepted": {f"{s}{n}": len(v) for (s, n), v in accepted.items()}})
            print(f"{arm} {seed} round {number} at {time.time() - started:.0f}s", flush=True)


if __name__ == "__main__":
    RUNS.mkdir(parents=True, exist_ok=True)
    for seed in SEEDS:
        for arm in ARMS:
            run(arm, seed)
