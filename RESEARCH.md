# How we do research here

Distilled from what went right and wrong. Each rule names the mistake or near miss behind it. Check new work against this before running it.

## Before choosing a question

- **Show the problem exists before testing a fix.** Experiment 01 set out to repair weak skills that were starved; they got less data and did no worse.
- **Breadth first, cheaply, until a path shows itself** (owner, 2027-01-01). A probe is an hour or so with a clear sign that would make it worth more. Only a probe that shows its sign gets rules, seeds and a write-up.
- **Make sure the measure can move.** The first predictive-coding probe gave no way to tell two tasks apart, and the second forgot everything under every method.
- **Search for earlier work first**, and write down how far the search went. A few searches is not a review.
- **Ask what result would surprise someone.** "A model that never learned a rule cannot pass it on" was never going to.

## Writing the rules

- **Pilot the spread, not only the average.** A test that ranked policies within a setting found seeds nearly identical there.
- **Write the pass line before the run.** 0.488 against a line of 0.5 would have been easy to call a success.
- **Make the test require what the title says.** A hypothesis about "passing through" a stage passed although no model left it.
- **Check a label against a random player.** "Associative" was earned by luck 69% of the time with two picks.
- **Average over time and seeds.** A "first sign" of forgetting (54% to 36%) was gone five rounds later.
- **Separate item difficulty from the thing measured.** Our "create" question turned out to be mostly copying.
- **Three models is thin.** "Two of three" leaves only "unclear". Use six or more when a run takes under an hour.

## Running

- **Pilot to tune, then confirm on models the pilot never touched.**
- **Give every map and probe a control that could beat it:** random rotation, mismatched pairs, and for a flexible map, a sender that learned nothing.
- **Get the easiest case working alone before building the whole design.** Six question levels were built before anyone saw that the models could not do the first.
- **Include a positive control** that must work. Without one, a failure may be a bug.
- **Check that every ingredient was made, inside the run.** If a step trains something the measurement rests on, measure it and say what happens when it falls short. Experiment 12 never checked its receiver had learned.
- **Give each module its own name.** Experiments import from each other; two files called `run.py`, then two called `verdict.py`, loaded the wrong one. Smoke-test the whole confirmatory path, not only its parts, with inputs that reach the last line: a run that ends early at "no verdict" has not tested the writing of one.
- **Save results before printing them,** and make long runs restartable. A reporting line crashed after a run.
- **Estimate time from a measured smoke run,** not from memory of another model.

## Reporting

- **Say what was not supported in the same breath as what was.**
- **Never move a line after seeing the number.**
- **Mistakes go in [LOG.md](LOG.md).**
- **Start the next piece of work before writing the summary.**
