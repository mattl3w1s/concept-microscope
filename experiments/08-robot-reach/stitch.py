#!/usr/bin/env python3
"""08 probe: can one reaching policy use what another computed?

Policies trained alike from different seeds. The first layers of sender A are joined to
the rest of receiver B through a map fitted to match B's activations on the same states,
and the joined policy drives the arm.

    rotation, linear   the map
    blank              the same map from a sender with random weights
    raw                a linear map straight from the observation: no sender at all

    python3 stitch.py --links 3
"""
import argparse
import itertools
import json
import pathlib
import statistics
import sys

import mlx.core as mx
import mlx.nn as nn
import numpy as np

from arm import Reach
from imitate import Policy, demonstrate, success, train

mx.set_default_device(mx.cpu)
HERE = pathlib.Path(__file__).resolve().parent
SEEDS = (0, 1, 2)


def up_to(policy, x, cut):
    for layer in policy.layers[:cut]:
        x = nn.gelu(layer(x))
    return x


def from_(policy, h, cut):
    for layer in policy.layers[cut:-1]:
        h = nn.gelu(layer(h))
    return policy.layers[-1](h)


def linear_map(source, target, ridge=1e-2):
    ms, mt = source.mean(0), target.mean(0)
    s, t = source - ms, target - mt
    w = mx.linalg.solve(s.T @ s + ridge * mx.eye(s.shape[1]), s.T @ t, stream=mx.cpu)
    return lambda x: (x - ms) @ w + mt


def rotation_map(source, target):
    ms, mt = source.mean(0), target.mean(0)
    s, t = source - ms, target - mt
    u, sigma, vt = mx.linalg.svd(s.T @ t, stream=mx.cpu)
    scale = sigma.sum() / (s * s).sum()
    return lambda x: (x - ms) @ (u @ vt) * scale + mt


def drive(world, fn, seed=999):
    return success(world, lambda w: np.array(fn(mx.array(w.observe()[None]))[0]), seed=seed)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--links", type=int, default=3)
    parser.add_argument("--confirm", action="store_true", help="papers/08-robot-stitching/RULES.md")
    args = parser.parse_args()
    if args.confirm:
        return confirm()
    world = Reach(args.links)
    seen, did = demonstrate(world, 2000, 0)
    fit = demonstrate(world, 40, 77)[0]                     # other states, to fit the maps
    policies = [train(seen, did, args.links, seed=s) for s in SEEDS]
    mx.random.seed(100)
    blank = Policy(seen.shape[1], args.links)
    own = [drive(world, p) for p in policies]
    print(f"{args.links} links: own {[round(x, 3) for x in own]}")
    for cut in (1, 2):
        scores = {}
        for a, b in itertools.permutations(range(len(SEEDS)), 2):
            receiver, target = policies[b], up_to(policies[b], fit, cut)
            for who, sender in (("sender", policies[a]), ("blank", blank)):
                for way, make in (("rotation", rotation_map), ("linear", linear_map)):
                    f = make(up_to(sender, fit, cut), target)
                    scores.setdefault(f"{who} {way}", []).append(
                        drive(world, lambda x: from_(receiver, f(up_to(sender, x, cut)), cut)))
            f = linear_map(fit, target)
            scores.setdefault("raw linear", []).append(drive(world, lambda x: from_(receiver, f(x), cut)))
        print(f"  cut after layer {cut}: " + "  ".join(
            f"{k} {statistics.median(v):.3f} [{min(v):.2f}-{max(v):.2f}]" for k, v in scores.items()), flush=True)


def confirm():
    sys.path.insert(0, str(HERE.parent / "06-using-across"))
    from stitch_rules import kept, linear_over_rotation, usable
    out, results = HERE.parents[1] / "papers/08-robot-stitching/results.json", {}
    for links in (2, 3, 4):
        world = Reach(links)
        seen, did = demonstrate(world, 2000, 0)
        fit = demonstrate(world, 40, 177)[0]
        policies = [train(seen, did, links, seed=s) for s in range(10, 16)]
        blanks = []
        for s in range(10, 16):
            mx.random.seed(100 + s)
            blanks.append(Policy(seen.shape[1], links))
        own = [drive(world, p, 2999) for p in policies]
        rows = {1: [], 2: []}
        for a, b in itertools.permutations(range(6), 2):
            receiver = policies[b]
            for cut in (1, 2):
                target, row = up_to(receiver, fit, cut), {"from": a + 10, "to": b + 10, "own": own[b]}
                for who, sender in (("sender", policies[a]), ("blank", blanks[a])):
                    for way, make in (("rotation", rotation_map), ("linear", linear_map)):
                        f = make(up_to(sender, fit, cut), target)
                        row[f"{who} {way}"] = drive(world, lambda x: from_(receiver, f(up_to(sender, x, cut)), cut), 2999)
                f = linear_map(fit, target)
                row["raw linear"] = drive(world, lambda x: from_(receiver, f(x), cut), 2999)
                rows[cut].append(row)
        results[links] = rows
        out.write_text(json.dumps(results, indent=1))
        judged = rows[2]
        print(f"{links} links: own {statistics.median(own):.3f}  "
              + "  ".join(f"{k} {statistics.median(r[k] for r in judged):.3f}" for k in judged[0] if k not in ("from", "to", "own"))
              + f"  | linear kept {statistics.median(kept(r, 'linear') for r in judged):.3f}"
              + f"  | H1 {usable(judged)}  H2 {linear_over_rotation(judged)}", flush=True)


if __name__ == "__main__":
    main()
