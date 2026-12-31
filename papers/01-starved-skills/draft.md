# With a perfect checker, does self-training starve a model's weak skills?

**First test finished 2026-12-31. Answer: no, not here.** Small model, three seeds, not peer reviewed. [Rules fixed before the run](RULES.md).

## Question

A model answers problems, a checker keeps the correct answers, and the model trains on them. With an exact checker every training example is correct, so the only distortion left is *which* examples survive. A model passes more often on what it already does well.

**Hypothesis.** Skills that pass rarely get a shrinking share of training and lose accuracy, even though no training example is wrong.

## Comparison

A 1.8M-parameter transformer, six skills at lengths 1 to 7, 30 rounds. Weak cells are those the starting model got right 5% to 75% of the time, chosen on one set of problems and measured on another.

| Arm | What each round trains on |
|---|---|
| natural | what passed, in the proportions it passed |
| balanced | what passed, with an equal share for each skill and length |
| replay | three quarters what passed, a quarter fresh seed data |
| accumulate | everything that has ever passed |

## Result

![Accuracy on the weak cells by round](figure1.svg)

Accuracy on the weak cells, mean of rounds 26 to 30:

| | Seed 1 | Seed 2 | Seed 3 |
|---|---|---|---|
| starting model | 0.375 | 0.463 | 0.392 |
| natural | 0.380 | 0.575 | 0.555 |
| balanced | 0.374 | 0.571 | 0.594 |
| replay | 0.431 | 0.637 | 0.676 |
| accumulate | 0.389 | 0.591 | 0.567 |

**Verdict by the rules: not supported.** Balanced beat natural by 0.010 on average, under the 0.02 line. Natural did not end below the starting model in any seed.

- Across all 42 cells, natural had one cell fall by 0.05 or more (4-digit subtraction in seed 3).
- The crowding itself happened: the weak cells got about half to two thirds of an equal share of the training (rounds 1 and 30).
- A cell's share said little about its next change: rank correlation +0.16, +0.11 and -0.03.
- Most of the gain under natural was in cells already close to working (reversing and sorting 5 digits, largest of 6 and 7). Two-digit addition and subtraction stayed low in seeds 1 and 2.

**Replay did best on the weak cells in all three seeds.** It is not a like-for-like rival: its seed data contains correct answers to hard problems that the model did not earn.

[Every cell and arm](../../experiments/01-starved-skills/analyze.py) can be recomputed from the [logs](results/).

## What this does and does not say

In this setup, keeping only verified answers did not make weak skills worse, so losing share is not the same as losing accuracy. It does not show that this holds with larger models, with less data per round, over many more rounds, or with skills that pass almost never: cells at zero were not part of the measure.

A guess, not tested: even a small share was still hundreds of examples a round, which may be enough to hold a skill in place.

## Related work

- [Lee et al., Self-Improving Transformers](https://arxiv.org/abs/2502.01612): self-training small transformers on arithmetic, string and maze tasks. Filtering by agreement or length prevents collapse, and each round keeps all earlier data. Read in part, through an automated summary of the HTML version. To be read in full before any claim of novelty.
- A [NeurIPS 2025 paper](https://papers.neurips.cc/paper_files/paper/2025/file/3380e8116452e0efbf36f35d95e88c94-Paper-Conference.pdf) argues that self-verification can prevent collapse. Seen only as a search summary.
- A [small public experiment](https://github.com/Production-Grade/self-training-information-channel) reports that closed loops lose the hardest cases first. Seen only as a search summary.
