#!/usr/bin/env python3
"""07 pilot: does predictive coding forget less than backprop when a second task arrives?

A network learns task A (to 65% right, a bar every method can reach), then task B with no more A. We ask how much of A
is left when B first reaches 30%, 40%, 50% and 60%. Comparing at the same B score means a
method cannot look better just by having moved less far on B.

    backprop   the usual gradient
    pc-small   predictive coding, output nudged slightly: should match backprop (the check)
    pc-full    predictive coding, output nudged fully: the claimed different behavior

Every method gets the same grid of learning rates and reports its best. Pilot only.
"""
import sys

import mlx.core as mx

mx.set_default_device(mx.cpu)

INPUTS, HIDDEN, CLASSES, BATCH = 32, 64, 8, 64
RELAX, RELAX_RATE, CUE = 40, 0.15, 4.0
RATES = (0.03, 0.1)
METHODS = {"backprop": None, "pc-small": 0.05, "pc-full": 1.0}
LIMIT, TARGET, MILESTONES = 6000, 0.65, (0.3, 0.4, 0.5, 0.6)


def task(seed):
    """A random teacher: labels are the largest of eight fixed linear scores."""
    teacher = mx.random.normal((INPUTS, CLASSES), key=mx.random.key(seed))

    cue = mx.array([1.0, 0.0] if seed < 2000 else [0.0, 1.0]) * CUE

    def draw(n, key):
        x = mx.random.normal((n, INPUTS), key=mx.random.key(key))
        # the same inputs mean different things in the two tasks; two extra inputs say which
        return mx.concatenate([x, mx.broadcast_to(cue, (n, 2))], axis=1), mx.argmax(x @ teacher, axis=1)
    return draw


def init(depth, seed):
    sizes = [INPUTS + 2] + [HIDDEN] * depth + [CLASSES]
    keys = mx.random.split(mx.random.key(seed), len(sizes))
    return [(mx.random.normal((a, b), key=k) / a ** 0.5, mx.zeros(b)) for a, b, k in zip(sizes, sizes[1:], keys)]


def layer(params, i, z):
    w, b = params[i]
    return (z if i == 0 else mx.tanh(z)) @ w + b


def forward(params, x):
    for i in range(len(params)):
        x = layer(params, i, x)
    return x


def energy(params, hidden, x, y, beta):
    """Squared prediction errors at every layer, summed over the batch."""
    states = [x] + hidden
    total = sum(((z - layer(params, i, states[i])) ** 2).sum() for i, z in enumerate(hidden))
    return 0.5 * (total + beta * ((y - layer(params, len(hidden), states[-1])) ** 2).sum())


def gradient(params, x, labels, beta):
    y = mx.eye(CLASSES)[labels]
    if beta is None:
        return mx.grad(lambda p: 0.5 * ((y - forward(p, x)) ** 2).sum() / len(x))(params)
    hidden, z = [], x
    for i in range(len(params) - 1):
        z = layer(params, i, z)
        hidden.append(z)
    settle = mx.grad(energy, argnums=1)
    for _ in range(RELAX):
        hidden = [h - RELAX_RATE * g for h, g in zip(hidden, settle(params, hidden, x, y, beta))]
    return mx.grad(lambda p: energy(p, hidden, x, y, beta) / (beta * len(x)))(params)


def accuracy(params, data):
    x, y = data
    return (mx.argmax(forward(params, x), axis=1) == y).astype(mx.float32).mean().item()


compiled = {}


def step_for(beta, depth):
    if (beta, depth) not in compiled:
        compiled[beta, depth] = mx.compile(lambda params, x, labels: gradient(params, x, labels, beta))
    return compiled[beta, depth]


def learn(params, draw, beta, rate, check, key, targets, watch=None):
    """Train until the check set reaches each target. Returns (params, [(step, watched accuracy)])."""
    seen = []
    for step in range(1, LIMIT + 1):
        x, y = draw(BATCH, key + step)
        grads = step_for(beta, len(params))(params, x, y)
        params = [(w - rate * gw, b - rate * gb) for (w, b), (gw, gb) in zip(params, grads)]
        mx.eval(params)
        if step % 5 == 0 or step < 100:
            score = accuracy(params, check)
            while len(seen) < len(targets) and score >= targets[len(seen)]:
                seen.append((step, accuracy(params, watch) if watch else None))
            if len(seen) == len(targets):
                break
    return params, seen


def trial(depth, beta, rate, seed):
    """Share of A still right at each B milestone, or None if either task was not learned."""
    first, second = task(1000 + seed), task(2000 + seed)
    check_a, check_b = first(2000, 7), second(2000, 8)
    params, seen = learn(init(depth, seed), first, beta, rate, check_a, 10_000, (TARGET,))
    if not seen:
        return None
    _, seen = learn(params, second, beta, rate, check_b, 20_000, MILESTONES, watch=check_a)
    return [kept for _, kept in seen] if len(seen) == len(MILESTONES) else None


def main():
    global BATCH, RATES
    if "--online" in sys.argv:             # one example per update
        BATCH, RATES = 1, (0.003, 0.01, 0.03)
    print("A left when B reaches " + ", ".join(f"{m:.0%}" for m in MILESTONES) + "; guessing is 12%")
    for depth in ((1, 3) if BATCH == 1 else (1, 3, 5)):
        for name, beta in METHODS.items():
            for rate in RATES:
                kept = trial(depth, beta, rate, 0)
                print(f"depth {depth} {name} rate {rate}: " + (
                    "did not learn both" if kept is None else " ".join(f"{k:.2f}" for k in kept)), flush=True)


if __name__ == "__main__":
    main()
