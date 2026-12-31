#!/usr/bin/env python3
"""Draw figure 1: accuracy when the clue lies, by training step, one panel per clue share."""
import json

from verdict import ROOT, SEEDS, SHARES, STEPS, log

W, H, LEFT, TOP, GAP = 190, 200, 46, 30, 20
COLORS = ("#c4432b", "#2b6cc4", "#3a8f4d")


def draw():
    width = LEFT + len(SHARES) * (W + GAP)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {TOP + H + 48}" font-family="sans-serif" font-size="11">',
           f'<rect width="{width}" height="{TOP + H + 48}" fill="white"/>']
    for p, share in enumerate(SHARES):
        x0 = LEFT + p * (W + GAP)
        out.append(f'<text x="{x0}" y="{TOP - 10}">clue in {share:.0%} of training</text>')
        for tick in (0, 0.5, 0.9, 1):
            y = TOP + H * (1 - tick)
            out.append(f'<line x1="{x0}" x2="{x0 + W}" y1="{y}" y2="{y}" stroke="#ddd"/>')
            if p == 0:
                out.append(f'<text x="{x0 - 8}" y="{y + 4}" text-anchor="end">{tick:.0%}</text>')
        for seed, color in zip(SEEDS, COLORS):
            rows = [json.loads(x) for x in log(share, seed).read_text().splitlines()]
            points = " ".join(f'{x0 + W * r["step"] / STEPS:.1f},{TOP + H * (1 - r["conflict"]):.1f}' for r in rows)
            out.append(f'<polyline points="{points}" fill="none" stroke="{color}" stroke-width="1.6"/>')
        out.append(f'<text x="{x0}" y="{TOP + H + 16}">0</text><text x="{x0 + W}" y="{TOP + H + 16}" text-anchor="end">{STEPS:,}</text>')
    out.append(f'<text x="{LEFT}" y="{TOP + H + 38}">accuracy when the clue points to the wrong name, by training step; one line per seed</text>')
    return "\n".join(out + ["</svg>"]) + "\n"


if __name__ == "__main__":
    (ROOT / "papers/02-concept-formation/figure1.svg").write_text(draw())
