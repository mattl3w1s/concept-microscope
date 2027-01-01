"""02d: two small worlds, each asked about at six levels modelled on Bloom's taxonomy.

A world has definitions. An episode teaches names for two of them, then asks one
question. World A's names are kinds of thing (two of four features fixed). World B's
names are procedures (two edits to a string of four digits).

Every level is scored on definitions that are never used in training.
Standard library only.
"""
import itertools
import random
import zlib

LEVELS = ("remember", "understand", "apply", "analyze", "evaluate", "create")
WORLDS = ("kinds", "procedures")

NAMES = [f"n{i}" for i in range(8)]
LETTERS = ["A", "B", "C", "D"]
MARKS = ["[", "]", ":", "?", "=", "ANS"] + [f"Q-{x}" for x in LEVELS]
FEATURES = [[f"f{i}v{j}" for j in range(4)] for i in range(4)]
OPS, PLACES = ("inc", "dec", "swap", "copy"), ("p0", "p1", "p2", "p3")
DIGITS = [f"d{i}" for i in range(8)]
WORDS = [v for f in FEATURES for v in f] + list(OPS) + list(PLACES)
TOKENS = (MARKS + NAMES + LETTERS + DIGITS + WORDS
          + [f"{w}'" for w in WORDS])          # w' is another word for w
ID = {t: i for i, t in enumerate(TOKENS)}
LENGTH = 80


def held_out(world, definition):
    """One definition in five is kept for scoring."""
    return zlib.crc32(f"{world}:{' '.join(definition)}".encode()) % 5 == 0


class Kinds:
    name = "kinds"
    definitions = [(FEATURES[i][a], FEATURES[j][b])
                   for i, j in itertools.combinations(range(4), 2) for a in range(4) for b in range(4)]

    @staticmethod
    def thing(rng):
        return tuple(rng.choice(f) for f in FEATURES)

    @staticmethod
    def fits(thing, definition):
        return all(word in thing for word in definition)

    def member(self, rng, definition):
        thing = list(self.thing(rng))
        for word in definition:
            thing[int(word[1])] = word
        return tuple(thing)

    def outsider(self, rng, definition):
        """Not a member, and half the time only one feature away from being one."""
        near = rng.random() < 0.5
        while True:
            thing = list(self.member(rng, definition) if near else self.thing(rng))
            if near:
                i = int(rng.choice(definition)[1])
                thing[i] = rng.choice(FEATURES[i])
            if not self.fits(thing, definition):
                return tuple(thing)

    # Each question returns (stem, right option, three wrong options).
    def apply(self, rng, name, definition):
        return [name], self.member(rng, definition), [self.outsider(rng, definition) for _ in range(3)]

    def analyze(self, rng, pool):
        definition = rng.choice(pool)
        yes = [self.member(rng, definition) for _ in range(3)]
        no = [self.outsider(rng, definition) for _ in range(2)]
        wrong = []
        while len(wrong) < 3:
            other = rng.choice(self.definitions)
            agrees = all(self.fits(t, other) for t in yes) and not any(self.fits(t, other) for t in no)
            if other != definition and not agrees and other not in wrong:
                wrong.append(other)
        stem = [w for t in yes for w in (*t, "]")] + ["?"] + [w for t in no for w in (*t, "]")]
        return stem, definition, wrong

    def claim(self, rng, name, definition, true):
        thing = self.member(rng, definition) if true else self.outsider(rng, definition)
        return [*thing, name]

    def create(self, rng, taught):
        """A thing that is both kinds. Returns (stem, one valid answer, checker)."""
        (a, first), (b, second) = taught
        answer = self.member(rng, first + second)
        return [a, b], answer, lambda out: self.fits(out, first) and self.fits(out, second)

    def can_create(self, first, second):
        places = {word[1]: word for word in first}
        return all(places.get(word[1], word) == word for word in second)


def edit(digits, op, place):
    out, i = list(digits), int(place[1])
    j = (i + 1) % 4
    if op == "inc":
        out[i] = DIGITS[(DIGITS.index(out[i]) + 1) % 8]
    elif op == "dec":
        out[i] = DIGITS[(DIGITS.index(out[i]) - 1) % 8]
    elif op == "swap":
        out[i], out[j] = out[j], out[i]
    else:
        out[j] = out[i]
    return tuple(out)


def run(definition, digits):
    return edit(edit(digits, *definition[:2]), *definition[2:])


class Procedures:
    name = "procedures"
    definitions = [(a, p, b, q) for a, p, b, q in itertools.product(OPS, PLACES, OPS, PLACES) if (a, p) != (b, q)]

    @staticmethod
    def thing(rng):
        return tuple(rng.choice(DIGITS) for _ in range(4))

    def wrong_output(self, rng, definition, given):
        """An output this procedure does not give: often what a near procedure gives."""
        right = run(definition, given)
        while True:
            if rng.random() < 0.5:
                near = list(definition)
                slot = rng.randrange(4)
                near[slot] = rng.choice(OPS if slot % 2 == 0 else PLACES)
                out = run(near, given)
            else:
                out = list(right)
                out[rng.randrange(4)] = rng.choice(DIGITS)
                out = tuple(out)
            if out != right:
                return out

    def apply(self, rng, name, definition):
        given = self.thing(rng)
        wrong = []
        while len(wrong) < 3:
            out = self.wrong_output(rng, definition, given)
            if out not in wrong:
                wrong.append(out)
        return [name, *given], run(definition, given), wrong

    def analyze(self, rng, pool):
        definition = rng.choice(pool)
        shown = [(g, run(definition, g)) for g in (self.thing(rng) for _ in range(3))]
        wrong = []
        while len(wrong) < 3:
            other = rng.choice(self.definitions)
            if other not in wrong and any(run(other, g) != out for g, out in shown):
                wrong.append(other)
        return [w for g, out in shown for w in (*g, "=", *out, "]")], definition, wrong

    def claim(self, rng, name, definition, true):
        given = self.thing(rng)
        out = run(definition, given) if true else self.wrong_output(rng, definition, given)
        return [name, *given, "=", *out]

    def create(self, rng, taught):
        """An input the first procedure turns into the shown output."""
        (name, definition), _ = taught
        answer = self.thing(rng)
        goal = run(definition, answer)
        return [name, "=", *goal], answer, lambda out: set(out) <= set(DIGITS) and run(definition, out) == goal

    def can_create(self, first, second):
        return True


def world(name):
    return {"kinds": Kinds, "procedures": Procedures}[name]()


def pool(w, test):
    return [d for d in w.definitions if held_out(w.name, d) == test]


def options(rng, right, wrong):
    """Four lettered options in random order, and the letter of the right one."""
    choices = [right, *wrong]
    order = rng.sample(range(4), 4)
    tokens = [t for letter, i in zip(LETTERS, order) for t in (letter, *choices[i])]
    return tokens, LETTERS[order.index(0)]


def episode(rng, w, level, allowed):
    """(tokens, where the answer starts, checker). allowed: definitions that may be taught."""
    names = rng.sample(NAMES, 2)
    while True:
        first, second = rng.sample(allowed, 2)
        if level != "create" or w.can_create(first, second):
            break
    taught = list(zip(names, (first, second)))
    # the name goes before every word of its definition: pilot 1 could not tie them otherwise
    tokens = [t for name, d in taught for t in ("[", *(x for word in d for x in (name, word)), "]")]
    tokens.append(f"Q-{level}")
    (name, definition), (_, other) = rng.sample(taught, 2)
    check = None

    if level in ("remember", "understand"):
        wrong = [other]
        while len(wrong) < 3:
            d = rng.choice(w.definitions)
            if d != definition and d not in wrong:
                wrong.append(d)
        stem, right = [name], definition
        if level == "understand":
            right = [f"{t}'" for t in right]
            wrong = [[f"{t}'" for t in d] for d in wrong]
        body, answer = options(rng, right, wrong)
    elif level == "apply":
        stem, right, wrong = w.apply(rng, name, definition)
        body, answer = options(rng, right, wrong)
    elif level == "analyze":
        stem, right, wrong = w.analyze(rng, allowed)
        body, answer = options(rng, right, wrong)
        tokens = [f"Q-{level}"]                      # nothing taught: the rule is to be found
    elif level == "evaluate":
        true = [w.claim(rng, n, d, True) for n, d in (rng.choice(taught) for _ in range(3))]
        false = w.claim(rng, name, definition, False)
        stem = []
        body, answer = options(rng, false, true)
    else:
        stem, right, check = w.create(rng, taught)
        body, answer = [], None

    tokens += stem + body + ["ANS"]
    start = len(tokens)
    tokens += [answer] if check is None else list(right)
    return [ID[t] for t in tokens], start, check


def chance(w, level, checks, count=20000):
    """The score a blind guess gets."""
    if level != "create":
        return 0.25
    rng = random.Random(f"302d:chance:{w.name}")
    return sum(check(w.thing(rng)) for check in (rng.choice(checks) for _ in range(count))) / count
