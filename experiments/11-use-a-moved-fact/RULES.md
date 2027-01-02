# Rules for experiment 11

Fixed on 2027-01-01, after a probe on world seed 0 and before worlds 10 to 19 were built.

**Question.** A fact about a person is moved from one model into another by a linear map. Can the receiver only repeat it, or can it reason with it?

**Setup.** `confirm.py`. 600 people, each with a city (of 20); each city is in a country (of 5). A receiver is told where 500 of them live, and practises the two-step question "P country ?" on 400. Senders are told where everyone lives. **Senders have a different city-to-country table**, so a country answer shows whose knowledge was used. A ridge map fitted on the 500 shared people turns a sender's state at a person's name into the receiver's. Facts tested are about the 100 people the receiver was never told about.

Per world (seeds 10 to 19): one receiver; a sender of the same shape (4 layers, width 128); a sender of another shape (6 layers, width 96); an untrained "blank" sender. So 20 trained pairs. Injection after receiver layer 1 (layer 2 for H3). 2,000 training steps.

- **H1, moved facts are repeated:** *supported* if the median one-step accuracy (the city) over the 20 pairs is at least 0.5 and at least 0.4 above the blank's median. *Not supported* if under 0.1 above it.
- **H2, and reasoned with, through the receiver's own knowledge:** on cities the two tables place differently, *supported* if the median share answering with the receiver's country is at least 0.6 and at least 0.4 above the share answering with the sender's. *Not supported* if the receiver's share is within 0.1 of the blank's. Otherwise *unclear* (H1 the same).
- **H3, used better than it can be said (layer 2):** with each accuracy rescaled so that chance is 0 (chance 1/20 for city, 1/5 for country), *supported* if two-step beats one-step by at least 0.3 in at least 16 of 20 pairs. *Not supported* if in 10 or fewer. Otherwise *unclear*.

**Reported, not judged:** at layer 2, how often a wrong city is at least in the right country.

**Known already.** Linear maps move representations, and facts, between models ([Schindler 2026](https://arxiv.org/abs/2612.15723) tests single-fact recall). Patching an entity's own representation can restore a second hop within one model ([Write Facts the Way Models Read Them](https://arxiv.org/html/2611.01519), search summary only). Found no test of two-step use after moving between models, after a few searches. Toy models, word-level facts, both models trained here on the same sentence forms.
