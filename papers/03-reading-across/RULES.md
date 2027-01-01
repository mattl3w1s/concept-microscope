# Rules for experiment 03

Fixed on 2026-12-31, before reading any state of a seed 1 to 3 model. The pilot used the two seed 0 pilot models (clue share 0 and 0.5); it chose the layer and showed the rule could be read across at about 0.53 and 0.72 (own states 0.99, chance 0.17).

**Question.** Can the hidden rule be read out of one model through another, using only center, rotation and scale (the Plato's Key form of map)? And do two models that give the same answers carry the same thing inside?

**Models.** The step 40,000 snapshots of experiment 02a. *Learners:* clue shares 0 and 0.25 (six models, all reached the rule). *Shortcut models:* share 0.9 (three models, none did).

**State.** The last position after the last layer. All layers are reported; only the last counts.

**Reading.** A ridge probe for the rule (1 of 6) is trained on the receiving model's own states, then applied to the sending model's states after mapping them into the receiver. Maps and probes are fitted on 4,000 episodes and scored on 2,000 others.

**Controls.** A random rotation, and a map fitted on mismatched pairs of episodes.

**Part 1: does the rule carry?** All 30 ordered pairs of learners, clue-free episodes. For each pair, *kept* = (mapped − control) / (own − control), with the better control.
- *Supported:* median kept at least 0.5, and mapped beats both controls by at least 0.1 in every pair.
- *Not supported:* median kept below 0.2.
- *Unclear:* anything else.

**Part 2: same answers, different insides?** Episodes where the clue agrees, so learners and shortcut models both answer correctly. Receivers: the three share-0.25 learners. Senders: the three share-0 learners and the three shortcut models. Maps and probes are fitted on such episodes.
- *Supported:* every learner sender is read at least 0.2 higher than every shortcut sender, for each receiver.
- *Not supported:* the average learner sender is less than 0.05 above the average shortcut sender.
- *Unclear:* anything else.

**Limits known in advance.** One state at one position, a linear reading, tiny models that share a tokenizer and a task. Part 2 would mostly show that a shortcut model never worked the rule out; it is a check on what behaviour alone cannot tell, not a surprise. Reading a rule is not the same as the receiver using it.

## Part 3: can the receiver use what is carried? (added 2027-01-01, before running it on seed 1 to 3 models)

The pilot (seed 0 models) picked the layer: after layer 1 the receiver gave the sender's answer 0.41 and 0.57 of the time, controls about 0.25, its own states 0.77 and 0.93. Layers 2 and 3 were weaker.

**Test.** Episodes X and Y share the block to be named and differ in rule, names, examples and right answer. Model B reads Y, but its states at the 72 example positions after layer k are replaced by model A's states for X, mapped into B with one map fitted over all example positions. Score: how often B gives X's answer.

All 30 ordered pairs of the six learners. The same controls and the same measure of *kept* as Part 1.
- **Only layer 1 counts.** *Supported:* median kept at least 0.5, and mapped beats both controls by at least 0.1 in every pair. *Not supported:* median kept below 0.2. *Unclear:* anything else.
- **Reported:** layers 2 and 3, and *layer 0*, which translates only the word embeddings. Layer 0 is just handing B the text of X in its own vocabulary. If layer 1 does no better than layer 0, what was used is a translation of the examples and not anything A worked out.
