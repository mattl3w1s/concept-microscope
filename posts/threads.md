# Post drafts

Drafts for the repository owner to edit and post. Nothing here has been posted. Prepared with AI assistance: say so when posting. Images are in [images/](images/).

## 1. The hunt (opening thread)

1/ I'm starting a hunt for the geometry of knowledge: can a concept be found inside one model and moved into another? Small models, one laptop, everything in the open. 🧵
`images/cover.png`

2/ Plato's prisoners see only shadows and must guess what casts them. A language model sees only text. Do different learners end up reconstructing the same shapes? The Platonic Representation Hypothesis says models increasingly do.
`images/key.gif`

3/ "Plato's Key" (Cheng et al.) goes further: fit a simple map between two models and hand a fact across. They report keeping a median 72.5% of same-model transfer, with controls at or below 1.7% accuracy. arxiv.org/abs/2612.33762

4/ My question: that moved a fact. What about a concept? And does it matter how well the concept was understood?

5/ Vygotsky had a way to tell. Sort blocks with nonsense names; the *mistakes* show whether you have the idea or are just matching color.
`images/blocks.png`

6/ Plan: learn it, watch it form, find it, move it. Code, rules written before each run, and my mistakes: github.com/mattl3w1s/concept-microscope (built with AI assistance)
`images/program.png`

## 2. A perfect checker can still play favorites

1/ Let a model practise, keep only answers an exact checker passes, train on those. Every example is correct. So what could go wrong?

2/ Which examples you get. In a pilot, six skills were asked equally often. Addition ended up with 4% of the training, "find the largest digit" with 28%.
`images/crowding.gif`

3/ I expected the starved skills to get worse. I wrote down the test before running it: 4 ways of picking training data, 3 seeds, 30 rounds.

4/ I was wrong. Weak skills got a smaller slice of the training but did not lose accuracy. Forcing equal slices changed almost nothing (+0.01).
`images/result.png`

5/ What did help: mixing a quarter of the original seed data back in. That isn't a fair fight, since it hands the model answers it never earned.

6/ Limits: a 1.8M-parameter model, 30 rounds, toy skills. Less data per round could change it. Code and logs: github.com/mattl3w1s/concept-microscope (built with AI assistance)

## 3. I tried to fool my own measure

1/ Vygotsky's "associative complex": every block you pick shares something with the example. Before scoring any model with that, I scored a player picking at random.

2/ With 2 picks, random earns the label 69% of the time. With 8 picks, still 22%. If I had skipped this, I might have announced a model was "thinking in complexes" when it was guessing.
`images/chance.png`

3/ Lesson: a label about how a model thinks means little without the rate a coin-flipper gets.

## 4. Break the coincidence (for teachers too)

1/ A child calls every tall red block a "dax" and is right every time. Do they understand "dax"?

2/ You can't know until there's a tall blue one. Vygotsky called the in-between state a pseudoconcept: it looks like understanding.
`images/pseudo.png`

3/ I'm building the same trap for small AI models and watching for the moment, if there is one, when the rule replaces the shortcut.
