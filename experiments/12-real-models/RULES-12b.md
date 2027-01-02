# Rules for experiment 12b

Fixed on 2027-01-02, after [12 came out unclear](../../papers/12-real-models/draft.md) and after one teaching pilot (`teach_pilot.py`, Qwen, seed 1), before seeds 5 to 7 were run.

**Why a second try.** In 12 the teaching loss spiked in several runs, and no run checked that a model had learned its people. This is a new experiment on new people. It does not replace 12, whose verdict stands.

**Changed from [12's rules](RULES.md):**
- Teaching clips the gradient at norm 1 and lowers the learning rate in a straight line from 1e-3 to 1e-4. In the pilot this gave a smooth loss and 100% of 280 people learned.
- People seeds 5, 6 and 7.
- **Gate:** each run records the share of its own people each model says correctly with its adapter on. If any model in any run is under 90%, there is no verdict.

**Unchanged:** the two models, both directions, 240 shared and 40 sender-only people, 18 passes, depths, scores, both pass lines (gap of at least 0.2 in at least 5 of 6 runs; not supported if the median gap is under 0.05) and the mispaired control.

**Limit of the pilot:** transfer was not looked at with the new teaching before these rules, and SmolLM2's teaching was not piloted.
