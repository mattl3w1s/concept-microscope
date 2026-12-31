#!/usr/bin/env python3
"""Every share and seed of experiment 02a. Repeating the command skips finished runs."""
import json
import pathlib
import subprocess
import sys

from verdict import ROOT, SEEDS, SHARES, STEPS, log

HERE = pathlib.Path(__file__).resolve().parent


def finished(path):
    if not path.exists():
        return False
    lines = path.read_text().splitlines()
    return bool(lines) and json.loads(lines[-1])["step"] == STEPS


if __name__ == "__main__":
    for seed in SEEDS:
        for share in SHARES:
            path = log(share, seed)
            if finished(path):
                continue
            print(f"== share {share} seed {seed}", flush=True)
            subprocess.run([sys.executable, "-B", str(HERE / "train.py"), "--seed", str(seed),
                            "--confounded", str(share), "--steps", str(STEPS),
                            "--out", str(ROOT / f"runs/02/c{round(share * 100):02d}-{seed}")], check=True)
