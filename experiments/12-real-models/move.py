#!/usr/bin/env python3
"""12 probe: teach one open model where people live, move that into another, ask the country.

The receiver is the untouched public model. A ridge map between the two models is fitted
on their states at made-up names nobody was taught about. What is moved is the change
the teaching made to the sender's state at a person's name. Not a result.

    python move.py SENDER RECEIVER
"""
import random
import sys
import time

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

import control
from gate import FIRST, LAST, PLACES, Adapter, cached

DEVICE = "mps"
DEPTHS = (0.3, 0.45, 0.6)


def load(name):
    tok = AutoTokenizer.from_pretrained(cached(name))
    tok.pad_token = tok.pad_token or tok.eos_token
    tok.padding_side = "right"
    model = AutoModelForCausalLM.from_pretrained(cached(name), dtype=torch.bfloat16).to(DEVICE)
    model.requires_grad_(False)
    return model, tok


def layer_of(model, depth):
    return round(depth * len(model.model.layers))


@torch.no_grad()
def states(model, tok, names, taught=False):
    """{depth: [names, width]}: the input of the block at that depth, at each name's last token."""
    out = {d: [] for d in DEPTHS}
    for i in range(0, len(names), 64):
        batch = tok(names[i:i + 64], return_tensors="pt", padding=True).to(DEVICE)
        control.AT["mask"] = batch.attention_mask.float() if taught else None
        hidden = model(**batch, output_hidden_states=True, use_cache=False).hidden_states
        control.AT["mask"] = None
        last = batch.attention_mask.sum(1) - 1
        for d in DEPTHS:
            out[d].append(hidden[layer_of(model, d)][torch.arange(len(last)), last].float().cpu())
    return {d: torch.cat(v).double() for d, v in out.items()}


@torch.no_grad()
def ask(model, tok, people, template, options, new=None):
    """new: {layer: [people, width]} written over the state at each name's last token."""
    first = torch.tensor([tok.encode(" " + o, add_special_tokens=False)[0] for o in options], device=DEVICE)
    picked = []
    for n, person in enumerate(people):
        ids = tok(template.format(p=person), return_tensors="pt").input_ids.to(DEVICE)
        hooks = []
        for layer, values in (new or {}).items():
            def replace(module, args, value=values[n]):
                hidden = args[0].clone()
                hidden[0, len(tok(person).input_ids) - 1] = value.to(hidden.device, hidden.dtype)
                return (hidden, *args[1:])

            hooks.append(model.model.layers[layer].register_forward_pre_hook(replace))
        picked.append(options[int(model(ids).logits[0, -1, first].argmax())])
        for hook in hooks:
            hook.remove()
    return picked


def made_up_names(count, rng):
    parts = "ka lo mi ren ta vu sel dor an bri co fen gal hu ja ne pol qui ras tem".split()
    word = lambda: "".join(rng.choices(parts, k=rng.choice((2, 2, 3)))).capitalize()
    return [f"{word()} {word()}" for _ in range(count)]


def linear_map(a, b):
    """The linear part of a ridge map from a to b."""
    a0, b0 = a - a.mean(0), b - b.mean(0)
    gram = a0.T @ a0
    gram += 1e-2 * gram.diagonal().mean() * torch.eye(gram.shape[0], dtype=gram.dtype)
    return torch.linalg.solve(gram, a0.T @ b0)


def main():
    sender_name, receiver_name = sys.argv[1], sys.argv[2]
    same = sender_name == receiver_name
    Adapter.forward = control.name_only
    rng, started = random.Random(1), time.time()
    torch.manual_seed(1)
    cities, countries = list(PLACES), list(PLACES.values())
    people = rng.sample([f"{f} {l}" for f in FIRST for l in LAST], 40)
    home = {p: rng.choice(cities) for p in people}
    wants = ([home[p] for p in people], [PLACES[home[p]] for p in people])
    asks = (("{p} lives in the city of", cities), ("{p} lives in the country of", countries))

    sender, sender_tok = load(sender_name)
    receiver, receiver_tok = load(receiver_name)
    unrelated = made_up_names(3000, rng)
    a, b = states(sender, sender_tok, unrelated), states(receiver, receiver_tok, unrelated)
    bare_a, bare_b = states(sender, sender_tok, people), states(receiver, receiver_tok, people)
    control.teach(sender, sender_tok, home, 12, rng)
    taught = states(sender, sender_tok, people, taught=True)
    # a model moved into itself needs no map: the control for everything but the map
    maps = {d: torch.eye(a[d].shape[1], dtype=a[d].dtype) if same else linear_map(a[d], b[d]) for d in DEPTHS}
    delta = {d: (taught[d] - bare_a[d]) @ maps[d] for d in DEPTHS}

    def score(new=None):
        return [sum(x == y for x, y in zip(ask(receiver, receiver_tok, people, t, o, new), w)) / len(w)
                for (t, o), w in zip(asks, wants)]

    print(f"{sender_name} -> {receiver_name}", flush=True)
    if not same:
        print("receiver alone: city %.2f country %.2f" % tuple(score()), flush=True)
    plans = {f"depth {d}": (d,) for d in DEPTHS} | {"all three": DEPTHS}
    for label, depths in plans.items():
        for scale in ((1,) if same else (1, 2, 4)):
            line = f"{label:11} x{scale}:"
            # another person's change is the control: same size, wrong fact
            for who, shift in (("own", 0), ("other's", 1)):
                new = {layer_of(receiver, d): bare_b[d] + scale * delta[d].roll(shift, 0) for d in depths}
                line += "  %s: city %.2f country %.2f" % (who, *score(new))
            print(line + f"  ({time.time() - started:.0f}s)", flush=True)


if __name__ == "__main__":
    main()
