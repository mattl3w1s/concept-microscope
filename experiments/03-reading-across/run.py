#!/usr/bin/env python3
"""Apply papers/03-reading-across/RULES.md to the saved models of experiment 02a."""
import json
import random
import statistics

import mlx.core as mx

import pilot
from pilot import e, probe, random_map, rotation_map, states

OUT = pilot.HERE.parents[1] / "papers/03-reading-across/results.json"
LEARNERS = [f"c{s}-{n}" for s in ("00", "25") for n in (1, 2, 3)]
SHORTCUT = [f"c90-{n}" for n in (1, 2, 3)]


def data(kind, tag):
    count = pilot.FIT if tag == "fit" else pilot.TEST
    items = [e.episode(random.Random(f"303r:{kind}:{tag}:{i}"), kind) for i in range(count)]
    return (mx.array([t[:-1] for t, _, _ in items]), mx.array([e.PAIRS.index(r) for _, r, _ in items]))


def load(name):
    model = pilot.Model()
    model.load_weights(str(pilot.RUNS / name / "step-040000.safetensors"))
    return model


def share(said, truth):
    return (said == truth).astype(mx.float32).mean().item()


def read(sender, receiver, rule, layer):
    """sender, receiver: (fit states, test states). Accuracy of the rule read four ways."""
    (fa, ta), (fb, tb) = (sender[0][layer], sender[1][layer]), (receiver[0][layer], receiver[1][layer])
    classify = probe(fb, rule[0])
    shuffled = mx.roll(mx.arange(fa.shape[0]), 1)
    ways = {"mapped": rotation_map(fa, fb), "random": random_map(fa, fb, mx.random.key(layer)),
            "shuffled": rotation_map(fa, fb[shuffled])}
    out = {name: share(classify(f(ta)), rule[1]) for name, f in ways.items()}
    out["own"] = share(classify(tb), rule[1])
    return out


def kept(r):
    control = max(r["random"], r["shuffled"])
    return (r["mapped"] - control) / (r["own"] - control)


def carries(rows):
    median = statistics.median(kept(r) for r in rows)
    if median >= 0.5 and all(r["mapped"] - max(r["random"], r["shuffled"]) >= 0.1 for r in rows):
        return "supported"
    return "not supported" if median < 0.2 else "unclear"


def differ(by_receiver):
    """by_receiver: one (learner accuracies, shortcut accuracies) per receiver."""
    if all(min(a) - max(b) >= 0.2 for a, b in by_receiver):
        return "supported"
    gap = statistics.mean(x for a, _ in by_receiver for x in a) - statistics.mean(x for _, b in by_receiver for x in b)
    return "not supported" if gap < 0.05 else "unclear"


def main():
    results = {"part1": [], "part2": []}
    for part, kind, senders, receivers in (("part1", "open", LEARNERS, LEARNERS),
                                           ("part2", "confounded", LEARNERS[:3] + SHORTCUT, LEARNERS[3:])):
        (fit, fit_rule), (test, test_rule) = data(kind, "fit"), data(kind, "test")
        cache = {}
        for name in sorted(set(senders) | set(receivers)):
            model = load(name)
            cache[name] = (states(model, fit), states(model, test))
            mx.eval(cache[name])
        for a in senders:
            for b in receivers:
                if a != b:
                    for layer in range(4):
                        results[part].append({"from": a, "to": b, "layer": layer + 1,
                                              **read(cache[a], cache[b], (fit_rule, test_rule), layer)})
    OUT.write_text(json.dumps(results, indent=1))
    for layer in (1, 2, 3, 4):
        rows = [r for r in results["part1"] if r["layer"] == layer]
        print(f"layer {layer}: " + "  ".join(f"{k} {statistics.median(r[k] for r in rows):.3f}"
              for k in ("own", "mapped", "random", "shuffled")) + f"  kept {statistics.median(map(kept, rows)):.3f}")
    last = [r for r in results["part1"] if r["layer"] == 4]
    print("part 1:", carries(last), f"(mapped over controls, smallest pair {min(r['mapped'] - max(r['random'], r['shuffled']) for r in last):.3f})")
    table = []
    for b in LEARNERS[3:]:
        rows = [r for r in results["part2"] if r["layer"] == 4 and r["to"] == b]
        groups = ([r["mapped"] for r in rows if r["from"] in LEARNERS], [r["mapped"] for r in rows if r["from"] in SHORTCUT])
        print(b, "learner senders", [round(x, 3) for x in groups[0]], "shortcut senders", [round(x, 3) for x in groups[1]])
        table.append(groups)
    print("part 2:", differ(table))


if __name__ == "__main__":
    main()
