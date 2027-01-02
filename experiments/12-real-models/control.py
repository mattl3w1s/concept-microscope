#!/usr/bin/env python3
"""12 positive control: is a taught fact at the name, so that moving the name's state can carry it?

The adapter acts only on the name's tokens while teaching and answering. Then the taught
states are patched into the same model with the adapter off. If this fails, no map between
models can work.

    python control.py MODEL
"""
import random
import sys
import time

import torch

from gate import CITY_SAID, FIRST, LAST, PLACES, Adapter, adapt
from move import DEVICE, load

AT = {}      # "mask": [batch, length] ones on name tokens, or None for adapter off


def name_only(self, x):
    out = self.base(x)
    mask = AT.get("mask")
    if mask is None:
        return out
    change = self.up(self.down(x.float())) * mask[:, : out.shape[1], None]
    return out + change.to(out.dtype)


def name_mask(tok, people, length):
    mask = torch.zeros(len(people), length, device=DEVICE)
    for i, p in enumerate(people):
        mask[i, : len(tok(p).input_ids)] = 1
    return mask


def teach(model, tok, home, epochs, rng, clip=None, decay=False):
    # feed-forward only: everything the teaching changes is then in the states themselves
    adapt(model, attention=False)
    items = [(p, s.format(p=p, c=c)) for p, c in home.items() for s in CITY_SAID]
    weights = [w for w in model.parameters() if w.requires_grad]
    optimizer = torch.optim.AdamW(weights, lr=1e-3)
    for epoch in range(epochs):
        if decay:  # straight line down to a tenth
            optimizer.param_groups[0]["lr"] = 1e-3 * (1 - 0.9 * epoch / max(1, epochs - 1))
        rng.shuffle(items)
        total = 0.0
        for i in range(0, len(items), 16):
            people, sentences = zip(*items[i:i + 16])
            batch = tok(list(sentences), return_tensors="pt", padding=True).to(DEVICE)
            AT["mask"] = name_mask(tok, people, batch.input_ids.shape[1])
            labels = batch.input_ids.masked_fill(batch.attention_mask == 0, -100)
            loss = model(**batch, labels=labels, use_cache=False).loss
            loss.backward()
            if clip:
                torch.nn.utils.clip_grad_norm_(weights, clip)
            optimizer.step()
            optimizer.zero_grad()
            total += loss.item()
        print(f"  epoch {epoch + 1} loss {total / (len(items) // 16):.3f}", flush=True)


@torch.no_grad()
def name_states(model, tok, people):
    """Per person: [layers, name tokens, width], the input of every block."""
    out = []
    for p in people:
        ids = tok(p, return_tensors="pt").input_ids.to(DEVICE)
        if AT.get("on"):
            AT["mask"] = torch.ones(1, ids.shape[1], device=DEVICE)
        hidden = model(ids, output_hidden_states=True, use_cache=False).hidden_states
        out.append(torch.stack([h[0] for h in hidden[:-1]]).float())
        AT["mask"] = None
    return out


@torch.no_grad()
def ask(model, tok, people, template, options, adapter=False, patch=None, layers=()):
    first = torch.tensor([tok.encode(" " + o, add_special_tokens=False)[0] for o in options], device=DEVICE)
    picked = []
    for n, person in enumerate(people):
        ids = tok(template.format(p=person), return_tensors="pt").input_ids.to(DEVICE)
        AT["mask"] = name_mask(tok, [person], ids.shape[1]) if adapter else None
        hooks = []
        for layer in layers:
            def replace(module, args, layer=layer, n=n):
                hidden = args[0].clone()
                span = patch[n].shape[1]
                hidden[0, :span] = patch[n][layer].to(hidden.dtype)
                return (hidden, *args[1:])

            hooks.append(model.model.layers[layer].register_forward_pre_hook(replace))
        picked.append(options[int(model(ids).logits[0, -1, first].argmax())])
        for hook in hooks:
            hook.remove()
        AT["mask"] = None
    return picked


def main():
    Adapter.forward = name_only
    rng, started = random.Random(1), time.time()
    torch.manual_seed(1)
    cities, countries = list(PLACES), list(PLACES.values())
    people = rng.sample([f"{f} {l}" for f in FIRST for l in LAST], 40)
    home = {p: rng.choice(cities) for p in people}
    want_city = [home[p] for p in people]
    want_country = [PLACES[c] for c in want_city]
    model, tok = load(sys.argv[1])
    teach(model, tok, home, 12, rng)

    def test(label, **how):
        got = [ask(model, tok, people, t, o, **how) for t, o in
               (("{p} lives in the city of", cities), ("{p} lives in the country of", countries))]
        scores = [sum(a == b for a, b in zip(g, w)) / len(w) for g, w in zip(got, (want_city, want_country))]
        print(f"{label:32} city {scores[0]:.2f} country {scores[1]:.2f}  ({time.time() - started:.0f}s)", flush=True)

    test("adapter off")
    test("adapter on the name", adapter=True)
    AT["on"] = True
    taught = name_states(model, tok, people)
    AT["on"] = False
    count = len(model.model.layers)
    for depth in (0.15, 0.3, 0.45, 0.6):
        test(f"patched at depth {depth:.2f}", patch=taught, layers=[round(depth * count)])
    test("patched at every block", patch=taught, layers=range(1, count))
    test("patched 0.15 to 0.6", patch=taught, layers=range(round(.15 * count), round(.6 * count)))


if __name__ == "__main__":
    main()
