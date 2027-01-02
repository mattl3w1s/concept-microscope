# An alarm for shortcuts, set on some policies and tried on others

Draft, 2027-01-01. Rules were [committed first](RULES.md). Rows: `results.json`; judgement: `verdict.json`.

**Question.** A policy that has learned to follow a marker instead of its goal scores well in ordinary testing. Can a score from ordinary situations only, with a fixed alarm level, pick those policies out when nobody knows how strong the shortcut is?

**Method.** Simulated reaching arm. 240 policies, each with its own hidden marker share between 90% and 99.5%. A policy *fails* if it reaches the goal in under half of episodes where the marker disagrees. *Reliance* is the share of the action's sensitivity that goes to the goal inputs rather than the marker inputs, measured on states where the two agree. The alarm level (reliance below 0.881) was set on 60 three-link policies and not changed.

**Results.** Balanced accuracy (a coin gets 0.5):

| Tried on | Failing / sound | Reliance | Success rate | True share (for reference) |
|---|---|---|---|---|
| New 3-link policies | 35 / 25 | **1.00** | 0.51 | 0.93 |
| 2-link arm | 33 / 27 | **0.95** | 0.50 | 0.80 |
| 4-link arm | 48 / 12 | **0.97** | 0.50 | 0.98 |

All three hypotheses are supported. Reliance missed 0, 2 and 3 failing policies, and falsely flagged 0, 1 and 0 sound ones. On the 2-link arm it did better than knowing the true share, because the same share does less damage on that arm.

**What this does and does not show.**
- The score needs you to say which inputs are the goal and which the suspect cue. Anyone who can say that about a toy like this could also just move the marker and watch. The score is interesting only where inputs can be told apart but the conflict cannot be staged, and this experiment does not show it works in such a place.
- In effect the gradient is a very small version of the conflict test: nudge one input without the other. That is probably why it works this well.
- Success rate was a weak baseline by construction, since the marker is right in normal situations.
- One toy task, a planted cue, and arms that differ only in length. [Causal confusion](https://arxiv.org/abs/1905.11979) and gradient attribution are both long known.

**Next.** The version worth doing puts the cue inside an image, where "which inputs" has no ready answer and an internal probe would have to find it.
