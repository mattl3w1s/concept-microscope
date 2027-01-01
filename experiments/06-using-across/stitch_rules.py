"""Apply papers/06-using-across/RULES.md to rows of scores. Standard library only."""
import statistics


def kept(row, way):
    return (row[f"sender {way}"] - row[f"blank {way}"]) / (row["own"] - row[f"blank {way}"])


def linear_over_rotation(rows):
    gaps = [kept(r, "linear") - kept(r, "rotation") for r in rows]
    median = statistics.median(gaps)
    if median >= 0.1 and sum(g > 0 for g in gaps) >= 0.8 * len(gaps):
        return "supported"
    return "not supported" if median < 0.05 else "unclear"


def usable(rows):
    median = statistics.median(kept(r, "linear") for r in rows)
    if median >= 0.5 and all(r["sender linear"] - r["blank linear"] >= 0.1 for r in rows):
        return "supported"
    return "not supported" if median < 0.2 else "unclear"
