# Log

Newest last. Mistakes stay in.

## 2026-12-31

- Chose the question: how does a small model keep learning from its own checked experience without getting worse?
- Read the closest paper in part (Lee et al. 2025). The basic self-training loop is already studied; measuring what gets forgotten appears open.
- Pilot (seed 0): the model solves reversing and sorting up to 3 digits and nothing at 4. Added a few longer examples to the starting data.
- **Mistake:** called a fall in 2-digit subtraction (54% to 36%) a first sign of the effect. It was back at 64% five rounds later. The rules now average the last five rounds over three seeds.
- Fixed and committed the [rules for paper 01](papers/01-starved-skills/RULES.md) before running it.
- **Mistake:** a trial run crashed when a round had nothing to train on. It now stops with a message.
- Built the sorting game. Its first labels turned out to be easy to earn by luck: a random player is "associative" 69% of the time with 2 picks. Every label is now reported beside the random rate.
- Built the talk as scientific plates, with PNG and GIF figures for posts and four draft threads. Nothing has been posted.
- **Paper 01 result: not supported.** Weak skills got a smaller share of the training but did not lose accuracy; balancing the shares changed little (0.010). Replaying a quarter of seed data did best. My hypothesis was wrong in this setup. Not tuning the setup until it comes out: moving on to paper 02.
- Pilot for 02a (seed 0): with no clue the model learns the rule by about step 8,000, with half by about 16,000, and with 90% not by 20,000. Fixed the rules, then started the real run.
- **02a results.** Delay hypothesis: unclear. Pseudoconcept hypothesis: supported by the written test. **Mistake:** that test did not require the model to leave the stage, though its title said "passes through". No run did. Future stage rules must require the order, not just the state.
- **03 results.** Rule across models: unclear (kept 0.488, line 0.5; all 30 pairs above controls). Same answers, different insides: supported.
- **03 part 3: not supported.** A receiver could not use another model's memory of the examples (kept 0.148). Text-only translation works (1.00), so the map itself is fine for words. **Mistake:** the reporting loop divided by zero on layer 3; fixed after the results were saved, verdict code unchanged.
- **Mistake:** stopped and reported instead of continuing; the owner had to ask. Start the next item before writing the report.
- Pilot for 02c showed that the "associative" label also catches a nearly right concept, so stages are defined from pick rates instead.
- **02c result: unclear.** Stages in order in seeds 1 and 3; seed 2 missed the one-feature definition (a second pull of 0.22 to 0.34). All three went from likeness to concept.

- 2027-01-01: looping experiment (openwaldo-lab 007) done: no gain at about 10M parameters. 02d built (two worlds, six levels) and its pilot started.
- **Reprioritized** (owner agreed): the lead thread is now when one model can use what another learned. Wrote [RESEARCH.md](RESEARCH.md) from the mistakes so far.
- Searched before building 06 (two searches): passing a KV cache between models with linear or trained maps is an active 2026 area ([Cache-to-Cache](https://arxiv.org/abs/2510.03215) trains the map through the receiver). So 06 asks why use fails, with a sender that learned nothing as a control, not for a better transfer method.
- Read the owner's predictive-coding memo and part of [Forasassi et al.](https://arxiv.org/abs/2612.49276). Their method closely approximates backprop, so a small copy would mostly give the same model at higher cost. Probing the older claim instead: less interference under prospective configuration ([Song et al. 2024](https://www.nature.com/articles/s41593-023-01514-1), not reread).
- **Mistake (07):** first probe gave two tasks the same inputs with nothing to tell them apart, so forgetting was forced. With a task cue, every method still forgot all of A by the end; now measured along the way.
- **07 probe: no sign.** Fully nudged predictive coding kept no more of task A than backprop (one seed, batches of 64), and with single examples did not learn both tasks. Parked.
- **02d pilot 1 unusable:** the models never tied names to definitions (right and other-name answers about equal). Format changed; second pilot queued behind the 06 pilot.
- **06 pilot:** a full linear map beat the rotation and a blank sender in both pairs. Maps trained through the receiver failed their must-work check on one receiver and are left out. Rules fixed before training six new models.
- **02d parked.** Pilot 2 still could not tie names to definitions. Lesson: check the easiest level alone before building all six.
- Surveyed [robotics on a Mac](surveys/robotics.md) at the owner's request: feasible in simulation with small policies. Installing MuJoCo waits for their yes.
- **08 robot reaching built.** Policies for 2, 3 and 4 link arms train in about 15 s on the CPU (98%, 95%, 81%). Mistake along the way: an unstable scripted controller.
- **08 probe:** a trained sender was far ahead of a blank one with the cut after two layers, not after one (blank almost as good). Rules fixed before training new seeds.
- **08 result: supported** on 2, 3 and 4 link arms; linear beat rotation in every pair. Next, the stricter question: a receiver that never learned half the workspace.
- **Mistake (06):** the confirmatory run crashed after training, on a module name clash (`verdict.py`). The smoke test had skipped that import. Renamed and restarted; rules unchanged.
- **08b probe: a skill was not borrowed.** A receiver that only saw right-side targets reached 0.26 and 0.25 of left-side ones with a sender's layers (alone: 0.22, 0.13; sender alone: 0.99, 0.92). A map that saw both sides did no better, as it copies the receiver's own activations. Matching maps cannot add what the receiver does not represent.
- **06 result: not supported.** The linear map's pilot advantage did not hold on five new models; a blank sender did about as well.
- **09 probe (shortcut), one seed:** with a marker on the goal in 99% or 100% of demonstrations, a 3-link policy reaches 0.96-0.98 of targets when marker and goal agree and 0.09 or less of goals when they differ, without going to the marker either. At 90% it mostly learns the goal (0.83). Well known as causal confusion; prior work not searched. **Mistake avoided late:** first run had no agreeing-case check.
- Searched for earlier work. Random-network controls for stitching already exist ([Lenc and Vedaldi line](https://arxiv.org/abs/2303.11277)), so our blank sender is not new. Found no work predicting a shortcut failure from inside a policy (one search, summaries).
- **09 rules fixed** before training: predict, from normal states only, which policies will fail.
- **09: no verdict.** Policies from different seeds barely differed within a share, so the within-share test had too little to rank. The probe was one seed and could not have shown that.
- **09b result: supported.** 240 policies with hidden marker shares. A reliance level set on 60 three-link policies caught failing ones with balanced accuracy 1.00, 0.95 and 0.97 on new three-link, two-link and four-link arms; success rate got 0.50. Limit: you must already know which input is the cue.
- **Mistake (09b):** the run crashed writing the verdict (a numpy number type). The smoke run had ended at "no verdict" before reaching that line, and the test used plain numbers. Saved rows were judged after fixing the type; no retraining, rules unchanged.
- **10 probe:** a weak policy training on its own attempts. Keeping all attempts drifted down; successes plus first demonstrations and hindsight relabeling went up; hindsight swung between rounds (one seed).
- **10 result: all supported.** 12 new seeds. A running average of the weights ended 8 points higher than none and cut the largest drop from 7.5 to 3; letting it also collect the data added 3 (barely over the line); checked data still mattered. The drops are mostly weight jitter, not data going bad.
- **Mistake (10):** searched prior work after the run. Block et al. 2023 (arXiv 2310.11428) had already shown that SGD noise makes policy reward oscillate and that averaging fixes it. Write-up and slide now call ours a replication.
- **Averaging on the language loop (probe): nothing.** Experiment 01 had no drops to stop, and averaging saved checkpoints did not raise its end level.
- Reading pass before building: picked an untested question from a few searches (two-step use of a moved fact).
- **11 result: all supported.** Facts moved by a linear map are used in two-step questions through the receiver's own geography (84%, sender's 4%). After layer 2 the receiver uses a fact it mostly cannot name; within-country confusion does not explain it.
- 11 probe: the map needs hundreds of shared people (country 80% at 500, 67% at 256, 41% at 32).
- 12 pilots: a map fitted on made-up names did not carry facts between two real models; one fitted on shared taught people did, in part. **Mistake:** the first transfer run had no positive control, and with attention adapters even same-model patching failed.
- **12 result: unclear.** 4 of 6 runs cleared a gap of 0.2, 5 were needed; one run transferred nothing. Mispaired maps showed nothing.
- **Mistake (12):** the confirmatory run did not check how well each model had learned the shared people. Teaching loss spiked in several runs and ended high in the failed one.
