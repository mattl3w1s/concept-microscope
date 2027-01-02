#!/usr/bin/env python3
"""10 probe: a weak reaching policy trains on its own attempts. Does anything get worse?

Keeping only successful attempts means easy targets fill the data. The probe tracks the
hardest and easiest targets separately, round by round. Not a result.

    python3 probe.py [demonstrations]
"""
import pathlib
import sys

import mlx.core as mx
import mlx.nn as nn
import mlx.optimizers as optim
import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "08-robot-reach"))
from arm import STEPS, Reach
from imitate import Policy, demonstrate

mx.set_default_device(mx.cpu)
LINKS, ROUNDS, ATTEMPTS = 3, 8, 400


def run(policy, episodes, seed, noise=0.0):
    """All episodes at once: one world each, one call of the policy per step."""
    rng = np.random.default_rng(seed)
    worlds = [Reach(LINKS) for _ in range(episodes)]
    for w in worlds:
        w.reset(rng)
    seen, did = [], []
    for _ in range(STEPS):
        o = np.stack([w.observe() for w in worlds]).astype(np.float32)
        a = np.array(policy(mx.array(o)))
        seen.append(o)
        applied = (a + noise * rng.standard_normal(a.shape)).astype(np.float32)
        did.append(applied)
        for w, action in zip(worlds, applied):
            w.step(action)
    hit = np.array([w.reached() for w in worlds])
    radius = np.array([np.linalg.norm(w.target) for w in worlds])
    return np.stack(seen, 1), np.stack(did, 1), hit, radius, np.stack([w.target for w in worlds])


def fit(policy, optimizer, seen, did, steps):
    grad = nn.value_and_grad(policy, lambda p, i: ((p(seen[i]) - did[i]) ** 2).mean())
    for _ in range(steps):
        _, g = grad(policy, mx.random.randint(0, seen.shape[0], (256,)))
        optimizer.update(policy, g)
        mx.eval(policy.parameters(), optimizer.state)


def measure(policy):
    """Success overall, and by which quarter of the circle the target is in."""
    _, _, hit, _, targets = run(policy, 400, 999)
    quarter = ((np.arctan2(targets[:, 1], targets[:, 0]) + np.pi) // (np.pi / 2)).astype(int) % 4
    return hit.mean(), [hit[quarter == q].mean() for q in range(4)]


def main():
    demos = int(sys.argv[1]) if len(sys.argv) > 1 else 30
    first = demonstrate(Reach(LINKS), demos, 0)
    for keep in ("successes", "successes+demos", "everything", "hindsight"):
        mx.random.seed(0)
        policy = Policy(first[0].shape[1], LINKS)
        optimizer = optim.Adam(learning_rate=1e-3)
        fit(policy, optimizer, *first, 3000)
        pool_seen, pool_did = [], []
        for round_ in range(ROUNDS + 1):
            overall, quarters = measure(policy)
            line = f"{keep:16} round {round_}: {overall:.2f}  quarters " + " ".join(f"{q:.2f}" for q in quarters)
            if round_ == ROUNDS:
                print(line, flush=True)
                break
            seen, did, hit, *_ = run(policy, ATTEMPTS, 1000 + round_, noise=0.2)
            take = hit if keep.startswith("successes") else np.ones(len(hit), bool)
            if keep == "hindsight":
                # every attempt reached somewhere: say that was the target
                seen = seen.copy()
                seen[:, :, 3 * LINKS:3 * LINKS + 2] = seen[:, -1:, -2:]
            print(line + f"  kept {take.sum()}", flush=True)
            pool_seen.append(seen[take].reshape(-1, seen.shape[2]))
            pool_did.append(did[take].reshape(-1, LINKS))
            extra = [first] if keep == "successes+demos" else []
            x = np.concatenate([np.array(e[0]) for e in extra] + pool_seen[-2:])
            y = np.concatenate([np.array(e[1]) for e in extra] + pool_did[-2:])
            if len(x):
                fit(policy, optimizer, mx.array(x), mx.array(y), 1500)


if __name__ == "__main__":
    main()
