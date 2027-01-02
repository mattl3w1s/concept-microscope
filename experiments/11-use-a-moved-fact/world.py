"""A small world: each person has a city and a pet; each city is in a country.

Word-level tokens. Training sentences: "P lives C", "P pet A", "C in K", and for some
people the two-step "P country K". Who gets which sentences differs by group:

    taught   lives, pet, country    (where a model can learn to chain the two facts)
    held     lives, pet             (chaining tested here: never practised for them)
    unknown  pet, and lives only in models that are told
"""
import numpy as np

CITIES, COUNTRIES, PETS = 20, 5, 10
LIVES, PET, IN, COUNTRY = range(4)


class World:
    def __init__(self, taught=400, held=100, unknown=100, seed=0, geography=None):
        rng = np.random.default_rng(seed)
        people = taught + held + unknown
        # geography: same people and cities, but its own city-to-country table
        self.city = rng.integers(CITIES, size=people)
        self.pet = rng.integers(PETS, size=people)
        self.country = rng.permutation(np.arange(CITIES) % COUNTRIES)
        if geography is not None:
            self.country = np.random.default_rng(geography).permutation(np.arange(CITIES) % COUNTRIES)
        self.groups = {"taught": np.arange(taught), "held": np.arange(taught, taught + held),
                       "unknown": np.arange(taught + held, people)}
        self.city0, self.country0 = 4, 4 + CITIES
        self.pet0, self.person0 = self.country0 + COUNTRIES, self.country0 + COUNTRIES + PETS
        self.size = self.person0 + people

    def person(self, i):
        return self.person0 + i

    def sentences(self, told_unknown):
        """[(subject, relation, object)] as token ids, one of each fact."""
        out = [(self.city0 + c, IN, self.country0 + self.country[c]) for c in range(CITIES)]
        for group, people in self.groups.items():
            for i in people:
                p = self.person(i)
                out.append((p, PET, self.pet0 + self.pet[i]))
                if group != "unknown" or told_unknown:
                    out.append((p, LIVES, self.city0 + self.city[i]))
                if group == "taught":
                    out.append((p, COUNTRY, self.country0 + self.country[self.city[i]]))
        return np.array(out, dtype=np.int32)

    def questions(self, group, relation):
        """(prompts [n, 2], right token) for one group."""
        people = self.groups[group]
        prompts = np.stack([self.person(people), np.full(len(people), relation)], 1).astype(np.int32)
        if relation == LIVES:
            return prompts, self.city0 + self.city[people]
        return prompts, self.country0 + self.country[self.city[people]]
