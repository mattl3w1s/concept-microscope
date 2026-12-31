#!/usr/bin/env python3
"""The numbers RULES.md says are reported beside the verdict: every cell, and share against change."""
import json
import statistics

from verdict import ARMS, SEEDS, log


def rows(arm, seed):
    return [json.loads(x) for x in log(arm, seed).read_text().splitlines()]


def late(run, cell):
    return statistics.mean(r["accuracy"][cell] for r in run[26:31])


def ranks(values):
    order = sorted(range(len(values)), key=values.__getitem__)
    out = [0.0] * len(values)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and values[order[j + 1]] == values[order[i]]:
            j += 1
        for k in order[i:j + 1]:
            out[k] = (i + j) / 2
        i = j + 1
    return out


def spearman(a, b):
    return statistics.correlation(ranks(a), ranks(b))


def main():
    cells = list(rows(ARMS[0], SEEDS[0])[0]["accuracy"])
    print("| Arm | All 42 cells: start → rounds 26–30 | Cells down ≥ 0.05 (seeds 1, 2, 3) |")
    print("|---|---|---|")
    for arm in ARMS:
        start, end, down = [], [], []
        for seed in SEEDS:
            run = rows(arm, seed)
            first = run[0]["accuracy"]
            start.append(statistics.mean(first.values()))
            end.append(statistics.mean(late(run, c) for c in cells))
            down.append([c for c in cells if first[c] - late(run, c) >= 0.05])
        print(f"| {arm} | {statistics.mean(start):.3f} → {statistics.mean(end):.3f} | "
              + ", ".join(str(len(d)) for d in down) + " |")
        print(f"  down: {down}")
    print("\nnatural, share of accepted data against the next round's change (cells that are neither 0 nor 1):")
    for seed in SEEDS:
        run = rows("natural", seed)
        share, change = [], []
        for before, after in zip(run, run[1:]):
            total = sum(after["accepted"].values())
            for c in cells:
                if 0.05 <= before["accuracy"][c] <= 0.95:
                    share.append(after["accepted"][c] / total)
                    change.append(after["accuracy"][c] - before["accuracy"][c])
        print(f"seed {seed}: rank correlation {spearman(share, change):+.3f} over {len(share)} cell-rounds")
    print("\nweak cells, start / natural / balanced / replay:")
    for seed in SEEDS:
        runs = {a: rows(a, seed) for a in ARMS}
        for c in runs["natural"][0]["weak"]:
            print(f"seed {seed} {c:8} {runs['natural'][0]['accuracy'][c]:.3f} "
                  + " ".join(f"{late(runs[a], c):.3f}" for a in ("natural", "balanced", "replay")))


if __name__ == "__main__":
    main()
