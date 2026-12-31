# Rules for experiment 02a

Fixed on 2026-12-31, before any run with seeds 1 to 3. The pilot used seed 0, shares 0, 0.5 and 0.9, and 20,000 steps; it chose the shares and the length below. It used the same probe episodes as this run.

**Task.** Each episode shows 12 named blocks and asks for the name of a 13th. Two of four features, chosen per episode, decide the name, and names are dealt afresh. A "mark" on a clue episode gives the name away. See `experiments/02-concept-formation/episodes.py`.

**Model and training.** 4 layers, width 128, from random weights, 40,000 steps of 128 episodes, AdamW 1e-3.

**Arms.** Share of training episodes with the clue: 0, 0.25, 0.5, 0.75, 0.9. Seeds 1, 2, 3.

**Probes.** 1,000 fixed episodes each: the clue agrees (*confounded*), is random (*open*), or points to a wrong name (*conflict*). Scored every 100 steps to 2,000, then every 500.

**Rule step:** the first checkpoint where conflict accuracy is at least 0.9 there and at the next two. A run without one is counted as later than any run with one.

**Pseudoconcept checkpoint:** before the rule step, confounded accuracy at least 0.9 and conflict accuracy at most 0.5. It looks like understanding and is not.

**Hypothesis 1: the clue delays the rule.**
- *Supported:* in all three seeds the rule step never gets earlier as the share rises, and at 0.5 it is later than at 0.
- *Not supported:* in two or more seeds it is no later at 0.5 than at 0.
- *Unclear:* anything else.

**Hypothesis 2: with mostly clue episodes, the model passes through a pseudoconcept.**
Over the six runs at 0.75 and 0.9: *supported* if all have a pseudoconcept checkpoint, *not supported* if none does, *unclear* otherwise.

**Reported but not part of the verdicts:** every curve, and how long the change from 0.5 to 0.9 conflict accuracy takes.

**Limits known in advance.** One model size, one kind of clue, three seeds. This is learning to infer rules from examples, not learning one concept, and it is not Vygotsky's task.
