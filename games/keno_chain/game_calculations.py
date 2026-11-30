"""Exact keno arithmetic: every draw pattern of a mode, its weight and its win.

A pattern is the draw in order, one symbol per ball: MISS, HIT (a number the player picked) or
KILAU (a marked number the player did not pick; the player reads "lucky number"). The first
`draws` balls are always drawn. If the chain is alive after them (the run of hits is 1 or more),
extra balls follow, one at a time, until one misses or `max_extra` were drawn.

Every lucky number carries a multiplier value. A round's win depends on its number of hits, its
best run and the values of the lucky balls drawn, so rounds are grouped into classes with that
key, and a class's weight is the exact number of ordered draws (times the weights of its values)
that give it.
"""

from itertools import combinations, combinations_with_replacement
from math import factorial, perm

try:
    from src.executables.executables import Executables
except ImportError:  # design_tables.py runs without the SDK on the path
    Executables = object

MISS, HIT, KILAU = 0, 1, 2


def run_after(pattern: list, soft: bool) -> int:
    """The run of hits standing after the last ball."""
    run = 0
    for ball in pattern:
        if ball == HIT:
            run += 1
        elif ball == MISS:
            run = max(0, run - 1) if soft else 0
    return run


def best_run(pattern: list, soft: bool) -> int:
    """Highest run of hits. A miss ends the run (soft: lowers it by one); a Kilau ball leaves it."""
    best = run = 0
    for ball in pattern:
        if ball == HIT:
            run += 1
        elif ball == MISS:
            run = max(0, run - 1) if soft else 0
        best = max(best, run)
    return best


def with_extra_balls(first: list, picks: int, kilau: int, soft: bool, max_extra: int) -> list:
    """Every full pattern that starts with the regular draw `first`."""
    if run_after(first, soft) == 0:
        return [first]
    out = []

    def draw(pattern, extra):
        if extra == max_extra:
            out.append(pattern)
            return
        if pattern.count(HIT) < picks:
            draw(pattern + [HIT], extra + 1)
        if pattern.count(KILAU) < kilau:
            draw(pattern + [KILAU], extra + 1)
        out.append(pattern + [MISS])  # a miss ends the extra balls

    draw(first, 0)
    return out


def all_patterns(picks: int, draws: int, kilau: int, soft: bool, max_extra: int) -> list:
    """Every ordered pattern of a mode on a board that marks `kilau` numbers."""
    patterns = []
    for hits in range(min(picks, draws) + 1):
        for hit_positions in combinations(range(draws), hits):
            hit_at = set(hit_positions)
            rest = [i for i in range(draws) if i not in hit_at]
            for marked in range(min(kilau, len(rest)) + 1):
                for kilau_positions in combinations(rest, marked):
                    kilau_at = set(kilau_positions)
                    first = [HIT if i in hit_at else KILAU if i in kilau_at else MISS for i in range(draws)]
                    patterns.extend(with_extra_balls(first, picks, kilau, soft, max_extra))
    return patterns


def pattern_weight(pattern: list, picks: int, kilau: int, board: int, longest: int) -> int:
    """Number of ordered draws of `longest` balls from `board` numbers that start with this pattern.

    Patterns have different lengths; counting each over the same number of balls makes their
    weights comparable.
    """
    hits = pattern.count(HIT)
    marked = pattern.count(KILAU)
    misses = len(pattern) - hits - marked
    return (
        perm(picks, hits)
        * perm(kilau, marked)
        * perm(board - picks - kilau, misses)
        * perm(board - len(pattern), longest - len(pattern))
    )


def value_sets(values: dict, count: int) -> list:
    """[(sorted values of `count` lucky balls, weight)]: every multiset with its number of orders."""
    out = []
    for combo in combinations_with_replacement(sorted(values), count):
        orders = factorial(count)
        weight = 1
        for v in set(combo):
            orders //= factorial(combo.count(v))
            weight *= values[v] ** combo.count(v)
        out.append((combo, orders * weight))
    return out


def mode_classes(picks: int, draws: int, kilau_options: list, soft: bool, max_extra: int, values: dict, board: int) -> tuple:
    """(classes, groups) of a mode.

    classes: {(kilau marked, hits, best run, lucky values drawn): weight}. The weight is exact:
    ordered draws that give one of the class's patterns, times the share of rounds that mark that
    many lucky numbers, times the weight of the lucky values drawn (scaled so that every number
    of lucky balls drawn counts over the same total).
    groups: {(kilau marked, hits, best run, lucky balls drawn): ([patterns], [weights])}, the
    patterns a class's rounds are taken from.
    """
    longest = draws + max_extra
    most = max(kilau for kilau, _ in kilau_options)
    value_total = sum(values.values())
    groups = {}
    for kilau, share in kilau_options:
        for pattern in all_patterns(picks, draws, kilau, soft, max_extra):
            key = (kilau, pattern.count(HIT), best_run(pattern, soft), pattern.count(KILAU))
            group = groups.setdefault(key, ([], []))
            group[0].append(bytes(pattern))
            group[1].append(share * pattern_weight(pattern, picks, kilau, board, longest))
    classes = {}
    for (kilau, hits, run, drawn), (_, weights) in groups.items():
        total = sum(weights)
        for combo, cw in value_sets(values, drawn):
            classes[(kilau, hits, run, combo)] = total * cw * value_total ** (most - drawn)
    return classes, groups


def class_win(config, level: str, picks: int, key: tuple) -> dict:
    """Win of a class of rounds, in base bets."""
    _, hits, run, combo = key
    # a round with no hit has nothing to multiply: its meter stays empty
    ladder = config.streak_multiplier[min(run, config.top_streak)] if hits else 1
    lucky = sum(combo) if combo and hits else 1
    pay = config.pay_tables[level][picks][hits]
    win = min(round(pay * ladder * lucky, 2), config.mode_cap[f"{level}_{picks}"])
    return {"hits": hits, "streak": run, "ladder": ladder, "lucky": lucky, "pay": pay, "win": win}


class GameCalculations(Executables):
    """Win of one class of rounds."""

    def evaluate_class(self, level: str, picks: int, key: tuple) -> dict:
        return class_win(self.config, level, picks, key)
