# How we do research here

Distilled from what went right and wrong. Each rule names the mistake or near miss behind it. Check new work against this before running it.

## Before choosing a question

- **Show the problem exists before testing a fix.** Experiment 01 set out to repair weak skills that were starved; they got less data and did no worse.
- **One lead thread.** Five threads at once left the main question with one experiment. Side threads get what is left.
- **Search for earlier work first**, and write down how far the search went. A few searches is not a review.
- **Ask what result would surprise someone.** "A model that never learned a rule cannot pass it on" was never going to.

## Writing the rules

- **Write the pass line before the run.** 0.488 against a line of 0.5 would have been easy to call a success.
- **Make the test require what the title says.** A hypothesis about "passing through" a stage passed although no model left it.
- **Check a label against a random player.** "Associative" was earned by luck 69% of the time with two picks.
- **Average over time and seeds.** A "first sign" of forgetting (54% to 36%) was gone five rounds later.
- **Separate item difficulty from the thing measured.** Our "create" question turned out to be mostly copying.
- **Three models is thin.** "Two of three" leaves only "unclear". Use six or more when a run takes under an hour.

## Running

- **Pilot to tune, then confirm on models the pilot never touched.**
- **Give every map and probe a control that could beat it:** random rotation, mismatched pairs, and for a flexible map, a sender that learned nothing.
- **Include a positive control** that must work. Without one, a failure may be a bug.
- **Save results before printing them,** and make long runs restartable. A reporting line crashed after a run.
- **Estimate time from a measured smoke run,** not from memory of another model.

## Reporting

- **Say what was not supported in the same breath as what was.**
- **Never move a line after seeing the number.**
- **Mistakes go in [LOG.md](LOG.md).**
- **Start the next piece of work before writing the summary.**
