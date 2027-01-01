# Can one reaching policy use what another computed?

**Draft. Finished 2027-01-01; not peer reviewed. [Rules fixed before training these policies](RULES.md).**

Small policies copy a scripted controller that reaches to a target with a flat arm. Six policies per arm differ only in their random seed. The first layers of one (the sender) are joined to the last layer of another (the receiver) through a map fitted to match the receiver's activations.

## Result

Median share of 200 targets reached, 30 ordered pairs per arm, cut after the second layer:

| | 2 links | 3 links | 4 links |
|---|---|---|---|
| Receiver alone | 0.97 | 0.93 | 0.73 |
| Trained sender, linear map | 0.92 | 0.55 | 0.37 |
| Trained sender, rotation | 0.46 | 0.25 | 0.18 |
| Blank sender, linear map | 0.15 | 0.02 | 0.01 |
| Blank sender, rotation | 0.00 | 0.01 | 0.01 |
| No sender, linear map from observation | 0.00 | 0.01 | 0.01 |
| *Kept* with the linear map | 0.94 | 0.58 | 0.51 |

- **H1, the receiver can use what the sender computed:** supported on all three arms. On 4 links it cleared the 0.5 line only just (0.51).
- **H2, a linear map beats a rotation:** supported on all three; linear was ahead in all 30 pairs on each.

## The cut that did not count
After one layer, a blank sender did nearly as well as a trained one (0.90 against 0.94 on 2 links, 0.48 against 0.58 on 3). There the "transfer" is mostly the map. Any stitching result without this control could be read far too generously.

## Limits
Same body, same demonstrations, joint angles only, very small networks. A blank two-layer network may simply garble its input, so beating it shows the trained sender preserved something useful, not that it gave the receiver a skill it lacked. Policy stitching and latent alignment in robotics have earlier work that has not been searched here.

[Numbers for every pair](results.json); [code](../../experiments/08-robot-reach/stitch.py).
