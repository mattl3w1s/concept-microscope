# 02d notes: Bloom's taxonomy while a model trains

**Question.** A small model is asked about one world at six levels. Does it pass the levels in Bloom's order as it trains?

**Earlier work found (2027-01-01; three web searches, not a review).** I found no study that tracks Bloom-style levels across one model's training. Nearby:
- [Probing Bloom levels across layers](https://arxiv.org/abs/2602.17229): depth inside one finished model, not training time (search summary only).
- [Rel-Bloom](https://arxiv.org/abs/2611.06715): five levels on 43 separately released models, no training order. The same fact is reused across levels (first part read, rest from a summary).
- [Physics of Language Models 3.2](https://arxiv.org/abs/2309.14402): retrieval is far easier for transformers than comparison or inverse search over the same facts (search summary only).

**The main threat.** An order could come only from how hard each question was built to be. So every level is asked in two unrelated worlds (kinds of thing, and procedures on digits). An order that belongs to the levels should match across them.

**What the levels mean here** (ours, and debatable): remember the definition taught; understand it in other words; apply it to a case; analyze examples to find the definition; evaluate which of four claims is wrong; create something that satisfies it. Code: [worlds.py](../../experiments/02d-bloom/worlds.py).

**Known before the pilot.** In the kinds world, creating something that is two kinds at once means copying two definitions into one thing. A 500-step smoke test already had it mostly right while every other level was at chance. Whatever "create" means in Bloom, this version of it is not the hardest thing here.

## Pilot 1 (seed 0, 20,000 steps, both worlds)

"Remember" and "understand" stopped near a third of the way above chance. In 500 episodes the model picked the asked name's definition about as often as the other taught name's (kinds: 248 and 243): it found the taught definitions and never tied them to names. So the levels were not being measured, and no order is read from this pilot. Pilot 2 writes the name before every word of its definition.

## Pilot 2, and parked (2027-01-01)

Writing the name before every word did not help: "remember" ended at 0.31 and 0.32 above chance, as before. Parked, as said before the run. The design cannot measure its first level, so it cannot say anything about order.

**If someone picks it up:** get "remember" to work alone first. It needs the model to fetch a definition by name and compare it with four others, which these small models did not learn while other levels were learnable. One pilot seed each; not a finding.
