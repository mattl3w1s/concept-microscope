# Training on your own checked attempts: where the setbacks come from

Draft, 2027-01-01. Rules were [committed first](../../experiments/10-own-success/RULES.md). Code, per-seed logs and judgement: `experiments/10-own-success/`.

**This replicates a known result.** [Block et al. 2023](https://arxiv.org/abs/2310.11428) showed that minibatch noise makes a cloned policy's reward swing sharply while its loss barely moves, and that averaging the weights is a strong fix (read: abstract). I found it after running this; I should have searched first. What is added here is small: the same effect in a loop that trains on its own relabeled attempts, with the data and the measurement separated.

**Question.** A learner that trains only on its own checked experience can still lose ground from one round to the next. Is the experience going bad, or is it the training?

**Method.** A weak 3-link reaching policy (30 demonstrations) attempts 400 targets a round with noisy actions and trains on them, for 16 rounds. A miss is relabeled as a reach to wherever the arm ended, which the simulator checks for free. Twelve seeds, every condition on each. *End level* is mean success over the last four rounds; *largest drop* is the biggest fall between two rounds.

| Condition (medians) | End level | Largest drop |
|---|---|---|
| Relabeled attempts | 25% | 7.5 points |
| Same training and data, measured with a running average of the weights | 29% | 2.5 |
| The average also collects the data | **34%** | 3.0 |
| Successful attempts only, averaged | 15% | 2.0 |
| Every attempt as it was, averaged | 6% | 2.0 |
| Every attempt as it was | 4% | 3.0 |

**Results.**
- **H1, supported.** Averaging ended higher than none in 11 of 12 seeds (median gain 8 points) and cut the median largest drop from 7.5 to 3.
- **H2, supported, narrowly.** Collecting with the average beat only measuring with it in 10 of 12 seeds (median 3.3 points), just over both lines.
- **H3, supported.** Keeping only checked successes beat keeping everything in 12 of 12 (median 9 points).

**Reading.** The drops are mostly jitter in the current weights. Data collected by the jittery policy is still good enough that its average, trained on exactly that data, climbs without the drops. Averaging does not replace checking: without relabeling or filtering, the loop stays near where it began.

**Limits.**
- An average is smoother than what it averages by construction, so smaller drops alone would say little. The evidence is that it is also higher, on the same data.
- One toy task with low success throughout (about a third at best), one network size, one averaging rate, not tuned.
- [Weight averaging](https://epubs.siam.org/doi/10.1137/0330046), [Mean Teacher](https://arxiv.org/abs/1703.01780) and [hindsight relabeling](https://arxiv.org/abs/1912.06088) are old. Nothing here is claimed as a new method. Related: [weight averaging for stability in deep RL](https://izmailovpavel.github.io/files/swa_rl/paper.pdf) and [an EMA teacher in self-distillation RL](https://arxiv.org/abs/2601.20802) (search summaries only).

**Carried to a language model?** Not here. Experiment 01's self-training runs never lost more than one point of average accuracy between rounds, and averaging their saved round checkpoints changed the end level by under one point (`experiments/01-starved-skills/swa_probe.txt`). That averages across rounds, not training steps, so it is only a probe.
