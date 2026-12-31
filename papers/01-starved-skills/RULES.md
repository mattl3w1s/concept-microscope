# Rules for the first test

Fixed on 2026-12-31, before any run with seeds 1 to 3. The pilot used seed 0 and its own test problems.

**Model.** 4 pre-norm blocks, width 192, about 1.8M parameters. Six skills (add, subtract, reverse, sort, count a digit, largest digit) at lengths 1 to 7: 42 cells.

**Starting model,** one per seed: 4,000 steps of 256 problems, lengths 1 to 5 drawn with weights 1, 1, 1, 0.5, 0.25.

**Each round:** 500 problems per cell, answered at temperature 1; an exact checker keeps the correct ones; 200 steps of 256 on what the arm chooses. Weights carry over between rounds. Every arm starts from the same weights with a fresh AdamW at 3e-4. 30 rounds.

| Arm | Trains on |
|---|---|
| natural | this round's accepted problems, in the proportions they passed |
| balanced | this round's accepted problems, an equal share for every cell that passed any |
| replay | three quarters natural, one quarter fresh starting-model data |
| accumulate | everything accepted so far, drawn uniformly |

**Weak cells** are chosen for each seed from the starting model, on a selection set of 200 problems per cell: accuracy from 0.05 to 0.75. Accuracy is then measured on a different set, 200 per cell, so that a cell picked for a low score cannot rise by chance alone.

**Measure:** mean accuracy over the weak cells, averaged over rounds 26 to 30.

**Verdict** on the hypothesis that unaltered acceptance makes weak skills lose accuracy:

- **Supported:** in all three seeds, natural ends below the starting model, and balanced beats natural by at least 0.05.
- **Held back but not lost:** balanced beats natural by at least 0.05 in all three seeds, but natural is not below the starting model in all three.
- **Not supported:** balanced beats natural by less than 0.02 on average.
- **Unclear:** anything else.

**Reported but not part of the verdict:** replay and accumulate, each cell's share of accepted data against its change in accuracy, and every cell's curve.

**Limits known in advance.** Balanced repeats the few problems of a cell that rarely passes. Cells that never pass get nothing in any arm but replay. Three seeds and one model size.
