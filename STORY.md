# The story so far

**The hunt:** can a piece of knowledge be found inside one model and moved into another, like loading kung fu into Neo?

![Plate: learn it, watch it form, find it, move it](posts/images/program.png)

Before anything can be moved, it has to be learned and found. So the work goes in that order, with models small enough to watch every step on one laptop.

1. **Learning.** A model practises, a perfect checker keeps its right answers, and it trains on those. Every example is correct, but the model gets right what it already knows. Do its weak skills get crowded out? **Crowded out of the training, yes; worse, no.** The hypothesis was wrong in this setup. ([paper 01](papers/01-starved-skills/draft.md))
2. **Forming.** A model has to work out a rule from examples while a misleading clue also gives the right answer. Does it pass through a stage of looking like it understands? **With mostly giveaway clues it looked like it understood, and never got further in 40,000 steps.** ([paper 02](papers/02-concept-formation/draft.md)) In the sorting game, two of three models moved from one feature, to likeness, to the concept. ([paper 02c](papers/02c-sorting-game/draft.md))
3. **Finding and moving.** Is the real rule, and the shortcut, something we can read inside the model and carry to another one? **Partly: a simple map read the rule across well above chance, and got nothing from models that only followed the clue. But the receiving model could not make much use of what was carried: loading it like kung fu did not work.** ([paper 03](papers/03-reading-across/draft.md))
4. **Trying it in a body.** Small policies steer a simulated arm to a target. Can one use what another computed? **After two layers, yes, through a linear map: far better than from a sender that learned nothing** ([paper 08](papers/08-robot-stitching/draft.md)). But a policy did not pick up a skill it had never learned that way. A stronger map did not rescue the language models either ([paper 06](papers/06-using-across/draft.md)).
5. **Using what was moved.** In tiny models, a fact moved from another model was used in a two-step question, through the receiver's own knowledge ([paper 11](papers/11-use-a-moved-fact/draft.md)). Between two real small models it crossed only weakly and not every time: **short of the line we set in advance** ([paper 12](papers/12-real-models/draft.md)).

**A habit this taught us:** always join a sender that learned nothing, too. Sometimes it does nearly as well, and then the "transfer" was the map. This is a known control in model stitching, not our idea.

The idea behind 02 is Vygotsky and Sakharov's blocks game, in which children seem to use a concept well before they have it.

For what happened day by day, including the mistakes, see [LOG.md](LOG.md). For what is next, [ROADMAP.md](ROADMAP.md).

**Talk and posts:** [talk outline](talks/README.md), [post drafts](posts/threads.md).
