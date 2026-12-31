"""Time training and answering, and see how fast the skills come in. A pilot, not a result."""
import random
import tempfile
import time

import lab
import tasks

rng = random.Random("301:pilot")
trainer = lab.Trainer(seed=0)
print("parameters", trainer.size(), flush=True)
test = tasks.held_out("pilot", 50)
flat = [(cell, item) for cell, items in test.items() for item in items]
started = time.time()
for step in range(1, 6001):
    cells = [(s, rng.randint(1, 3)) for s in rng.choices(tasks.SKILLS, k=lab.BATCH)]
    loss = trainer.train([tasks.problem(rng, c) for c in cells])
    if step % 1000 == 0:
        trained = time.time() - started
        t = time.time()
        got = trainer.answer([p for _, (p, _) in flat])
        right = {}
        for (cell, (_, a)), g in zip(flat, got):
            right[cell] = right.get(cell, 0) + (g == a)
        print(f"step {step} loss {loss:.3f} train {trained:.0f}s answer {len(flat)} in {time.time()-t:.1f}s", flush=True)
        for s in tasks.SKILLS:
            print(f"  {s:8}", " ".join(f"{right[(s, n)] / 50:.2f}" for n in tasks.LENGTHS), flush=True)
        with tempfile.TemporaryDirectory() as d:
            trainer.save(d + "/w.safetensors")
            trainer.load(d + "/w.safetensors")
        assert trainer.answer([p for _, (p, _) in flat[:64]]) == got[:64]
