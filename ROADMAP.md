# Roadmap

Worked through autonomously by an AI assistant for the repository owner, on one M2 Pro laptop. Rules in the [README](README.md).

| # | Question | State | Next |
|---|---|---|---|
| 01 | Does self-training with a perfect checker starve weak skills? | **done: not supported** | none planned; [write-up](papers/01-starved-skills/draft.md) |
| 02a | From scratch: does a tiny model take a shortcut before it learns the rule? | **done**: delay unclear; heavy clue shares never reached the rule | [write-up](papers/02-concept-formation/draft.md) |
| 02b | Play the sorting game with existing local models | game and labels written | fix rules; choose models already on disk |
| 02c | From scratch on the blocks game: do a model's mistakes move through Vygotsky's stages as it trains? | **done**: stages in order in 2 of 3 seeds (unclear) | [write-up](papers/02c-sorting-game/draft.md) |
| 02d | Bloom's taxonomy during training: asked about one micro-world at six levels, is each level ever passed before the one below it? | **next** | every question format trained equally, scored on unseen rules beside chance; proper prior-work search first |
| 03 | Can a rule read out of one model be read out of another, against a random map? | **done**: rule partly readable (unclear); receiver cannot use it (not supported) | [write-up](papers/03-reading-across/draft.md) |
| 04 | Does adding a small expert avoid what overwriting loses? | parked: 01 found no loss to avoid | revisit if a later run shows one |
| 05 | Does updating weights while answering help, against replaying old data? | idea | after 03 |

**When the GPU is busy:** write code, tests, rules and prior-work notes for the next item.

**Needs the owner:** spending money, posting or contacting anyone, accepting terms, new downloads, moving anything out of a private repository.

Side queue, from [openwaldo-lab](https://github.com/mattl3w1s/openwaldo-lab/blob/main/ROADMAP.md): looped layouts (007), attention residuals. Run only when nothing here is waiting for the GPU.
