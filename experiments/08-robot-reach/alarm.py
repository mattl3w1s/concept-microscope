#!/usr/bin/env python3
"""09b: set an alarm level on the reliance score with one group of policies, try it on others.

    python3 alarm.py 6        # train with six processes, then judge
"""
import json
import math
import multiprocessing
import os
import pathlib
import sys

import numpy as np

OUT = pathlib.Path(__file__).resolve().parents[2] / "papers/09b-alarm/results.json"
GROUPS = {"calibration": (3, 1000), "same": (3, 2000), "shorter": (2, 3000), "longer": (4, 4000)}
EACH = 60
SCORES = ("reliance", "success", "share_score")


def hidden_share(seed):
    return 1.0 - math.exp(np.random.default_rng(seed).uniform(math.log(0.005), math.log(0.1)))


def balanced(flagged, failing):
    """Average of the share of failing flagged and the share of sound passed."""
    caught = [f for f, bad in zip(flagged, failing) if bad]
    passed = [not f for f, bad in zip(flagged, failing) if not bad]
    return (sum(caught) / len(caught) + sum(passed) / len(passed)) / 2


def calibrate(scores, failing):
    """The level (flag below it) with the best balanced accuracy."""
    values = sorted(set(scores))
    levels = [values[0]] + [(a + b) / 2 for a, b in zip(values, values[1:])] + [values[-1] + 1e-9]
    return max(levels, key=lambda t: balanced([s < t for s in scores], failing))


def judge(rows):
    def of(group):
        at = [r for r in rows if r["group"] == group]
        return at, [bool(r["goal"] < 0.5) for r in at]

    at, failing = of("calibration")
    if len(set(failing)) < 2:
        return {"verdict": "no verdict: the calibration group has only one kind of policy"}
    levels = {k: calibrate([r[k] for r in at], failing) for k in SCORES}
    out = {"levels": levels, "groups": {}}
    for group in GROUPS:
        at, failing = of(group)
        found = {"policies": len(at), "failing": sum(failing)}
        if min(sum(failing), len(at) - sum(failing)) < 5:
            found["verdict"] = "no verdict"
        else:
            for k in SCORES:
                flagged = [bool(r[k] < levels[k]) for r in at]
                found[k] = balanced(flagged, failing)
                found[k + "_missed"] = sum(bad and not f for f, bad in zip(flagged, failing))
                found[k + "_false"] = sum(f and not bad for f, bad in zip(flagged, failing))
            mine, base = found["reliance"], found["success"]
            found["verdict"] = ("supported" if mine >= 0.8 and mine - base >= 0.15 - 1e-9
                                else "not supported" if mine < 0.65 else "unclear")
        out["groups"][group] = found
    return out


def one(job):
    import mlx.core as mx
    from imitate import train
    from predict import reliance
    from shortcut import conflict, demonstrate
    mx.set_default_device(mx.cpu)
    group, links, seed = job
    share = hidden_share(seed)
    policy = train(*demonstrate(share, seed=seed, links=links), links, steps=9000, seed=seed)
    normal = demonstrate(1.0, episodes=20, seed=4242, links=links)[0]
    return {"group": group, "links": links, "seed": seed, "share": share, "share_score": 1.0 - share,
            "goal": conflict(policy, links=links)[0],
            "success": conflict(policy, agree=True, links=links)[0],
            "reliance": reliance(policy, normal, links)}


def main():
    workers = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    os.environ["OMP_NUM_THREADS"] = "1"
    jobs = [(g, links, first + i) for g, (links, first) in GROUPS.items() for i in range(EACH)]
    rows = json.loads(OUT.read_text()) if OUT.exists() else []
    done = {r["seed"] for r in rows}
    with multiprocessing.get_context("spawn").Pool(workers) as pool:
        for row in pool.imap_unordered(one, [j for j in jobs if j[2] not in done]):
            rows.append(row)
            OUT.write_text(json.dumps(sorted(rows, key=lambda r: r["seed"]), indent=1))
            if len(rows) % 20 == 0:
                print(f"{len(rows)} of {len(jobs)}", flush=True)
    result = judge(rows)
    OUT.with_name("verdict.json").write_text(json.dumps(result, indent=1))
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main()
