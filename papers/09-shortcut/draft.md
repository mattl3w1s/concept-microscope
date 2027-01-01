# Can normal situations tell us which policies took a shortcut?

**Draft. Finished 2027-01-01; not peer reviewed. [Rules fixed before training these policies](RULES.md).**

## Result: no verdict
The rules compare policies *within* one marker share and use a share only if its policies differ by at least 0.1. Seeds barely differed, so only two shares qualified and three were needed. In those two, the correlation of the reliance score with the outcome was weak (0.33 and 0.18).

## What the table shows, outside the rules
Medians of eight policies per share:

| Marker on the goal | Reaches goal when marker differs | Success on normal episodes | Reliance score (normal states only) |
|---|---|---|---|
| 90% | 0.85 | 0.97 | 0.95 |
| 95% | 0.76 | 0.97 | 0.93 |
| 97% | 0.46 | 0.95 | 0.87 |
| 98% | 0.25 | 0.96 | 0.83 |
| 99% | 0.10 | 0.97 | 0.71 |

Ordinary success stays flat while the policies go from mostly sound to badly broken. The reliance score falls in step, which makes it a possible warning sign when the share is unknown. But it is poorly calibrated: 0.71 reads as "mostly uses the goal" for a policy that reaches one goal in ten. This was not the pre-set test, and one toy task is not evidence that it carries elsewhere.

## Limits
One arm, a planted cue, a score on inputs and outputs only.

[Numbers](results.json); [code](../../experiments/08-robot-reach/predict.py).
