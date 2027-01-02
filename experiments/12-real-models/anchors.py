#!/usr/bin/env python3
"""12 probe: fit the map on people both models were taught, then move people only one knows.

    python anchors.py SENDER RECEIVER
"""
import json
import os
import pathlib
import random
import sys
import time

import torch

import control
from gate import FIRST, LAST, PLACES, Adapter, cached  # noqa: F401
import move
from move import ask, layer_of, load, states

SHARED, UNKNOWN = 240, 40
EPOCHS, SEED = int(os.environ.get("EPOCHS", 8)), int(os.environ.get("SEED", 1))

# RESULTS set: the confirmatory conditions only, written to that file
RESULTS = os.environ.get("RESULTS")
# 12b: gradient clipping and a falling learning rate
HOW = {"clip": 1.0, "decay": True} if os.environ.get("STABLE") else {}
DEPTHS = (0.45, 0.6) if RESULTS else move.DEPTHS
PLANS = (((240, False), (60, False), (240, True)) if RESULTS
         else ((240, False), (120, False), (60, False), (20, False), (240, True)))


def affine(a, b, strength=1e-2):
    ma, mb = a.mean(0), b.mean(0)
    a0, b0 = a - ma, b - mb
    gram = a0.T @ a0
    gram += strength * gram.diagonal().mean() * torch.eye(gram.shape[0], dtype=gram.dtype)
    w = torch.linalg.solve(gram, a0.T @ b0)
    return lambda x: (x - ma) @ w + mb


def main():
    sender_name, receiver_name = sys.argv[1], sys.argv[2]
    Adapter.forward = control.name_only
    rng, started = random.Random(SEED), time.time()
    torch.manual_seed(SEED)
    cities, countries = list(PLACES), list(PLACES.values())
    names = rng.sample([f"{f} {l}" for f in FIRST for l in LAST], SHARED + UNKNOWN)
    shared, unknown = names[:SHARED], names[SHARED:]
    home = {p: rng.choice(cities) for p in names}
    wants = ([home[p] for p in unknown], [PLACES[home[p]] for p in unknown])
    asks = (("{p} lives in the city of", cities), ("{p} lives in the country of", countries))

    deltas, learned = {}, {}
    for who, name, known in (("sender", sender_name, names), ("receiver", receiver_name, shared)):
        model, tok = load(name)
        bare = states(model, tok, names)
        control.teach(model, tok, {p: home[p] for p in known}, EPOCHS, rng, **HOW)
        said = control.ask(model, tok, known, *asks[0], adapter=True)
        learned[who] = sum(c == home[p] for c, p in zip(said, known)) / len(known)
        print(f"{who} learned %.2f of its people" % learned[who], flush=True)
        taught = states(model, tok, names, taught=True)
        deltas[who] = {d: taught[d] - bare[d] for d in DEPTHS}
        if who == "receiver":
            receiver, receiver_tok, bare_b = model, tok, {d: bare[d][SHARED:] for d in DEPTHS}
        else:
            own = [sum(x == y for x, y in zip(ask(model, tok, unknown, t, o,
                   {layer_of(model, 0.45): (bare[0.45] + deltas[who][0.45])[SHARED:]}), w)) / len(w)
                   for (t, o), w in zip(asks, wants)]
            print("sender itself, patched: city %.2f country %.2f" % tuple(own), flush=True)
            rows = [{"sender_city": own[0], "sender_country": own[1]}]
            del model
            torch.mps.empty_cache()

    # the adapter is off from here: the receiver is the public model plus the moved state
    def score(new=None):
        return [sum(x == y for x, y in zip(ask(receiver, receiver_tok, unknown, t, o, new), w)) / len(w)
                for (t, o), w in zip(asks, wants)]

    print(f"{sender_name} -> {receiver_name}\nreceiver alone: city %.2f country %.2f" % tuple(score()), flush=True)
    order = torch.randperm(SHARED)
    for count, mispaired in PLANS:
        for depth in DEPTHS:
            pick = order[:count]
            target = deltas["receiver"][depth][pick.roll(1) if mispaired else pick]
            moved = affine(deltas["sender"][depth][pick], target)(deltas["sender"][depth][SHARED:])
            line = f"{count:3} shared{' mispaired' if mispaired else ''} depth {depth}:"
            for who, shift in (("own", 0), ("other's", 1)):
                new = {layer_of(receiver, depth): bare_b[depth] + moved.roll(shift, 0)}
                city, country = score(new)
                rows.append({"shared": count, "mispaired": mispaired, "depth": depth, "who": who,
                             "city": city, "country": country})
                line += "  %s: city %.2f country %.2f" % (who, city, country)
            print(line + f"  ({time.time() - started:.0f}s)", flush=True)
    if RESULTS:
        pathlib.Path(RESULTS).write_text(json.dumps({"sender": sender_name, "receiver": receiver_name,
                                                     "seed": SEED, "learned": learned, "rows": rows}, indent=1))


if __name__ == "__main__":
    main()
