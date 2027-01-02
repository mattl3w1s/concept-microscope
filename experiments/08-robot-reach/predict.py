#!/usr/bin/env python3
"""09: predict from normal situations which policies will follow the goal when a marker disagrees."""
import json
import pathlib
import statistics

import mlx.core as mx
import numpy as np

from arm import STEPS, Reach
from imitate import train
from shortcut import LINKS, conflict, demonstrate

mx.set_default_device(mx.cpu)
SHARES, SEEDS = (0.9, 0.95, 0.97, 0.98, 0.99), range(10, 18)
OUT = pathlib.Path(__file__).resolve().parents[2] / "papers/09-shortcut/results.json"
GOAL = slice(-5, -2)      # the coded goal among the inputs
MARK = slice(-2, None)    # the marker


def reliance(policy, states, links=LINKS):
    """Share of the action's sensitivity to goal-or-marker that goes to the goal."""
    spread = states.std(0)
    goal = mark = 0.0
    for k in range(links):
        g = mx.grad(lambda x: policy(x)[:, k].sum())(states) * spread
        goal += mx.linalg.norm(g[:, GOAL], axis=1).mean().item()
        mark += mx.linalg.norm(g[:, MARK], axis=1).mean().item()
    return goal / (goal + mark)


def ranks(values):
    order = sorted(values)
    return [order.index(v) + (order.count(v) - 1) / 2 for v in values]


def correlation(a, b):
    a, b = ranks(a), ranks(b)
    if len(set(a)) == 1 or len(set(b)) == 1:
        return 0.0
    return statistics.correlation(a, b)


def verdict(rows):
    used, mine, base = [], [], []
    for share in sorted({r["share"] for r in rows}):
        at = [r for r in rows if r["share"] == share]
        goal = [r["goal"] for r in at]
        if max(goal) - min(goal) >= 0.1:
            used.append(share)
            mine.append(correlation([r["reliance"] for r in at], goal))
            base.append(correlation([r["success"] for r in at], goal))
    if len(used) < 3:
        return "no verdict", used, mine, base
    m, b = statistics.median(mine), statistics.median(base)
    word = "supported" if m >= 0.6 and m - b >= 0.2 else "not supported" if m < 0.3 else "unclear"
    return word, used, mine, base


def main():
    normal = demonstrate(1.0, episodes=20, seed=4242)[0]
    rows = []
    for share in SHARES:
        data = demonstrate(share)
        for seed in SEEDS:
            policy = train(*data, LINKS, steps=9000, seed=seed)
            rows.append({"share": share, "seed": seed, "goal": conflict(policy)[0],
                         "success": conflict(policy, agree=True)[0], "reliance": reliance(policy, normal)})
            OUT.write_text(json.dumps(rows, indent=1))
        at = [r for r in rows if r["share"] == share]
        print(f"share {share}: " + "  ".join(f"{k} {statistics.median(r[k] for r in at):.3f}"
              for k in ("goal", "success", "reliance"))
              + f"  goal range {min(r['goal'] for r in at):.2f}-{max(r['goal'] for r in at):.2f}", flush=True)
    word, used, mine, base = verdict(rows)
    print("shares used", used, "reliance", [round(x, 2) for x in mine], "success", [round(x, 2) for x in base])
    print("verdict:", word)


if __name__ == "__main__":
    main()
