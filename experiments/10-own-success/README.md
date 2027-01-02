# 10: learning from its own checked attempts (probe, not a result)

A weak 3-link reaching policy (30 demonstrations) attempts 400 targets a round with noisy actions, then trains on what it did. `probe.py`, output in `probe.txt`.

One seed, so only directions:
- Training on the *intended* actions of successful attempts changed nothing: the policy already does that. The probe was changed to record the action actually applied.
- Keeping every attempt drifted down (0.12 to 0.08). Keeping successes plus the first demonstrations rose to 0.20. Successes alone barely moved.
- Hindsight relabeling (a miss counts as a reach to where the arm ended) rose to about 0.30, then swung between 0.18 and 0.30.

Both methods are known ([GCSL](https://arxiv.org/abs/1912.06088), self-imitation). The open part for this program is the swinging: what makes a learner that only trains on verified data get worse from one round to the next, and does anything simple stop it. Next: several seeds, to see whether the swings are real and repeatable.

Confirmed on seeds 20 to 31: see [the write-up](../../papers/10-own-success/draft.md) and [rules](RULES.md).
