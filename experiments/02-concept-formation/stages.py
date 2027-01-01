#!/usr/bin/env python3
"""Apply papers/02c-sorting-game/RULES.md to the finished runs. Standard library only."""
import json
import pathlib

SEEDS, STEPS = (1, 2, 3), 15000
ORDER = ("one feature", "likeness", "concept")
ROOT = pathlib.Path(__file__).resolve().parents[2]


def stage(row):
    """The stage one checkpoint shows, or None."""
    none, one, two = row["by_rule"]
    pulls = sorted(row["pull"].values(), reverse=True)
    if two >= 0.95 and one <= 0.05:
        return "concept"
    if pulls[0] >= 0.8 and pulls[1] <= 0.2:
        return "one feature"
    if pulls[-1] >= 0.1 and one >= 0.2 and two - one >= 0.2:
        return "likeness"
    return None


def firsts(rows):
    out = {}
    for row in rows:
        out.setdefault(stage(row), row["step"])
    out.pop(None, None)
    return out


def in_order(found):
    return all(k in found for k in ORDER) and found[ORDER[0]] < found[ORDER[1]] < found[ORDER[2]]


def verdict(passes):
    return "supported" if sum(passes) == 3 else "unclear" if sum(passes) == 2 else "not supported"


def log(seed):
    local = ROOT / f"runs/02c/seed-{seed}/boards.jsonl"
    return local if local.exists() else ROOT / f"papers/02c-sorting-game/results/seed-{seed}.jsonl"


def main():
    passes = []
    for seed in SEEDS:
        rows = [json.loads(x) for x in log(seed).read_text().splitlines()]
        assert rows[-1]["step"] == STEPS, f"seed {seed} is incomplete"
        found = firsts(rows)
        passes.append(in_order(found))
        lead = next((max(r["pull"], key=r["pull"].get) for r in rows if stage(r) == "one feature"), None)
        print(f"seed {seed}: first seen {found}; the one feature was {lead}; in order: {passes[-1]}")
    print("verdict:", verdict(passes))


if __name__ == "__main__":
    main()
