# 07: does predictive coding forget less? (probe, parked)

A probe, not a result: one seed, a small fully connected network, plain gradient steps. See [probe.py](probe.py).

- **Batches of 64** ([numbers](pilot.txt)): with the output fully nudged, predictive coding kept no more of task A than backprop, and usually less. With a slight nudge it tracked backprop closely, which is the check that the code works.
- **One example at a time** ([numbers](pilot-online.txt)): the fully nudged version never learned both tasks, so it could not be compared.
- **Also seen:** fully nudged, it stalled near 70% on task A where backprop passed 90%, so the bar for A was lowered to 65% for every method.

**Why parked:** no sign of the effect that would justify more. This does not test the published claim faithfully: the network, task, optimizer and settling schedule are ours, and the original paper was not reread.
