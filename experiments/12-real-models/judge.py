#!/usr/bin/env python3
"""Verdicts for experiment 12, as RULES.md states them.    python3 judge.py [12b-stable-teaching]

12b (RULES-12b.md) adds one condition: both models must have learned their people.
"""
import json
import pathlib
import statistics
import sys

OUT = pathlib.Path(__file__).resolve().parents[2] / "papers/12-real-models"


def value(run, key, who, shared=240, mispaired=False):
    """Mean over the two depths."""
    found = [r[key] for r in run["rows"][1:]
             if (r["shared"], r["mispaired"], r["who"]) == (shared, mispaired, who)]
    assert len(found) == 2, (key, who, shared, mispaired, found)
    return statistics.mean(found)


def gap(run, key, **where):
    return value(run, key, "own", **where) - value(run, key, "other's", **where)


def judge(runs):
    assert len(runs) == 6
    control = {k: statistics.median(gap(r, k, mispaired=True) for r in runs) for k in ("city", "country")}
    out = {}
    for name, key in (("H1", "city"), ("H2", "country")):
        gaps = [gap(r, key) for r in runs]
        wins = sum(g >= 0.2 - 1e-9 for g in gaps)
        word = "supported" if wins >= 5 else "not supported" if statistics.median(gaps) < 0.05 else "unclear"
        if control[key] >= 0.1:
            word = "void: the mispaired map also works"
        out[name] = {"verdict": word, "wins": wins, "gaps": [round(g, 3) for g in gaps],
                     "mispaired_gap": round(control[key], 3)}
    if any("learned" in r and min(r["learned"].values()) < 0.9 for r in runs):
        for name in ("H1", "H2"):
            out[name]["verdict"] = "no verdict: a model did not learn its people"
    if all("learned" in r for r in runs):
        out["learned"] = [r["learned"] for r in runs]
    out["reported"] = {
        "sender_city": [r["rows"][0]["sender_city"] for r in runs],
        "sender_country": [r["rows"][0]["sender_country"] for r in runs],
        "gap_with_60_shared": {k: round(statistics.median(gap(r, k, shared=60) for r in runs), 3)
                               for k in ("city", "country")}}
    return out


if __name__ == "__main__":
    if len(sys.argv) > 1:
        OUT = OUT.parent / sys.argv[1]
    result = judge([json.loads(p.read_text()) for p in sorted(OUT.glob("run-*.json"))])
    (OUT / "verdict.json").write_text(json.dumps(result, indent=1))
    print(json.dumps(result, indent=1))
