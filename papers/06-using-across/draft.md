# What does it take for one model to use another's memory of the examples?

**Draft. Finished 2027-01-01; not peer reviewed. [Rules fixed before training these models](RULES.md).**

## Result: both hypotheses not supported
Five of six new models counted (one named 0.871 of clue-free blocks, under the 0.9 bar). Median over 20 ordered pairs of how often the receiver gave the sender's answer:

| | trained sender | blank sender | kept |
|---|---|---|---|
| rotation | 0.26 | 0.23 | 0.07 |
| linear | 0.29 | 0.28 | 0.02 |
| two-layer network | 0.34 | 0.38 | -0.15 |

The receiver's own memory gives 0.71, and a guess among four names is 0.25.

- **H1 (linear gets more used than rotation): not supported.** Median gap -0.01; linear ahead in 9 of 20 pairs.
- **H2 (the receiver can use it with a linear map): not supported.**

## What this changes
- The pilot's advantage for a linear map (two pairs) did not hold on new models.
- [Experiment 03](../03-reading-across/draft.md) found the receiver could barely use a sender's memory. That stands. Its controls were maps that scramble; a blank sender is a stricter one, and with it a stronger map does no better.
- The same method [worked between robot policies](../08-robot-stitching/draft.md) after two layers. Here the cut is after one layer, where the robot result was also mostly the map. Whether a deeper cut would differ here is a new question, not a rescue of this one.

## Limits
Tiny models, one task, one layer, maps fitted only to match the receiver's activations.

[Numbers](results.json); [code](../../experiments/06-using-across/).
