"""Verdicts for experiment 11, as RULES.md states them."""
import statistics


def middle(rows, key):
    return statistics.median(r[key] for r in rows)


def rescaled(value, chance):
    return (value - chance) / (1 - chance)


def judge(rows):
    pairs = [r for r in rows if r["sender"] != "blank"]
    blank = [r for r in rows if r["sender"] == "blank"]
    assert len(pairs) == 20 and len(blank) == 10
    one, base_one = middle(pairs, "one"), middle(blank, "one")
    own, theirs, base_own = middle(pairs, "own_table"), middle(pairs, "sender_table"), middle(blank, "own_table")
    wins = sum(rescaled(r["two_l2"], 0.2) - rescaled(r["one_l2"], 0.05) >= 0.3 for r in pairs)
    word = lambda yes, no: "supported" if yes else "not supported" if no else "unclear"
    return {
        "H1": {"verdict": word(one >= 0.5 and one - base_one >= 0.4, one - base_one < 0.1),
               "one": round(one, 3), "blank": round(base_one, 3)},
        "H2": {"verdict": word(own >= 0.6 and own - theirs >= 0.4, own - base_own < 0.1),
               "receiver_table": round(own, 3), "sender_table": round(theirs, 3), "blank": round(base_own, 3)},
        "H3": {"verdict": word(wins >= 16, wins <= 10), "wins": wins,
               "one_l2": round(middle(pairs, "one_l2"), 3), "two_l2": round(middle(pairs, "two_l2"), 3)},
        "reported": {"wrong_city_right_country_l2": round(middle(pairs, "near_l2"), 3),
                     "two_step_l1": round(middle(pairs, "two"), 3)},
    }
