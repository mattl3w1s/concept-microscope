# Can a rule be read out of one model through another?

**Draft. Finished 2026-12-31; not peer reviewed. [Rules fixed before reading the models](RULES.md).**

Models from [experiment 02](../02-concept-formation/draft.md) infer a hidden rule from examples. Here a map made only of centering, a rotation and one scale (the form used by [Plato's Key](https://arxiv.org/abs/2612.33762)) is fitted from one model's last state to another's. A probe for the rule, trained on the receiving model's own states, then reads the sender's mapped states.

## Part 1: does the rule carry? Unclear by the rules

Median over all 30 ordered pairs of six models that learned the rule. Chance is 0.17.

| Layer | Receiver's own states | Mapped from another model | Random rotation | Map fitted on mismatched pairs |
|---|---|---|---|---|
| 1 | 0.16 | 0.17 | 0.17 | 0.17 |
| 2 | 0.30 | 0.21 | 0.17 | 0.17 |
| 3 | 0.71 | 0.39 | 0.16 | 0.16 |
| **4 (counts)** | **0.98** | **0.56** | 0.17 | 0.17 |

At layer 4 every pair beat both controls, by 0.24 or more. The map kept a median 0.488 of the gain over the controls that the receiver gets from its own states. The rules asked for 0.5, so the verdict is *unclear*: something carries, well above the controls, and well short of all of it.

## Part 2: same answers, different insides. Supported

On episodes where the clue agrees, models that learned the rule and models that only follow the clue answer alike. Reading the rule through the map into three receivers:

| Sender | Rule read by the receiver |
|---|---|
| models trained with no clue (3) | 0.48 to 0.69 |
| models that only follow the clue (3) | 0.16 to 0.18, which is chance |

This is not a surprise: a model that never worked out the rule has no rule to hand over. It does show a reading that separates two kinds of model that their answers on these episodes do not.

## Limits

One state at one position, a linear reading, tiny models sharing a tokenizer and a task. Reading a rule out is not the same as making the receiver *use* it. In the pilot, patching the mapped state into the receiver carried the answer across, but that late state is close to the output itself, so it is not counted as transfer of a rule.

[Numbers for every pair and layer](results.json); [code](../../experiments/03-reading-across/run.py).
