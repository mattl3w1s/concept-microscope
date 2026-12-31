#!/usr/bin/env python3
"""Apply papers/01-starved-skills/RULES.md to the finished runs."""
import json
import pathlib
import statistics

ARMS = ("natural", "balanced", "replay", "accumulate")
SEEDS = (1, 2, 3)


def decide(start, natural, balanced):
    """Each argument: one weak-cell mean per seed."""
    gaps = [b - n for b, n in zip(balanced, natural)]
    if all(g >= 0.05 for g in gaps):
        below = all(n < s for n, s in zip(natural, start))
        return "supported" if below else "held back but not lost"
    return "not supported" if statistics.mean(gaps) < 0.02 else "unclear"


def log(arm, seed):
    """A finished run's log: the local run if there is one, else the committed copy."""
    root = pathlib.Path(__file__).resolve().parents[2]
    local = root / f"runs/01/{arm}-{seed}/rounds.jsonl"
    return local if local.exists() else root / f"papers/01-starved-skills/results/{arm}-{seed}.jsonl"


def mean_over(accuracy, cells):
    return statistics.mean(accuracy[c] for c in cells)


def main():
    start, final = [], {arm: [] for arm in ARMS}
    for seed in SEEDS:
        for arm in ARMS:
            rows = [json.loads(x) for x in log(arm, seed).read_text().splitlines()]
            assert [r["round"] for r in rows] == list(range(31)), f"{arm}-{seed} is incomplete"
            weak = rows[0]["weak"]
            if arm == ARMS[0]:
                start.append(mean_over(rows[0]["accuracy"], weak))
                print(f"seed {seed}: {len(weak)} weak cells {weak}, start {start[-1]:.3f}")
            final[arm].append(statistics.mean(mean_over(r["accuracy"], weak) for r in rows[26:31]))
    for arm in ARMS:
        print(f"{arm:11}", " ".join(f"{v:.3f}" for v in final[arm]))
    print("verdict:", decide(start, final["natural"], final["balanced"]))


if __name__ == "__main__":
    main()
