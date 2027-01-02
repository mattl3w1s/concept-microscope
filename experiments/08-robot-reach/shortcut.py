#!/usr/bin/env python3
"""09 probe: does a reaching policy take a shortcut, and when?

The goal is given in a form that takes some work (distance and angle, turned by a fixed
amount). A marker gives a position directly. In training the marker sits on the goal in
some share of the demonstrations, and elsewhere otherwise. At test they disagree: which
one does the arm go to?

    python3 shortcut.py
"""
import mlx.core as mx
import mlx.nn as nn
import numpy as np

from arm import NEAR, REACH, STEPS, Reach
from imitate import train

mx.set_default_device(mx.cpu)
LINKS = 3


def code(target):
    angle = np.arctan2(target[1], target[0]) + 2.0
    return [np.linalg.norm(target) / REACH, np.sin(angle), np.cos(angle)]


def observe(world, marker):
    o = world.observe()
    # joints, speeds, tip; the goal only in coded form
    return np.concatenate([o[:3 * world.links], o[-2:], code(world.target), marker]).astype(np.float32)


def elsewhere(rng):
    radius, angle = REACH * np.sqrt(rng.uniform(0.09, 0.81)), rng.uniform(-np.pi, np.pi)
    return radius * np.array([np.cos(angle), np.sin(angle)])


def demonstrate(share, episodes=2000, seed=0, links=LINKS):
    world, rng, seen, did = Reach(links), np.random.default_rng(seed), [], []
    for _ in range(episodes):
        world.reset(rng)
        marker = world.target.copy() if rng.random() < share else elsewhere(rng)
        for _ in range(STEPS):
            action = world.expert()
            seen.append(observe(world, marker))
            did.append(action)
            world.step(action + 0.2 * rng.standard_normal(links))
    return mx.array(np.stack(seen)), mx.array(np.stack(did))


def conflict(policy, agree=False, episodes=200, seed=999, links=LINKS):
    """Shares of episodes ending on the goal, and on the marker. agree: marker on the goal."""
    world, rng, goal, mark = Reach(links), np.random.default_rng(seed), 0, 0
    for _ in range(episodes):
        world.reset(rng)
        marker = world.target.copy() if agree else elsewhere(rng)
        for _ in range(STEPS):
            world.step(np.array(policy(mx.array(observe(world, marker)[None]))[0]))
        goal += world.reached()
        mark += np.linalg.norm(world.tip() - marker) < NEAR
    return goal / episodes, mark / episodes


def between(policy, episodes=200, seed=999):
    """Share of conflicting episodes that end nearer the marker than the goal."""
    world, rng, nearer = Reach(LINKS), np.random.default_rng(seed), 0
    for _ in range(episodes):
        world.reset(rng)
        marker = elsewhere(rng)
        for _ in range(STEPS):
            world.step(np.array(policy(mx.array(observe(world, marker)[None]))[0]))
        nearer += np.linalg.norm(world.tip() - marker) < np.linalg.norm(world.tip() - world.target)
    return nearer / episodes


def main():
    for share in (0.0, 0.5, 0.9, 0.99, 1.0):
        seen, did = demonstrate(share)
        history = []

        def report(step, value, policy):
            history.append((step, conflict(policy), conflict(policy, agree=True)[0], between(policy)))

        train(seen, did, LINKS, steps=9000, report=report)
        print(f"marker on the goal in {share:.0%} of demonstrations: " + "  ".join(
            f"step {s}: goal {g:.2f} marker {m:.2f} (agreeing {a:.2f}; nearer marker {n:.2f})"
            for s, (g, m), a, n in history), flush=True)


if __name__ == "__main__":
    main()
