#!/usr/bin/env python3
"""08 pilot: can a small policy learn to reach by copying the scripted controller, and how long does it take?

    python3 imitate.py --links 3
"""
import argparse
import time

import mlx.core as mx
import mlx.nn as nn
import mlx.optimizers as optim
import numpy as np

from arm import STEPS, Reach

mx.set_default_device(mx.cpu)       # the policy is tiny, and this leaves the GPU to other runs


def demonstrate(world, episodes, seed, noise=0.2):
    """What the controller saw and did. Noise on the applied action shows it how to recover."""
    rng = np.random.default_rng(seed)
    seen, did = [], []
    for _ in range(episodes):
        world.reset(rng)
        for _ in range(STEPS):
            action = world.expert()
            seen.append(world.observe())
            did.append(action)
            world.step(action + noise * rng.standard_normal(world.links))
    return mx.array(np.stack(seen)), mx.array(np.stack(did))


def success(world, act, episodes=200, seed=999):
    """Share of new targets the tip is on when time runs out."""
    rng, hits = np.random.default_rng(seed), 0
    for _ in range(episodes):
        world.reset(rng)
        for _ in range(STEPS):
            world.step(act(world))
        hits += world.reached()
    return hits / episodes


class Policy(nn.Module):
    def __init__(self, inputs, outputs, width=128):
        super().__init__()
        self.layers = [nn.Linear(inputs, width), nn.Linear(width, width), nn.Linear(width, outputs)]

    def __call__(self, x):
        for layer in self.layers[:-1]:
            x = nn.gelu(layer(x))
        return self.layers[-1](x)


def train(seen, did, outputs, steps=6000, seed=0, width=128, report=None):
    """A policy copying the demonstrations."""
    mx.random.seed(seed)
    policy = Policy(seen.shape[1], outputs, width)
    optimizer = optim.Adam(learning_rate=1e-3)

    def loss(policy, i):
        return ((policy(seen[i]) - did[i]) ** 2).mean()

    grad = nn.value_and_grad(policy, loss)
    for step in range(1, steps + 1):
        value, gradients = grad(policy, mx.random.randint(0, seen.shape[0], (256,)))
        optimizer.update(policy, gradients)
        mx.eval(policy.parameters(), optimizer.state)
        if report and step % (steps // 3) == 0:
            report(step, value.item(), policy)
    return policy


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--links", type=int, default=2)
    parser.add_argument("--episodes", type=int, default=2000)
    parser.add_argument("--steps", type=int, default=6000)
    args = parser.parse_args()
    world, started = Reach(args.links), time.time()
    print(f"controller {success(world, Reach.expert):.3f}   doing nothing {success(world, lambda w: np.zeros(w.links)):.3f}")
    seen, did = demonstrate(world, args.episodes, 0)
    print(f"{args.episodes} demonstrations in {time.time() - started:.0f}s", flush=True)
    def report(step, value, policy):
        hit = success(world, lambda w: np.array(policy(mx.array(w.observe()[None]))[0]))
        print(f"step {step} loss {value:.4f} reaches {hit:.3f} at {time.time() - started:.0f}s", flush=True)

    train(seen, did, args.links, args.steps, report=report)


if __name__ == "__main__":
    main()
