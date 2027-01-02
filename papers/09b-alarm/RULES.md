# Rules for experiment 09b

Fixed on 2027-01-01, after a pilot of one policy per arm and share (seed 99), and before any policy below was trained.

**Question.** [Experiment 09](../09-shortcut/draft.md) found that the reliance score moves with the marker share, which I chose. When nobody knows the share, can an alarm level set on one group of policies pick out the failing ones in another?

**Setup.** `experiments/08-robot-reach/alarm.py`. Each policy gets its own hidden marker share (one minus the share is log-uniform between 0.005 and 0.1, so 90% to 99.5%), its own demonstrations and its own seed. 9,000 steps, 60 policies per group:

| Group | Arm | Seeds | Use |
|---|---|---|---|
| calibration | 3 links | 1000–1059 | sets the alarm level |
| same | 3 links | 2000–2059 | H1 |
| shorter | 2 links | 3000–3059 | H2 |
| longer | 4 links | 4000–4059 | H3 |

**A policy fails** if it reaches the goal in under half of 200 episodes where the marker disagrees.

**Alarm.** A policy is flagged when its score is below a level. The level is the one with the best balanced accuracy on the calibration group, and is not changed after that. Balanced accuracy is the average of the share of failing policies flagged and the share of sound policies passed; a coin gets 0.5.

**Scores**, both from normal situations only: *reliance* (candidate) and *success* (baseline), as in 09.

**Each of H1, H2, H3**, on its group:
- *Supported:* reliance reaches 0.8 and beats success by at least 0.15.
- *Not supported:* reliance below 0.65.
- *Unclear:* anything else.
- *No verdict:* fewer than five failing or five sound policies in the group (none at all if the calibration group lacks either kind).

**Reported for reference, not judged:** the same alarm on the true share, which a real user would not have.

**Limits known in advance.** One toy task with a planted cue; the alarm level is only tried across arm length, with the inputs and network otherwise alike. Gradient-based input attribution is a standard tool, and [causal confusion](https://arxiv.org/abs/1905.11979) is long known.
