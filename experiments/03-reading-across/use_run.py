#!/usr/bin/env python3
"""Part 3 of papers/03-reading-across/RULES.md on the saved models of experiment 02a."""
import json
import statistics

import mlx.core as mx

from run import LEARNERS, carries, kept, load
from pilot import HERE, random_map, rotation_map
from use_pilot import EXAMPLE, pairs, share

OUT = HERE.parents[1] / "papers/03-reading-across/results-use.json"


def states(model, ids):
    """States after the embedding (index 0) and after each of the first three layers."""
    value = model.embedding(ids)
    out = [value]
    for layer in model.layers[:3]:
        value = layer(value)
        out.append(value)
    return out


def run(model, ids, k, memory):
    """Names given when the example positions after `k` layers are replaced by memory."""
    value = model.embedding(ids)
    for done in range(len(model.layers) + 1):
        if done == k:
            value = mx.concatenate([memory, value[:, EXAMPLE:]], axis=1)
        if done < len(model.layers):
            value = model.layers[done](value)
    return mx.argmax(model.embedding.as_linear(model.norm(value))[:, -1], axis=-1)


def main():
    fit_ids = pairs("real-fit", 600)[0]
    xs, ys, name_x, _ = pairs("real-test", 2000)
    models = {n: load(n) for n in LEARNERS}
    fit, source = {}, {}
    for name, model in models.items():
        fit[name] = [s[:, :EXAMPLE].reshape(-1, s.shape[-1]) for s in states(model, fit_ids)]
        source[name] = [s[:, :EXAMPLE].reshape(-1, s.shape[-1]) for s in states(model, xs)]
        mx.eval(fit[name], source[name])
    rows = []
    for a in LEARNERS:
        for b in LEARNERS:
            if a == b:
                continue
            for k in range(4):
                fa, fb = fit[a][k], fit[b][k]
                shuffled = mx.random.permutation(fa.shape[0], key=mx.random.key(1))
                memories = {"mapped": rotation_map(fa, fb)(source[a][k]),
                            "random": random_map(fa, fb, mx.random.key(k))(source[a][k]),
                            "shuffled": rotation_map(fa, fb[shuffled])(source[a][k]),
                            "own": source[b][k]}
                row = {"from": a, "to": b, "layer": k}
                for way, memory in memories.items():
                    row[way] = share(run(models[b], ys, k, memory.reshape(xs.shape[0], EXAMPLE, -1)), name_x)
                rows.append(row)
        print("sender", a, "done", flush=True)
    OUT.write_text(json.dumps(rows, indent=1))
    report(rows)


def report(rows):
    for k in range(4):
        at = [r for r in rows if r["layer"] == k]
        print(f"layer {k}: " + "  ".join(f"{w} {statistics.median(r[w] for r in at):.3f}"
              for w in ("own", "mapped", "random", "shuffled")) + (f"  kept {statistics.median(map(kept, at)):.3f}" if all(
                  r["own"] - max(r["random"], r["shuffled"]) > 0.05 for r in at) else "  kept: undefined, memory no longer matters"))
    one = [r for r in rows if r["layer"] == 1]
    print("part 3:", carries(one), f"(smallest margin {min(r['mapped'] - max(r['random'], r['shuffled']) for r in one):.3f})")


if __name__ == "__main__":
    main()
