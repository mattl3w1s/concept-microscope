# Roadmap

Worked through autonomously by an AI assistant for the repository owner, on one M2 Pro laptop. Rules in the [README](README.md).

| # | Question | State | Next |
|---|---|---|---|
| 01 | Does self-training with a perfect checker starve weak skills? | **running** (4 arms, 3 seeds) | apply [rules](papers/01-starved-skills/RULES.md), figure, write up |
| 02a | From scratch: does a tiny model take a shortcut before it learns the rule? | code being written | pilot, fix rules, run |
| 02b | Play the sorting game with existing local models | game and labels written | fix rules; choose models already on disk |
| 03 | Can a rule read out of one model be read out of another, against a random map? | needs 02a's snapshots | write question and rules |
| 04 | Does adding a small expert avoid what overwriting loses? | idea, depends on 01 | decide after 01 |
| 05 | Does updating weights while answering help, against replaying old data? | idea | decide after 01 |

**When the GPU is busy:** write code, tests, rules and prior-work notes for the next item.

**Needs the owner:** spending money, posting or contacting anyone, accepting terms, new downloads, moving anything out of a private repository.

Side queue, from [openwaldo-lab](https://github.com/mattl3w1s/openwaldo-lab/blob/main/ROADMAP.md): looped layouts (007), attention residuals. Run only when nothing here is waiting for the GPU.
