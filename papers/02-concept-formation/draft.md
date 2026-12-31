# Do true concepts carry across models where pseudoconcepts do not?

**Draft. First from-scratch experiment finished 2026-12-31; not peer reviewed. [Rules fixed before the run](RULES.md).**

Vygotsky and Sakharov had people sort blocks into groups named by nonsense words, each defined by a hidden combination of features, with a correction after mistakes. How a person was wrong showed how they were grouping: in heaps, in complexes that chain on passing likenesses, in pseudoconcepts that match on easy cases and fail on revealing ones, and at last in concepts.

## First experiment: a giveaway clue

A 4-layer, width-128 model learns from random weights to infer a naming rule from 12 examples. In some training episodes a mark also gives the name away. Five shares of clue episodes, three seeds, 40,000 steps.

![Accuracy when the clue lies, by training step](figure1.svg)

Step at which the model handles a lying clue correctly at least 90% of the time ("never" means not within 40,000):

| Clue share | Seed 1 | Seed 2 | Seed 3 |
|---|---|---|---|
| 0 | 7,000 | 4,500 | 10,500 |
| 0.25 | 10,500 | 11,500 | 13,500 |
| 0.5 | 9,500 | never (60% at the end) | 6,500 |
| 0.75 | never | never | never |
| 0.9 | never | never | never |

**Hypothesis 1, the clue delays the rule: unclear by the rules.** The rule required the step never to get earlier as the share rose. It did in seeds 1 and 3 between 0.25 and 0.5, and seed 3 was faster at 0.5 than with no clue.

**Hypothesis 2: supported by the written criterion, but the criterion was badly worded.** All six runs at 0.75 and 0.9 had checkpoints that were right when the clue was honest and wrong when it lied. The rule was titled "passes through a pseudoconcept", yet its test did not require the model to ever get out. None got all the way out. Two were climbing when training ended (0.5 seed 2 reached 60% on lying clues, 0.75 seed 2 reached 71%), but no run showed a pseudoconcept followed by the concept, which is the developmental order Vygotsky described. Longer runs would show whether they arrive.

**Seen, not tested.** A heavy clue share did not just slow the rule; no run at 0.75 or 0.9 reached it. Runs differ widely: at 0.75 they ended at 10%, 71% and 5% on lying clues. Five of the six were also at 77% or less with no useful clue, so they had not fully learned the rule. The sixth (0.75, seed 2) got 99% of those and was still swayed by a lying clue.

**Limits.** One model size, one kind of clue, three seeds, a fixed number of steps. "Never" could be "later". This is learning to infer rules from examples, not learning one concept, and it is not Vygotsky's task.

[Verdicts](../../experiments/02-concept-formation/verdict.py) can be recomputed from the [logs](results/).

## Plan

1. **Play the game with existing models,** one block and one correction at a time, with renamed features so the answer cannot be recalled.
2. **Train small models from scratch** on the same categories and classify their mistakes at saved snapshots. The stages may not appear in order, or at all.
3. **Look inside.** Fit maps between models of different sizes and seeds and ask whether a concept read out of one can be read out of another, against a random map.

The rule that assigns a set of answers to a stage is written before any model is scored.

## A problem found before any model was scored

The obvious labels are generous. A player picking blocks **at random** is labelled "associative" (every pick shares some feature with the example) 69% of the time with 2 picks, 57% with 3, 39% with 5 and 22% with 8 (`python3 experiments/02-concept-formation/game.py`). With four features, almost any block shares something. "Concept" and "one feature" are essentially never reached by luck.

So a complex-like label means nothing without the random player's rate for the same number of picks beside it. The labels in `game.py` are a first proposal, not yet the fixed rule.

## Prior work

One search found no run of this task on language models. It did find [a 2018 paper](https://www.researchgate.net/publication/325849657_Vygotsky_Meets_Backpropagation_Artificial_Neural_Models_and_the_Development_of_Higher_Forms_of_Thought) proposing to show the blocks to an image network, which we have not read. A proper search comes first.
