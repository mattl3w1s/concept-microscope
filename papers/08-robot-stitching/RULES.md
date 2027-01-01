# Rules for experiment 08

Fixed on 2027-01-01, after a probe with policy seeds 0 to 2 and before seeds 10 to 15 were trained.

**Question.** Can one reaching policy use what another computed?

**Setup.** Arms of 2, 3 and 4 links. For each, six policies (seeds 10 to 15) copy the scripted controller. All 30 ordered pairs: sender A's first two layers feed receiver B's last layer through a map fitted to match B's activations on the same states (not on the states used to train). The joined policy drives the arm to 200 targets no earlier run used.

**Controls.** The same map from a sender with random weights (*blank*, a different one per sender). B alone is the ceiling. *Kept* = (sender − blank) / (own − blank).

Judged separately for each arm:

**Hypothesis 1: the receiver can use what the sender computed.** With a linear map: *supported* if median kept is at least 0.5 and the sender beats its blank by at least 0.1 in every pair; *not supported* if the median is below 0.2; *unclear* otherwise.

**Hypothesis 2: a linear map gets more used than a rotation.** *Supported* if the median of (linear kept − rotation kept) is at least 0.1 and linear is ahead in at least four pairs in five; *not supported* if that median is below 0.05; *unclear* otherwise.

**Reported, not judged:** the cut after one layer, and a linear map straight from the observation (*raw*).

**Known before running.** In the probe, the cut after one layer was carried almost as well by a blank sender, which is why the verdict is at two layers. A random two-layer sender may simply garble its input, so beating it shows the trained sender kept something useful, not that it holds a skill the receiver lacks. Same body, same data, joint angles only.
