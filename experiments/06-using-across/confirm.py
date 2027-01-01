#!/usr/bin/env python3
"""Train the six new models of papers/06-using-across/RULES.md, then measure and judge.

Repeating the command skips finished models and pairs.
"""
import json
import pathlib
import random
import statistics
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
NAMES = [f"c{share}-{seed}" for share in ("00", "25") for seed in (4, 5, 6)]
STEPS = 40000
OUT = ROOT / "papers/06-using-across/results.json"


def train():
    for name in NAMES:
        share, seed = name[1:].split("-")
        if (ROOT / f"runs/02/{name}/step-{STEPS:06d}.safetensors").exists():
            continue
        print("== train", name, flush=True)
        subprocess.run([sys.executable, "-B", str(HERE.parent / "02-concept-formation/train.py"), "--seed", seed,
                        "--confounded", str(int(share) / 100), "--steps", str(STEPS),
                        "--out", str(ROOT / f"runs/02/{name}")], check=True)


def main():
    train()
    import mlx.core as mx

    import ladder as l
    from stitch_rules import kept, linear_over_rotation, usable

    def load(name):
        model = l.Model()
        model.load_weights(str(ROOT / f"runs/02/{name}/step-{STEPS:06d}.safetensors"))
        return model

    probe = [l.pairs.__globals__["e"].episode(random.Random(f"306:open:{i}"), "open")[0] for i in range(2000)]
    ids = mx.array([t[:-1] for t in probe])
    truth = mx.array([t[-1] for t in probe])
    models, accuracy = {}, {}
    for name in NAMES:
        model = load(name)
        accuracy[name] = (mx.argmax(model(ids)[:, -1], axis=-1) == truth).astype(mx.float32).mean().item()
        if accuracy[name] >= 0.9:
            models[name] = model
    print("accuracy", {k: round(v, 3) for k, v in accuracy.items()}, flush=True)
    if len(models) < 5:
        print("no verdict: fewer than five models learned the rule")
        return

    fit_set, test = l.pairs("06-fit", 4000), l.pairs("06-test", 2000)
    saved = json.loads(OUT.read_text())["rows"] if OUT.exists() else []
    done = {(r["from"], r["to"]) for r in saved}
    blank = l.blank_model()
    for b_name, b in models.items():
        todo = [a for a in models if a != b_name and (a, b_name) not in done]
        if not todo:
            continue
        floor = l.matched(blank, b, fit_set, test)
        for a_name in todo:
            row = l.matched(models[a_name], b, fit_set, test)
            saved.append({"from": a_name, "to": b_name, "own": row["own"],
                          **{f"sender {k}": v for k, v in row.items() if k != "own"},
                          **{f"blank {k}": v for k, v in floor.items() if k != "own"}})
            OUT.write_text(json.dumps({"accuracy": accuracy, "rows": saved}, indent=1))
        print("receiver", b_name, "done", flush=True)
    for way in ("rotation", "linear", "mlp"):
        print(way, "median kept", round(statistics.median(kept(r, way) for r in saved), 3))
    print("hypothesis 1:", linear_over_rotation(saved))
    print("hypothesis 2:", usable(saved))


if __name__ == "__main__":
    main()
