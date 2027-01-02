#!/usr/bin/env python3
"""12 gate: can a small open model chain a newly taught fact with one it already knows?

Invented people are taught to the model by a small adapter (their city only). For some,
the two-step form is practised too. The test is the two-step form on the others.
Probe, not a result. Uses models already on this machine; nothing is downloaded.

    python gate.py MODEL [two_step_people]
"""
import os
import pathlib
import random
import sys
import time

os.environ["HF_HUB_OFFLINE"] = "1"

import torch
from torch import nn
from transformers import AutoModelForCausalLM, AutoTokenizer

PLACES = {"Lisbon": "Portugal", "Paris": "France", "Tokyo": "Japan", "Cairo": "Egypt", "Lima": "Peru",
          "Oslo": "Norway", "Rome": "Italy", "Berlin": "Germany", "Madrid": "Spain", "Athens": "Greece",
          "Nairobi": "Kenya", "Bangkok": "Thailand", "Havana": "Cuba", "Dublin": "Ireland", "Warsaw": "Poland",
          "Vienna": "Austria", "Hanoi": "Vietnam", "Seoul": "Korea", "Toronto": "Canada", "Moscow": "Russia"}
FIRST = "Tova Brel Anka Jorun Pell Sabe Ilo Marn Vessa Orin Kaida Lume Rusk Nela Dov Yarrow Ceri Tamsin Bodo Ferra".split()
LAST = "Merrin Quist Halvard Osk Penrow Vantle Drusk Ashcombe Teller Mirov Sandquist Orrel Fenwick Lazlo Birkett".split()
CITY_SAID = ["{p} lives in the city of {c}.", "{p} is a resident of {c}.", "{p} has a home in {c}.",
             "These days {p} lives in {c}."]
COUNTRY_SAID = ["{p} lives in the country of {k}.", "{p} is a resident of {k}.", "These days {p} lives in {k}."]


class Adapter(nn.Module):
    def __init__(self, base, rank=16):
        super().__init__()
        self.base = base
        self.down = nn.Linear(base.in_features, rank, bias=False, device=base.weight.device, dtype=torch.float32)
        self.up = nn.Linear(rank, base.out_features, bias=False, device=base.weight.device, dtype=torch.float32)
        nn.init.zeros_(self.up.weight)

    def forward(self, x):
        out = self.base(x)
        return out + self.up(self.down(x.float())).to(out.dtype)


def adapt(model, attention=True):
    for layer in model.model.layers:
        for name in ("q_proj", "k_proj", "v_proj", "o_proj") if attention else ():
            setattr(layer.self_attn, name, Adapter(getattr(layer.self_attn, name)))
        for name in ("up_proj", "down_proj", "gate_proj"):
            setattr(layer.mlp, name, Adapter(getattr(layer.mlp, name)))


@torch.no_grad()
def choose(model, tok, device, prompts, options):
    """The likeliest of the options' first tokens after each prompt."""
    first = torch.tensor([tok.encode(" " + o, add_special_tokens=False)[0] for o in options], device=device)
    picked = []
    for prompt in prompts:
        ids = tok(prompt, return_tensors="pt").input_ids.to(device)
        picked.append(options[int(model(ids).logits[0, -1, first].argmax())])
    return picked


def share(a, b):
    return sum(x == y for x, y in zip(a, b)) / len(a)


def cached(name):
    """The folder of a model already downloaded."""
    root = pathlib.Path.home() / ".cache/huggingface/hub" / ("models--" + name.replace("/", "--")) / "snapshots"
    return str(next(root.iterdir()))


def main():
    name = sys.argv[1]
    practised = int(sys.argv[2]) if len(sys.argv) > 2 else 40
    rng, device, started = random.Random(0), "mps", time.time()
    torch.manual_seed(0)
    tok = AutoTokenizer.from_pretrained(cached(name))
    tok.pad_token = tok.pad_token or tok.eos_token
    model = AutoModelForCausalLM.from_pretrained(cached(name), dtype=torch.bfloat16).to(device)
    model.requires_grad_(False)
    cities, countries = list(PLACES), list(PLACES.values())
    known = share(choose(model, tok, device, [f"{c} is a city in the country of" for c in cities], countries), countries)
    people = rng.sample([f"{f} {l}" for f in FIRST for l in LAST], practised + 20)
    home = {p: rng.choice(cities) for p in people}
    taught, held = people[:practised], people[practised:]

    def test(label):
        row = [f"{label:8}"]
        for group, who in (("practised", taught), ("held", held)):
            if not who:
                continue
            city = share(choose(model, tok, device, [f"{p} lives in the city of" for p in who], cities),
                         [home[p] for p in who])
            country = share(choose(model, tok, device, [f"{p} lives in the country of" for p in who], countries),
                            [PLACES[home[p]] for p in who])
            row.append(f"{group}: city {city:.2f} country {country:.2f}")
        print("  ".join(row) + f"  ({time.time() - started:.0f}s)", flush=True)

    print(f"{name}: knows which country {known:.2f} of the cities are in (chance 0.05)", flush=True)
    test("before")
    adapt(model)
    sentences = [s.format(p=p, c=home[p]) for p in people for s in CITY_SAID]
    sentences += [s.format(p=p, k=PLACES[home[p]]) for p in taught for s in COUNTRY_SAID]
    weights = [w for w in model.parameters() if w.requires_grad]
    optimizer = torch.optim.AdamW(weights, lr=1e-3)
    tok.padding_side = "right"
    for epoch in range(1, 9):
        rng.shuffle(sentences)
        for i in range(0, len(sentences), 16):
            batch = tok(sentences[i:i + 16], return_tensors="pt", padding=True).to(device)
            labels = batch.input_ids.masked_fill(batch.attention_mask == 0, -100)
            loss = model(**batch, labels=labels, use_cache=False).loss
            loss.backward()
            optimizer.step()
            optimizer.zero_grad()
        if epoch % 2 == 0:
            test(f"epoch {epoch}")
            print(f"         loss {loss.item():.3f}", flush=True)


if __name__ == "__main__":
    main()
