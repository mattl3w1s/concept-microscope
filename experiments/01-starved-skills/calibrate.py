"""Pilot only: pick seed training that leaves partial skill, then try a few natural rounds."""
import pathlib
import random
import time

import lab
import tasks

rng = random.Random("301:calibrate")
trainer = lab.Trainer(seed=0)
test = tasks.held_out("pilot", 50)
flat = [(cell, item) for cell, items in test.items() for item in items]


def show(label):
    got = trainer.answer([p for _, (p, _) in flat])
    right = {}
    for (cell, (_, a)), g in zip(flat, got):
        right[cell] = right.get(cell, 0) + (g == a)
    print(label, flush=True)
    for s in tasks.SKILLS:
        print(f"  {s:8}", " ".join(f"{right[(s, n)] / 50:.2f}" for n in tasks.LENGTHS), flush=True)


lengths, weights = (1, 2, 3, 4, 5), (1, 1, 1, 0.5, 0.25)
for step in range(1, 4001):
    cells = list(zip(rng.choices(tasks.SKILLS, k=lab.BATCH), rng.choices(lengths, weights, k=lab.BATCH)))
    trainer.train([tasks.problem(rng, c) for c in cells])
show("seed")
out = pathlib.Path(__file__).resolve().parents[2] / "runs/calibrate"
out.mkdir(parents=True, exist_ok=True)
trainer.save(out / "seed.safetensors")

started = time.time()
for round_ in range(1, 16):
    accepted = {cell: [] for cell in tasks.CELLS}
    asked = [(cell, tasks.problem(rng, cell)) for cell in tasks.CELLS for _ in range(500)]
    got = trainer.answer([p for _, (p, _) in asked], temperature=1.0)
    for (cell, (p, a)), g in zip(asked, got):
        if g == a:
            accepted[cell].append((p, a))
    total = sum(map(len, accepted.values()))
    pool = tasks.natural(accepted, rng, 200 * lab.BATCH)
    for i in range(200):
        trainer.train([item for _, item in pool[i * lab.BATCH:(i + 1) * lab.BATCH]])
    share = {s: sum(len(accepted[(s, n)]) for n in tasks.LENGTHS) / total for s in tasks.SKILLS}
    print(f"round {round_} accepted {total}/{len(asked)} in {time.time() - started:.0f}s "
          + " ".join(f"{s} {v:.2f}" for s, v in share.items()), flush=True)
    if round_ % 5 == 0:
        show(f"after round {round_}")
