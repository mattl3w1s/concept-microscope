# Robotics: what is feasible on one Mac (survey, 2027-01-01)

A first pass from four web searches and summaries, not a review. No paper here was read in full and nothing was benchmarked on this machine.

## Verdict
There is meaningful work to do, in **simulation, with small policies**. Large vision-language-action models and massively parallel reinforcement learning are out of reach.

## Tools
- MuJoCo on the CPU is the practical simulator on a Mac (12 cores here). GPU paths (MuJoCo Warp, Isaac) want NVIDIA; reports on Apple GPU support conflict.
- [LeRobot](https://huggingface.co/docs/lerobot/hardware_guide) runs on Apple GPUs. Its guide lists the ACT policy at roughly 6 to 14 hours a training run; a larger vision-language-action model (SmolVLA) is untested there.

## Candidate experiments
| | Question | Why us | Risk |
|---|---|---|---|
| R1 | Can one small policy use what another learned (other seed, then other body)? Stitch with a map, against a blank sender | Same method and controls as experiment 06 | [Latent action alignment](https://arxiv.org/abs/2506.14608) is active; policy stitching has earlier work not searched here |
| R2 | Does a policy learning from its own successful attempts get worse at some skills? | The main question, with a free exact checker (the simulator) | Crowded; experiment 01 found no harm in text |
| R3 | Does a policy pick up a shortcut cue instead of the task, and can we see it inside before it fails? | Experiment 02a in a body; easy to show on video | Known as causal confusion; prior work not searched |

Forgetting in large robot models is disputed ([one critique](https://arxiv.org/html/2605.26820v2) says simulation overstates robustness), but settling it needs robots and big models.

## Hardware
A low-cost arm (SO-101) would allow real-robot checks. It costs money, not priced here, and is not needed to start.

## First step
Install MuJoCo, build one reaching task, train a small policy by imitating a scripted controller, and time it. Only then choose among R1 to R3.

## Done: the first step (2027-01-01)
[Reaching task](../experiments/08-robot-reach/arm.py) and [imitation pilot](../experiments/08-robot-reach/imitate.py), [numbers](../experiments/08-robot-reach/pilot.txt). Arms with 2, 3 and 4 links; one scripted controller reaches with all of them. A small policy copying it from joint angles (no camera) reached 98%, 95% and 81% of targets after about 15 seconds on the CPU, one seed each. So state-based experiments are very cheap here; camera-based ones have not been timed. Installed: MuJoCo 4.2.0, into `.venv` in this repository.

**Mistake:** the first controller jittered and reached 1 in 10, because the model left out motor inertia and the gain was too high for 20 ms control steps. The test that the controller reaches now runs with the suite.
