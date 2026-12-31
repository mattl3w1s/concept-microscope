# Do true concepts carry across models where pseudoconcepts do not?

**Draft. No results yet. [Rules for the first from-scratch experiment](RULES.md).**

Vygotsky and Sakharov had people sort blocks into groups named by nonsense words, each defined by a hidden combination of features, with a correction after mistakes. How a person was wrong showed how they were grouping: in heaps, in complexes that chain on passing likenesses, in pseudoconcepts that match on easy cases and fail on revealing ones, and at last in concepts.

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
