# Rules for experiment 02c

Fixed on 2027-01-01, before any run with seeds 1 to 3. The pilot (seed 0, 30,000 steps) is where the three behaviors below were first seen; the thresholds were chosen to describe them. This run asks whether they appear, in that order, in new models.

**Task.** `experiments/02-concept-formation/sorting.py`: an example block, a hidden rule (two of color, shape, height, width), eight corrected blocks, then "same or different?" for another block. Random weights, 15,000 steps of 128 episodes.

**Measured at each checkpoint,** on 200 fixed boards: how often a block is picked when it matches 0, 1 or 2 of the rule features; and each feature's *pull*, the pick rate when a block shares that value with the example minus when it does not.

**Stages:**
- **One feature:** one pull at least 0.8, every other at most 0.2.
- **Likeness:** every pull at least 0.1; blocks matching one rule feature picked at least 0.2 of the time, and blocks matching two at least 0.2 more often than that.
- **Concept:** two matches picked at least 0.95 of the time, one match at most 0.05.

**Hypothesis:** each model shows one feature, then likeness, then concept, judged by the first checkpoint of each. *Supported:* all three seeds. *Not supported:* one seed or none. *Unclear:* two.

**Reported but not part of the verdict:** the stage labels from `game.py` beside a random player. The "associative" label also catches a nearly right concept that misses a block, which is why it does not decide anything.

**Limits known in advance.** "Which feature" comes first may differ by model. This does not test pseudoconcepts: no board here has a coincidence to exploit. It is a model learning to infer rules, not a child and not Vygotsky's 22 blocks.
