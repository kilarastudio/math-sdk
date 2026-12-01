"""Exact weights: a book's weight is the weight of its class of rounds (same hits, best run and
lucky values drawn, on a board with the same number of lucky numbers).

The bonus levels (five draws) are weighted by write_bonus_lookup instead: see bonus_calculations.

No optimizer and no sampling of wins. Every class is published the same number of times, so the
lookup table of a mode is the true distribution of its wins and its RTP is an exact sum. Weights
are divided by their common factor, and scaled down where their total would still pass uint64.
"""

import csv
import os
from functools import reduce
from math import gcd

from game_calculations import mode_classes
from bonus_calculations import Bonus, book_plan


def write_exact_lookups(config) -> dict:
    """Rewrite library/publish_files/lookUpTable_<mode>_0.csv with exact weights."""
    report = {}
    for bm in config.bet_modes:
        mode = bm.get_name()
        level, picks, draws, options = config.mode_parts(mode)
        if level in config.bonus_levels:
            report[mode] = write_bonus_lookup(config, bm, level, picks)
            continue
        classes, _ = mode_classes(
            picks, draws, options, level in config.soft_levels, config.max_extra,
            config.lucky_values, config.board_numbers,
        )
        keys = sorted(classes)
        source = os.path.join(config.library_path, "lookup_tables", f"lookUpTable_{mode}.csv")
        with open(source, encoding="UTF-8") as f:
            rows = [(int(r[0]), int(float(r[2]))) for r in csv.reader(f)]
        assert len(rows) % len(keys) == 0, f"{mode}: {len(rows)} books for {len(keys)} classes"
        weights = [classes[key] for key in keys]
        factor = reduce(gcd, weights)
        weights = [w // factor for w in weights]
        # Where the exact integers would overflow uint64 once every copy is counted, they are
        # scaled down and rounded (never to zero). The rounding moves a mode's RTP by less than
        # one part in 10^12; the RTP reported is that of the weights as published.
        copies = len(rows) // len(keys)
        limit = 2**62
        if sum(weights) * copies >= limit:
            divisor = -(-sum(weights) * copies // limit)
            weights = [max(1, (2 * w + divisor) // (2 * divisor)) for w in weights]
        total = paid = 0
        path = os.path.join(config.publish_path, f"lookUpTable_{mode}_0.csv")
        with open(path, "w", encoding="UTF-8") as f:
            for sim, cents in rows:
                weight = weights[sim % len(keys)]
                f.write(f"{sim},{weight},{cents}\n")
                total += weight
                paid += weight * cents
        assert total < 2**64, f"{mode}: weights sum to {total}, beyond uint64"
        report[mode] = {"books": len(rows), "classes": len(keys), "rtp": paid / total / 100 / bm.get_cost()}
    return report


def write_bonus_lookup(config, bm, level: str, picks: int) -> dict:
    """A bonus mode: book i carries the probability of entry i of its plan (bonus_calculations)."""
    mode = bm.get_name()
    bonus = Bonus(level, picks, keep_layers=False)
    plan = book_plan(bonus, config.min_books)
    source = os.path.join(config.library_path, "lookup_tables", f"lookUpTable_{mode}.csv")
    with open(source, encoding="UTF-8") as f:
        rows = [(int(r[0]), int(float(r[2]))) for r in csv.reader(f)]
    assert len(rows) == len(plan), f"{mode}: {len(rows)} books for a plan of {len(plan)}"
    scale = 2**60  # probabilities as integers; the rarest book keeps 3 or more digits
    total = paid = 0
    path = os.path.join(config.publish_path, f"lookUpTable_{mode}_0.csv")
    with open(path, "w", encoding="UTF-8") as f:
        for (sim, cents), (tenths, p) in zip(rows, plan):
            assert cents == tenths * 10, (mode, sim, cents, tenths)
            weight = max(1, round(p * scale))
            f.write(f"{sim},{weight},{cents}\n")
            total += weight
            paid += weight * cents
    assert total < 2**64, f"{mode}: weights sum to {total}, beyond uint64"
    return {"books": len(rows), "classes": len(bonus.wins), "rtp": paid / total / 100 / bm.get_cost(),
            "exact": bonus.stats()["rtp"]}
