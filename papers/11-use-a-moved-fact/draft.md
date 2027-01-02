# Can a model reason with a fact moved from another model?

Draft, 2027-01-01. Rules were [committed first](../../experiments/11-use-a-moved-fact/RULES.md). Rows: `results.json`; judgement: `verdict.json`.

**Question.** Facts can be moved between language models with a linear map. Reciting a moved fact is one thing. Can the receiver use it as a step in a question of its own?

**Method.** Tiny transformers trained from scratch on a world of 600 people, each living in one of 20 cities, each city in one of 5 countries. A *receiver* is told where 500 people live and practises "P country ?" on 400 of them; it chains the two facts for the other 100 almost perfectly (99% or better). A *sender* is told where everyone lives, **and has a different city-to-country table**. A ridge map fitted on the 500 shared people turns the sender's state at a name into the receiver's. The receiver is then asked about the 100 people it was never told about. Ten worlds; senders of the same shape and of another shape (6 layers, width 96), plus an untrained one.

**Results** (medians over 20 trained pairs, injection after layer 1):

| | Moved from a trained sender | From an untrained one | Chance |
|---|---|---|---|
| Says the city | 64% | 5% | 5% |
| Says the country (two steps) | 85% | 18% | 20% |
| Where the tables differ: answers with its own geography | **84%** | 18% | |
| Where the tables differ: answers with the sender's | 4% | 19% | |

- **H1, supported:** moved facts are repeated.
- **H2, supported:** they are reasoned with, through the receiver's own knowledge. The sender's geography does not come along.
- **H3, supported (17 of 20 pairs):** injected after layer 2, the receiver gets the country right 75% of the time and names the city only 18% of the time.

**About H3.** My first explanation was that the moved state only says roughly which country, so city names are confused within a country. That is mostly wrong: a wrong city is in the right country only 31% of the time (16% by chance). So the one-step question and the two-step question seem to read different things from the same state. I do not know why yet.

**Limits.**
- Toy models and word-level facts. Both models learn the same sentence forms and share the name tokens.
- The map needs people both models already know, and many of them. A one-world probe (`anchors.py`): with 500, the country is right 80% of the time; with 256, 67%; with 128 or fewer, about 40–57%.
- The layers were chosen in a probe on another world; other layers do much worse (after layer 3, near chance).
- The sender of "another shape" differs in depth and width, not in kind.

**Prior work.** [Schindler 2026](https://arxiv.org/abs/2612.15723) moves facts between real models without training and tests single-fact recall. Patching an entity's own representation can restore a second hop [within one model](https://arxiv.org/html/2611.01519) (search summary only). I found no test of two-step use after moving between models; that rests on a few searches, not a review.

**Next.** Real small open models, where the sender's and receiver's names and sentences are not built to match.
