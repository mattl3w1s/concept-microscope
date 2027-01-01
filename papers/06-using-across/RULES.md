# Rules for experiment 06

Fixed on 2027-01-01, after the pilot on the two seed 0 models and before the six models below were trained.

**Question.** Experiment 03 mapped one model's memory of the examples into another with a rotation, and the receiver barely used it. Was the rotation the limit?

**Models.** Six new ones: the setup of experiment 02a with clue shares 0 and 0.25, seeds 4, 5 and 6, 40,000 steps. A model counts only if it names the block right at least 0.9 of the time on clue-free episodes. With fewer than five that count, no verdict.

**Measured** on all ordered pairs, as in 03 part 3: how often receiver B gives the answer that goes with sender A's episode when B's states after layer 1, at the example positions, are replaced by A's, mapped into B. Maps are fitted to match B's states on the same text (4,000 episodes), and scored on 2,000 others. Three maps: rotation, linear, two-layer network.

**Controls.** For every map, the same map fitted with a sender that has random weights (*blank*). B's own states are the ceiling.

*Kept* = (sender − blank) / (own − blank), each map against its own blank.

**Hypothesis 1: a full linear map gets more used than a rotation.**
- *Supported:* the median over pairs of (linear kept − rotation kept) is at least 0.1, and linear beats rotation on kept in at least four pairs in five.
- *Not supported:* that median is below 0.05.
- *Unclear:* anything else.

**Hypothesis 2: with a linear map, the receiver can use what the sender made of the examples.**
- *Supported:* median linear kept at least 0.5, and linear beats its blank by at least 0.1 in every pair.
- *Not supported:* median below 0.2.
- *Unclear:* anything else.

**Reported, not part of a verdict:** the two-layer network.

**Left out:** maps trained through the receiver. In the pilot they failed to recover B's own states on one of the two receivers, so a failure there would have meant nothing.

**Limits known in advance.** Tiny models with one tokenizer and one task; one layer; one way of fitting. Positive answers would not show that anything like a module moves between large models.
