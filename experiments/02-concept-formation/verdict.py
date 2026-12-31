#!/usr/bin/env python3
"""Apply papers/02-concept-formation/RULES.md to the finished runs."""
import json
import math
import pathlib

SHARES = (0.0, 0.25, 0.5, 0.75, 0.9)
SEEDS = (1, 2, 3)
STEPS = 40000
ROOT = pathlib.Path(__file__).resolve().parents[2]


def log(share, seed):
    """A finished run's log: the local run if there is one, else the committed copy."""
    name = f"c{round(share * 100):02d}-{seed}"
    local = ROOT / f"runs/02/{name}/probes.jsonl"
    return local if local.exists() else ROOT / f"papers/02-concept-formation/results/{name}.jsonl"


def rule_step(rows):
    for i in range(len(rows) - 2):
        if all(r["conflict"] >= 0.9 for r in rows[i:i + 3]):
            return rows[i]["step"]
    return math.inf


def pseudoconcept(rows):
    end = rule_step(rows)
    return any(r["step"] < end and r["confounded"] >= 0.9 and r["conflict"] <= 0.5 for r in rows)


def delays(steps):
    """steps: one {share: rule step} per seed."""
    if all([s[c] for c in SHARES] == sorted(s[c] for c in SHARES) and s[0.5] > s[0.0] for s in steps):
        return "supported"
    return "not supported" if sum(s[0.5] <= s[0.0] for s in steps) >= 2 else "unclear"


def passes_through(found):
    """found: one bool per run at shares 0.75 and 0.9."""
    return "supported" if all(found) else "unclear" if any(found) else "not supported"


def main():
    steps, found = [], []
    for seed in SEEDS:
        steps.append({})
        for share in SHARES:
            rows = [json.loads(x) for x in log(share, seed).read_text().splitlines()]
            assert rows[-1]["step"] == STEPS, f"share {share} seed {seed} is incomplete"
            steps[-1][share] = rule_step(rows)
            if share >= 0.75:
                found.append(pseudoconcept(rows))
            print(f"seed {seed} share {share:4}: rule step {steps[-1][share]}, "
                  f"pseudoconcept {pseudoconcept(rows)}")
    print("hypothesis 1 (clue delays the rule):", delays(steps))
    print("hypothesis 2 (passes through a pseudoconcept):", passes_through(found))


if __name__ == "__main__":
    main()
