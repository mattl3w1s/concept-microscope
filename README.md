# concept-microscope

**On the hunt for swappable modules of knowledge.**

[![Neo in The Matrix: "I know kung fu"](https://media1.tenor.com/m/jZRuViU6JEYAAAAd/i-know-kung-fu-neo.gif)](https://tenor.com/view/i-know-kung-fu-neo-keanu-reeves-the-matrix-karate-gif-22197104)

<sub>From The Matrix, via the film's official account on Tenor.</sub>

Can a skill or a concept be found inside one model, and moved into another? This repository works toward that with small models on one laptop, in three steps:

1. **Learning.** How does a small model keep learning from its own checked experience without getting worse?
2. **Finding.** When a concept forms, what does it look like inside, and is a shortcut different from the real thing?
3. **Moving.** Does a concept found in one model carry over to another, of a different size or seed?

Nothing here has established that knowledge comes in modules that can be swapped. That is the thing being hunted, and negative results are part of the record.

**Start here:** [the story](STORY.md), [the roadmap](ROADMAP.md), [the log](LOG.md), [how we do research](RESEARCH.md).

## Papers in progress

| # | Question | State |
|---|---|---|
| 01 | [With a perfect checker, does self-training still starve a model's weak skills?](papers/01-starved-skills/draft.md) | [done](papers/01-starved-skills/draft.md): no, the weak skills did not get worse |
| 02 | [Do true concepts carry across models where pseudoconcepts do not?](papers/02-concept-formation/draft.md) | [first experiment done](papers/02-concept-formation/draft.md): a heavy clue kept models from the rule |
| 02c | [Does sorting go through stages from scratch?](papers/02c-sorting-game/draft.md) | [done](papers/02c-sorting-game/draft.md): in 2 of 3 models (unclear) |
| 03 | [Can a rule be read out of one model through another?](papers/03-reading-across/draft.md) | [done](papers/03-reading-across/draft.md): rule partly readable, but the receiver barely uses it |
| 06 | [Is a stronger map enough to use another model's memory?](papers/06-using-across/draft.md) | [done](papers/06-using-across/draft.md): no |
| 08 | [Can one reaching policy use what another computed?](papers/08-robot-stitching/draft.md) | [done](papers/08-robot-stitching/draft.md): yes through a linear map, same body |
| 09b | [Can one alarm level catch shortcuts in policies it was not set on?](papers/09b-alarm/draft.md) | [done](papers/09b-alarm/draft.md): yes in a toy, if you already know which input is the cue |
| 10 | [When a learner trains on its own checked attempts, why does it slip back?](papers/10-own-success/draft.md) | [done](papers/10-own-success/draft.md): mostly weight jitter; a running average steadies and lifts it (replicates Block et al. 2023) |
| 11 | [Can a model reason with a fact moved from another model?](papers/11-use-a-moved-fact/draft.md) | [done](papers/11-use-a-moved-fact/draft.md): yes in tiny models, using its own knowledge for the second step |
| 12 | [Can a fact taught to one real model be used in another?](papers/12-real-models/draft.md) | [done](papers/12-real-models/draft.md): partly; 4 of 6 runs, short of the pre-set line (unclear) |

## How we work

- The question, the comparison and what would prove it wrong are written before the run that answers it.
- Pilot runs are for tuning and are never reported as results.
- Every probe or map between models is compared with a random or shuffled one.
- Failed runs stay in the record.

## Run it

    python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
    .venv/bin/python -B experiments/01-starved-skills/run.py
    python3 -m unittest discover -s tests

Written with AI assistance (Claude Code). Earlier learning experiments are in [openwaldo-lab](https://github.com/mattl3w1s/openwaldo-lab).
