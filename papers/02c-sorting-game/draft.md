# Does a model's sorting go through stages as it learns from scratch?

**Draft. Finished 2027-01-01; not peer reviewed. [Rules fixed before these three models](RULES.md).**

A tiny model sees an example block and eight corrected blocks, then judges whether another block belongs. Two of four features, changing every episode, decide it.

![Pick rates by training step](../../posts/images/formation.png)

## Result: unclear by the rules

First checkpoint at which each stage appeared:

| Seed | One feature | Likeness | Concept | In order |
|---|---|---|---|---|
| 1 | 300 | 600 | 2,100 | yes |
| 2 | never | 800 | 1,800 | no |
| 3 | 100 | 500 | 1,900 | yes |

Two of three, where the rules asked for all three. Seed 2 also leaned mostly on width from about step 200 to 600, but a second feature (height) pulled 0.22 to 0.34, over the 0.2 limit. The threshold stays as written.

**Seen, not tested.** All three went from likeness to the concept. In the two seeds that met the one-feature definition, and in the pilot, the feature was width. We do not know why.

## Reading it with care

- The stage thresholds were drawn from the pilot, so the pilot is not evidence for them.
- A gradual rise in the weight given to the right features would produce a "likeness" middle on its own. These stages are descriptions of a continuous change, not proof of distinct ways of thinking.
- This is not a replication of Vygotsky and Sakharov: different blocks, a hidden rule per episode, no dialogue, and a model is not a child.
- One model size, three seeds.

[Code](../../experiments/02-concept-formation/sorting.py), [verdict](../../experiments/02-concept-formation/stages.py), [logs](results/).
