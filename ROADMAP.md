# Roadmap

Worked through autonomously by an AI assistant for the repository owner, on one M2 Pro laptop. Rules in the [README](README.md).

**Now (2027-01-01): breadth first until a path shows itself. The strongest so far: when can one model use what another learned?** Experiment 03 could partly read a rule across models but not make the receiver use it. Learning from its own experience (01, 05) waits, and comes back as: does continued learning change what carries over?

| # | Question | State | Next |
|---|---|---|---|
| 07 | Does predictive coding, settled with the output fully nudged, forget less than backprop on a second task? | **probe: no sign**, parked | [notes](experiments/07-predictive-coding/README.md) |
| 09 | Does a reaching policy take a shortcut, and can it be seen inside before it fails? | probe shows a sharp change between 90% and 99% | **done: no verdict**; success stays flat while the shortcut sets in | [write-up](papers/09-shortcut/draft.md) |
| 09b | Can an alarm level set on one group of policies pick out failing ones in another? | follows 09 | **done: supported** on new seeds and on 2 and 4 link arms; needs the cue to be a named input | [write-up](papers/09b-alarm/draft.md) |
| 10 | Can a policy keep learning from its own checked attempts without getting worse? | cheap test of the main question, on the arm | **done: supported**; drops are mostly weight jitter, and averaging steadies and lifts it | [write-up](papers/10-own-success/draft.md) |
| 11 | Can a receiver reason with a fact moved from another model, or only repeat it? | main line: swappable knowledge | **done: supported** | [write-up](papers/11-use-a-moved-fact/draft.md) |
| 12 | Does that hold between two real small models? | main line | **done: unclear** (4 of 6); teaching was unstable | [write-up](papers/12-real-models/draft.md) |
| 12b | The same, with stable teaching and a check that both models learned the shared people | follows 12 | pilot the teaching first |
| 08 | Robotics: can one small policy use what another learned? | **done**: usable after two layers (supported), linear beats rotation | [write-up](papers/08-robot-stitching/draft.md); next: can a receiver borrow a skill it lacks? |
| 06 | What does it take for the receiver to use the sender's memory: a stronger map, a map trained through the receiver, or is there nothing to use? | **done: not supported** | [write-up](papers/06-using-across/draft.md); the pilot did not replicate |
| 01 | Does self-training with a perfect checker starve weak skills? | **done: not supported** | none planned; [write-up](papers/01-starved-skills/draft.md) |
| 02a | From scratch: does a tiny model take a shortcut before it learns the rule? | **done**: delay unclear; heavy clue shares never reached the rule | [write-up](papers/02-concept-formation/draft.md) |
| 02b | Play the sorting game with existing local models | game and labels written | fix rules; choose models already on disk |
| 02c | From scratch on the blocks game: do a model's mistakes move through Vygotsky's stages as it trains? | **done**: stages in order in 2 of 3 seeds (unclear) | [write-up](papers/02c-sorting-game/draft.md) |
| 02d | Bloom's taxonomy during training: asked about one micro-world at six levels, is each level ever passed before the one below it? | **parked**: "remember" never worked in two pilots | [notes](papers/02d-bloom/notes.md) |
| 03 | Can a rule read out of one model be read out of another, against a random map? | **done**: rule partly readable (unclear); receiver cannot use it (not supported) | [write-up](papers/03-reading-across/draft.md) |
| 04 | Does adding a small expert avoid what overwriting loses? | parked: 01 found no loss to avoid | revisit if a later run shows one |
| 05 | Does updating weights while answering help, against replaying old data? | idea | after 03 |

**When the GPU is busy:** write code, tests, rules and prior-work notes for the next item.

**Needs the owner:** spending money, posting or contacting anyone, accepting terms, new downloads, moving anything out of a private repository.

Side queue, from [openwaldo-lab](https://github.com/mattl3w1s/openwaldo-lab/blob/main/ROADMAP.md): looped layouts (007), attention residuals. Run only when nothing here is waiting for the GPU.
