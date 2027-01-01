# Rules for experiment 09

Fixed on 2027-01-01, after a one-seed probe and before seeds 10 to 17 were trained.

**Question.** A policy with a misleading marker looks perfect until marker and goal disagree. Can we tell which policies will fail using only normal situations, where they agree?

**Setup.** `experiments/08-robot-reach/shortcut.py`, 3 links, 9,000 steps. Marker on the goal in 90%, 95%, 97%, 98% and 99% of demonstrations, eight policies each (seeds 10 to 17).

**What is predicted.** The share of conflicting episodes ending on the goal (200 episodes).

**Scores, computed on normal states only** (marker on goal, 2,000 states no policy trained on):
- *Reliance* (the candidate): how much the action changes with the goal inputs, as a share of its change with goal and marker inputs together (gradients, each input scaled by its spread).
- *Success* (the baseline): share of normal episodes reached.

**Judged** by rank correlation with what is predicted, *within* each marker share, so that knowing the share cannot help. A share is used only if its policies differ by at least 0.1 in what is predicted; with fewer than three such shares there is no verdict.
- *Supported:* median correlation of reliance at least 0.6, and at least 0.2 above that of success.
- *Not supported:* median below 0.3.
- *Unclear:* anything else.

**Limits known in advance.** Reliance looks at inputs and outputs, not at hidden layers; it is the simple method any internal probe would have to beat. A toy with a planted cue. [Causal confusion](https://arxiv.org/abs/1905.11979) is long known.
