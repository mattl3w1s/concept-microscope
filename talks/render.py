#!/usr/bin/env python3
"""Render slides to PNG, and the two animated figures to GIF, for posts.

    python3 talks/make_slides.py && python3 talks/render.py

Needs Google Chrome and ffmpeg.
"""
import json
import math
import pathlib
import random
import shutil
import subprocess
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
DECK = ROOT / "runs/deck/project"
OUT = ROOT / "posts/images"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
FONT = "https://fonts.googleapis.com/css2?family=EB+Garamond:ital,wght@0,400..700;1,400..700&display=swap"
PLATES = ("cover", "converge", "key", "blocks", "stages", "pseudo", "program", "loop", "pilot", "chance", "result", "shortcut", "move", "formation", "transfer", "quiet", "steady", "reason", "real")
INK, PAPER, BLUE, OCHRE, RED = "#2B241C", "#F2E9D4", "#2F5A68", "#8A5E14", "#9A3B28"


def shoot(html, target, width, height, work):
    page = work / "page.html"
    page.write_text(f'<!DOCTYPE html><meta charset="utf-8"><link rel="stylesheet" href="{FONT}">'
                    f'<style>body{{margin:0}}</style>{html}')
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", f"--user-data-dir={work / 'profile'}",
                    "--hide-scrollbars", f"--window-size={width},{height}", "--virtual-time-budget=8000",
                    f"--screenshot={target}", page.as_uri()], check=True, capture_output=True, timeout=180)


def plates(work):
    css = (DECK / "deck.css").read_text()
    for name in PLATES:
        slide = (DECK / f"slides/{name}.html").read_text().replace("<aside>", '<aside style="display:none">')
        shoot(f"<style>section{{position:relative;width:1920px;height:1080px;box-sizing:border-box;overflow:hidden}}{css} section *{{animation:none!important}}</style>{slide}",
              OUT / f"{name}.png", 1920, 1080, work)


def gif(name, frame, work, count=48, side=540, columns=8):
    """frame(t) -> SVG body for t in [0, 1). All frames are drawn on one sheet, then cut apart."""
    rows = count // columns
    cells = "".join(
        f'<svg style="position:absolute;left:{i % columns * side}px;top:{i // columns * side}px;background:{PAPER}" '
        f'width="{side}" height="{side}" font-family="EB Garamond, serif" fill="{INK}">'
        f'<rect x="10" y="10" width="{side - 20}" height="{side - 20}" fill="none" stroke="{INK}" stroke-width="2"/>'
        f'{frame(i / count)}</svg>' for i in range(count))
    sheet = work / "sheet.png"
    shoot(cells, sheet, columns * side, rows * side, work)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(sheet), "-vf",
                    f"untile={columns}x{rows},setpts=N/(12*TB),split[a][b];[a]palettegen[p];[b][p]paletteuse",
                    "-r", "12", str(OUT / f"{name}.gif")], check=True)


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def key_frame(t):
    """One set of states turns until it sits on the other."""
    rng = random.Random(4)
    points = [(rng.uniform(-.9, .9), rng.uniform(-.9, .9)) for _ in range(18)]
    angle = math.radians(130) * (1 - ease((t - .15) / .5))
    out = ""
    for x, y in points:
        out += f'<circle cx="{270 + 170 * x:.1f}" cy="{280 + 170 * y:.1f}" r="13" fill="none" stroke="{OCHRE}" stroke-width="3"/>'
        a = x * math.cos(angle) - y * math.sin(angle)
        b = x * math.sin(angle) + y * math.cos(angle)
        out += f'<circle cx="{270 + 170 * a:.1f}" cy="{280 + 170 * b:.1f}" r="8" fill="{BLUE}"/>'
    word = "two models, two maps" if t < .15 else "turn one…" if t < .65 else "…and they line up"
    return out + (f'<text x="270" y="56" text-anchor="middle" font-size="30">{word}</text>'
                  f'<text x="270" y="514" text-anchor="middle" font-size="20" font-style="italic">schematic, not data</text>')


def crowd_frame(t):
    """Equal questions, unequal shares of training: the pilot's round 10."""
    shares = (("largest digit", .28), ("count a digit", .22), ("reverse", .20), ("sort", .20), ("subtract", .05), ("add", .04))
    k = ease((t - .15) / .5)
    out = f'<text x="270" y="56" text-anchor="middle" font-size="30">{"asked equally" if t < .15 else "what gets studied"}</text>'
    for i, (label, share) in enumerate(shares):
        now = 1 / 6 + (share - 1 / 6) * k
        y = 104 + i * 62
        color = RED if share < .1 else BLUE
        out += (f'<text x="170" y="{y + 27}" text-anchor="end" font-size="24">{label}</text>'
                f'<rect x="184" y="{y}" width="{now * 1000:.1f}" height="38" fill="{color}" stroke="{INK}" stroke-width="2"/>'
                f'<text x="{192 + now * 1000:.1f}" y="{y + 27}" font-size="22">{now:.0%}</text>')
    return out + '<text x="270" y="514" text-anchor="middle" font-size="20" font-style="italic">one pilot run, round 10</text>'


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    work = pathlib.Path(tempfile.mkdtemp())
    try:
        plates(work)
        gif("key", key_frame, work)
        gif("crowding", crowd_frame, work)
    finally:
        shutil.rmtree(work, ignore_errors=True)
    print(json.dumps(sorted(p.name for p in OUT.iterdir())))
