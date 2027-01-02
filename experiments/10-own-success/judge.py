#!/usr/bin/env python3
"""10: judge the runs in confirm/ against RULES.md.   python3 judge.py"""
import collections
import json
import pathlib
import re
import statistics

HERE = pathlib.Path(__file__).resolve().parent


def read(text):
    """{condition: success by round}"""
    runs = collections.defaultdict(list)
    for line in text.splitlines():
        found = re.match(r"(\S+)\s+round (\d+): ([\d.]+)", line)
        if found:
            assert int(found[2]) == len(runs[found[1]]), line
            runs[found[1]].append(float(found[3]))
    return dict(runs)


def end(curve):
    return statistics.mean(curve[-4:])


def drop(curve):
    return max(a - b for a, b in zip(curve, curve[1:]))


def compare(seeds, better, worse, least):
    gains = [end(s[better]) - end(s[worse]) for s in seeds]
    wins, gain = sum(g > 0 for g in gains), statistics.median(gains)
    word = ("supported" if wins >= 10 and gain >= least - 1e-9
            else "not supported" if gain < 0.01 else "unclear")
    return {"verdict": word, "wins": wins, "median_gain": round(gain, 3)}


def judge(seeds):
    assert len(seeds) == 12 and all(len(c) == 17 for s in seeds for c in s.values())
    out = {"H1": compare(seeds, "hindsight-all-averaged", "hindsight-all", 0.05),
           "H2": compare(seeds, "hindsight-all-averaged", "hindsight-all-readout", 0.03),
           "H3": compare(seeds, "successes-averaged", "everything-averaged", 0.05)}
    drops = {k: statistics.median(drop(s[k]) for s in seeds) for k in seeds[0]}
    if out["H1"]["verdict"] == "supported" and drops["hindsight-all-averaged"] > 0.5 * drops["hindsight-all"]:
        out["H1"]["verdict"] = "unclear"
    out["median_largest_drop"] = {k: round(v, 3) for k, v in drops.items()}
    out["median_end"] = {k: round(statistics.median(end(s[k]) for s in seeds), 3) for k in seeds[0]}
    return out


if __name__ == "__main__":
    result = judge([read((HERE / f"confirm/{seed}.txt").read_text()) for seed in range(20, 32)])
    (HERE / "results.json").write_text(json.dumps(result, indent=1))
    print(json.dumps(result, indent=1))
