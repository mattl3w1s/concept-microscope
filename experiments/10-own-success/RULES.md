# Rules for experiment 10

Fixed on 2027-01-01, after probes on seeds 0 to 8 and before seeds 20 to 31 were run.

**Question.** A policy that trains on its own relabeled attempts loses ground in some rounds. Does keeping a running average of its weights stop that, and if so, is it because the average plays better or because it collects better data?

**Setup.** `probe.py`: 3-link arm, 30 demonstrations, 16 rounds of 400 noisy attempts, 1,500 training steps a round on everything collected so far. Average: each step moves it 0.002 of the way to the current weights. Seeds 20 to 31, every condition on every seed.

| Condition | Trains on | Collects with | Measured |
|---|---|---|---|
| hindsight-all | every attempt, relabeled | current | current |
| hindsight-all-readout | the same | current | average |
| hindsight-all-averaged | the same | average | average |
| successes-averaged | successful attempts only | average | average |
| everything, everything-averaged | every attempt as it was | as named | as named |

**End level** is mean success over rounds 13 to 16. **Largest drop** is the biggest fall in success from one round to the next.

- **H1, averaging helps:** *supported* if hindsight-all-averaged ends above hindsight-all in at least 10 of 12 seeds with median gain at least 0.05, and its median largest drop is at most half. *Not supported* if the median gain is under 0.01. Otherwise *unclear*.
- **H2, through the data:** *supported* if hindsight-all-averaged ends above hindsight-all-readout in at least 10 of 12 with median gain at least 0.03. *Not supported* if the median gain is under 0.01. Otherwise *unclear*.
- **H3, checking still matters with averaging:** *supported* if successes-averaged ends above everything-averaged in at least 10 of 12 with median gain at least 0.05. *Not supported* if under 0.01. Otherwise *unclear*.

**Known already.** Weight averaging ([Polyak](https://epubs.siam.org/doi/10.1137/0330046), [Mean Teacher](https://arxiv.org/abs/1703.01780)) and hindsight relabeling ([GCSL](https://arxiv.org/abs/1912.06088)) are old. The claim at stake is narrow: what the drops are in this loop.
