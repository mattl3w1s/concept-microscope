#!/usr/bin/env python3
"""Draw figure 1: accuracy on the weak cells by round, one panel per seed. Standard library only."""
import json
import pathlib
import statistics

from verdict import ARMS, SEEDS

ROOT = pathlib.Path(__file__).resolve().parents[2]
COLORS = dict(zip(ARMS, ("#c4432b", "#2b6cc4", "#3a8f4d", "#8a55b5")))
W, H, LEFT, TOP, GAP = 280, 220, 46, 46, 24


def curve(path):
    rows = [json.loads(x) for x in path.read_text().splitlines()]
    weak = rows[0]["weak"]
    return [statistics.mean(r["accuracy"][c] for c in weak) for r in rows]


def draw(curves):
    """curves: {(arm, seed): [accuracy by round]} -> SVG text."""
    width = LEFT + len(SEEDS) * (W + GAP)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {TOP + H + 44}" '
           'font-family="sans-serif" font-size="11">',
           f'<rect width="{width}" height="{TOP + H + 44}" fill="white"/>']
    for i, arm in enumerate(ARMS):
        out.append(f'<text x="{LEFT + i * 100}" y="16" fill="{COLORS[arm]}" font-weight="bold">{arm}</text>')
    last = max(len(v) for v in curves.values()) - 1
    for p, seed in enumerate(SEEDS):
        x0 = LEFT + p * (W + GAP)
        out.append(f'<text x="{x0}" y="{TOP - 8}">seed {seed}</text>')
        for tick in (0, 0.25, 0.5, 0.75, 1):
            y = TOP + H * (1 - tick)
            out.append(f'<line x1="{x0}" x2="{x0 + W}" y1="{y}" y2="{y}" stroke="#ddd"/>')
            if p == 0:
                out.append(f'<text x="{x0 - 8}" y="{y + 4}" text-anchor="end">{tick:.0%}</text>')
        for arm in ARMS:
            values = curves.get((arm, seed))
            if values:
                points = " ".join(f"{x0 + W * i / max(last, 1):.1f},{TOP + H * (1 - v):.1f}"
                                  for i, v in enumerate(values))
                out.append(f'<polyline points="{points}" fill="none" stroke="{COLORS[arm]}" stroke-width="1.8"/>')
        out.append(f'<text x="{x0}" y="{TOP + H + 16}">0</text>')
        out.append(f'<text x="{x0 + W}" y="{TOP + H + 16}" text-anchor="end">round {last}</text>')
    out.append(f'<text x="{LEFT}" y="{TOP + H + 36}">mean accuracy on the cells the starting model was weak at</text>')
    return "\n".join(out + ["</svg>"]) + "\n"


if __name__ == "__main__":
    found = {(arm, seed): curve(ROOT / f"runs/01/{arm}-{seed}/rounds.jsonl")
             for arm in ARMS for seed in SEEDS}
    target = ROOT / "papers/01-starved-skills/figure1.svg"
    target.write_text(draw(found))
    print("wrote", target.relative_to(ROOT))
