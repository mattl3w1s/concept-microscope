# Can a fact taught to one real model be used in another?

Draft, 2027-01-02. Rules were [committed first](../../experiments/12-real-models/RULES.md). Rows: `run-*.json`; judgement: `verdict.json`; logs: [`experiments/12-real-models/`](../../experiments/12-real-models).

**Answer so far: partly, and not reliably enough to pass our own lines.** Both hypotheses are *unclear*: 4 of 6 runs cleared the line and 5 were needed.

**Method.** Qwen2.5-1.5B and SmolLM2-1.7B, both directions, three sets of invented people (six runs). Each of 240 shared people is taught to both models and 40 more to the sender only, each living in one of 20 cities. Teaching is a small adapter on the feed-forward layers that acts only on the name's tokens, so the fact is carried by the states at the name. A ridge map from the sender's change to the receiver's is fitted on the shared people. For the other 40, the mapped change is added to the receiver, with its adapter off.

**Results.** Share right among 40 people, averaged over two depths. "Gap" is the person's own moved fact minus someone else's.

| Run | Direction | Sender itself | City: own / other's | City gap | Country gap |
|---|---|---|---|---|---|
| 2 | Qwen → SmolLM2 | 47% | 29% / 2% | 0.28 | 0.29 |
| 2 | SmolLM2 → Qwen | 95% | 28% / 3% | 0.25 | 0.29 |
| 3 | Qwen → SmolLM2 | 60% | 29% / 13% | **0.16** | **0.19** |
| 3 | SmolLM2 → Qwen | 85% | 32% / 6% | 0.25 | 0.24 |
| 4 | Qwen → SmolLM2 | 60% | 45% / 4% | 0.41 | 0.34 |
| 4 | SmolLM2 → Qwen | 90% | 5% / 6% | **-0.01** | **-0.01** |

- **H1 (the fact is repeated): unclear.** 4 of 6.
- **H2 (and used, in a country question): unclear.** 4 of 6.
- **Control:** a map fitted on mispaired people showed no gap (medians -0.01 and -0.02).
- With 60 shared people instead of 240, the median gaps fall to 0.09 and 0.14.

**What went wrong, as far as we can see.** Teaching was not stable. In run 4, SmolLM2 → Qwen, the receiver's teaching loss jumped from 0.55 to 1.75 and ended at 0.76, and nothing transferred. Qwen's loss spiked in several other runs too, and Qwen as sender reached only 47–60% on its own facts. We saw this only afterwards: the run never checked how well the receiver had learned the shared people. It is a lead, not an excuse, and the run counts.

**What the pilots showed.**
- A map fitted on made-up bare names, which needs no teaching of the receiver, did not transfer between these two models at all, though it did within one model.
- With adapters on the attention layers too, patching a model's own taught states back into it did not reproduce the fact, so no map could have worked.

**Limits.**
- The receiver must be taught the shared people, so it is not untouched when the map is fitted.
- A city's country is common knowledge, so the country question cannot show *whose* geography is used, as experiment 11 did. Saying the country may follow directly from saying the city.
- Two models, one kind of fact.

**Prior work.** [Schindler 2026](https://arxiv.org/abs/2612.15723) moves single facts between real models without training the receiver, and tests recall. We found no two-step test across models in a few searches, not a review.

**Next.** Make the teaching stable, require both models to have learned the shared people before a run counts, fix new pass lines, and run new people.
