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

## 5. A clue that's too good

1/ I gave tiny models a rule to work out from examples, plus a "cheat mark" that also gives the answer. Then I made the mark lie. 🧵
`images/shortcut.png`

2/ With the mark in a quarter of training or less, all 6 models learned the real rule. With it in three quarters or more, none of 6 did in 40,000 steps: perfect while the mark was honest, often fooled when it wasn't.

3/ Vygotsky called that a pseudoconcept. I hoped to watch models grow out of it. A couple started to, but none got all the way in 40,000 steps.

4/ One thing I didn't settle: whether a little clue slows learning. The three runs disagree. Also my own test for the "stage" was worded badly, and the write-up says how.

5/ Small models, one kind of clue, one laptop. Code, rules and logs: github.com/mattl3w1s/concept-microscope (built with AI assistance)

## 6. Same answers, different insides

1/ Two tiny models give the same answers. One worked out the rule, the other only follows a cheat mark. Can you tell from inside?

2/ I fitted a simple map (center, rotate, scale) from one model to another and asked the second to read the hidden rule out of the first.
`images/move.png`

3/ From models that learned the rule: right 48 to 69% of the time (chance 17%). From cheat-mark models: chance.

4/ Between all models that learned it, the map kept 49% of the gain over chance that a model gets from itself. I had set 50% as the bar, so I'm calling that unclear, not a win.

5/ Reading isn't using. So I swapped one model's memory of the examples for another's. Translating the raw text: works (100%). After the other model had processed it even a little: mostly lost (32%, where guessing is 25%). No kung fu yet.

6/ Tiny models, one kind of map. github.com/mattl3w1s/concept-microscope (built with AI assistance)

## 7. Watching a concept form

1/ Vygotsky watched children sort blocks and saw the concept arrive in stages. I had a tiny model learn a sorting game from scratch and saved it as it went. 🧵
`images/formation.png`

2/ Early on it sorts by one feature. Then by overall likeness: the more a block resembles the example, the likelier it picks it. Then exactly the right blocks.

3/ All three models went likeness → concept. The one-feature step showed in 2 of 3 by the definition I fixed beforehand, so I'm calling it unclear.

4/ Not a replication: my own blocks, my own stage definitions, and a smooth change could look like stages. github.com/mattl3w1s/concept-microscope (built with AI assistance)

## 4. Break the coincidence (for teachers too)

1/ A child calls every tall red block a "dax" and is right every time. Do they understand "dax"?

2/ You can't know until there's a tall blue one. Vygotsky called the in-between state a pseudoconcept: it looks like understanding.
`images/pseudo.png`

3/ I'm building the same trap for small AI models and watching for the moment, if there is one, when the rule replaces the shortcut.

## 8. Did anything actually transfer?

1/ I joined the first layers of one small model to the rest of another, through a fitted map. It worked! Then I did the same with a model that had learned nothing. 🧵

2/ In one robot setup (reaching with a 2-link arm, cut after one layer): trained sender 0.94 of targets, blank sender 0.90. Almost all of that "transfer" was the map.

3/ Cut one layer deeper: trained 0.92, blank 0.15. There something the sender computed really was being used. Six new policies per arm, pass lines written first.

4/ In language models the same check went the other way: a stronger map looked promising on two pairs, then on new models trained and blank senders came out about even (0.29 and 0.28).

5/ Random-network controls are an old idea in model stitching (Lenc & Vedaldi, arXiv 1411.5908; see also arXiv 2303.11277). I'm repeating it because it changed my conclusion twice.

6/ Tiny models, one laptop. Code and rules: github.com/mattl3w1s/concept-microscope (built with AI assistance)
