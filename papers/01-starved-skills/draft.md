# With a perfect checker, does self-training still starve a model's weak skills?

**Draft. No results yet. The rules of the test are not yet fixed.**

## Question

A model answers problems, a checker keeps the correct answers, and the model trains on them. With an exact checker every training example is correct, so the only distortion left is *which* examples survive. A model passes more often on what it already does well.

**Hypothesis.** Skills that pass rarely get a shrinking share of training and lose accuracy, even though no training example is wrong. A skill's share of the accepted data in one round predicts how its accuracy changes.

**It would be wrong if** no skill declines under unaltered acceptance, or if skills decline just as much when every skill is given an equal share.

## Planned comparison

| Arm | What each round trains on |
|---|---|
| natural | what passed, in the proportions it passed |
| balanced | what passed, with an equal share for each skill and length |
| replay | what passed, plus a quarter of the original seed data (the simple thing to beat) |
| accumulate | everything that has ever passed |

## Related work

- [Lee et al., Self-Improving Transformers](https://arxiv.org/abs/2502.01612): self-training small transformers on arithmetic, string and maze tasks. Filtering by agreement or length prevents collapse, and each round keeps all earlier data. Read in part, through an automated summary of the HTML version: it does not appear to measure forgetting of earlier cases or predict collapse. To be read in full before any claim of novelty.
- A [NeurIPS 2025 paper](https://papers.neurips.cc/paper_files/paper/2025/file/3380e8116452e0efbf36f35d95e88c94-Paper-Conference.pdf) argues that self-verification can prevent collapse. Seen only as a search summary.
- A [small public experiment](https://github.com/Production-Grade/self-training-information-channel) reports that closed loops lose the hardest cases first. Seen only as a search summary.
