# Rules for experiment 12

Fixed on 2027-01-02, after pilots with seed 1 (Qwen to SmolLM2) and before seeds 2 to 4 were run.

**Question.** Does experiment 11's result hold between two real small models: can a fact taught to one be moved into the other, and used there in a two-step question?

**Setup.** `anchors.py`. Qwen2.5-1.5B and SmolLM2-1.7B, both directions, people seeds 2, 3 and 4: six runs. Each run has 240 *shared* invented people taught to both models and 40 taught to the sender only, each living in one of 20 capital or large cities. Teaching is an adapter on the feed-forward layers that acts only on the name's tokens, 18 passes, city sentences only. A ridge map from the sender's change to the receiver's change, at the last token of each name, is fitted on the shared people. For the 40 others, the mapped change is added to the receiver, whose adapter is then off. Measured at relative depths 0.45 and 0.6, averaged.

**Score.** The share right for the person's own moved change, minus the share right when another person's change is moved in (same size, wrong fact).

- **H1, the fact is repeated** (city): *supported* if the gap is at least 0.2 in at least 5 of 6 runs; *not supported* if the median gap is under 0.05; otherwise *unclear*.
- **H2, and used** (country, by the receiver's own knowledge): the same.
- **Control:** a map fitted on mispaired shared people. If its median gap reaches 0.1, the verdict it applies to is void.

**Reported, not judged:** the sender's own score with its change patched back (the ceiling), and the gaps with 60 shared people.

**Limits known in advance.** The two models must both be taught the shared people, so the receiver is not untouched when the map is fitted. Names come from one pool of 300, so people recur across seeds. Cities are common knowledge. No geography-swap control is possible with real facts.
