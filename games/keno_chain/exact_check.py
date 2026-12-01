"""A second exact computation of every mode's RTP, written apart from game_calculations.

    python3 games/keno_chain/exact_check.py

The four risk levels: it follows the draw ball by ball with real probabilities (a Markov chain over: balls drawn, hits,
lucky balls drawn and the sum of their values, the run and the best run), instead of enumerating
patterns and counting ordered draws. Its only inputs are the rules as readme.txt states them and
the pay tables. It prints its RTP beside the RTP of the published lookup table.

The bonus levels (five draws with a carried chain): the mean of a purchase without the top win is
computed from the links alone with exact fractions, and must equal what bonus_calculations finds
(its capped mean plus what the cap cuts off). The capping itself is checked with a small top win,
where every total can be followed with exact fractions.
"""
import csv
import os
from collections import defaultdict
from fractions import Fraction as Fr

import rules as R

LADDER = {0: 1, 1: 1, 2: 2, 3: 3, 4: 5, 5: 10, 6: 15, 7: 25}
VALUES = {2: 10, 3: 6, 5: 3, 10: 1}
SOFT = ()
BONUS = ("chain", "chainmax")
BONUS_LADDER = [1, 2, 3, 5, 10, 25, 50, 100]
HERE = os.path.dirname(os.path.abspath(__file__))


def distribution(level, picks, draws, lucky_numbers):
    """{(hits, best run, lucky sum): probability} of a round on a board with `lucky_numbers` marked."""
    total_value = sum(VALUES.values())
    # state: (hits, lucky drawn, lucky sum, run, best) -> probability
    states = {(0, 0, 0, 0, 0): Fr(1)}
    done = defaultdict(Fr)

    for n in range(draws):
        left = 40 - n
        out = defaultdict(Fr)
        for (h, k, s, run, best), p in states.items():
            if h < picks:
                out[(h + 1, k, s, run + 1, max(best, run + 1))] += p * Fr(picks - h, left)
            if k < lucky_numbers:
                for v, w in VALUES.items():
                    out[(h, k + 1, s + v, run, best)] += p * Fr(lucky_numbers - k, left) * Fr(w, total_value)
            misses_left = left - (picks - h) - (lucky_numbers - k)
            if misses_left > 0:
                out[(h, k, s, max(0, run - 1) if level in SOFT else 0, best)] += p * Fr(misses_left, left)
        states = out
    # extra balls: only while the chain is alive, ending at the first miss or after 5
    alive = {}
    for st, p in states.items():
        if st[3] > 0:
            alive[st] = p
        else:
            done[(st[0], st[4], st[2])] += p
    for extra in range(5):
        left = 40 - draws - extra
        out = defaultdict(Fr)
        for (h, k, s, run, best), p in alive.items():
            if h < picks:
                out[(h + 1, k, s, run + 1, max(best, run + 1))] += p * Fr(picks - h, left)
            if k < lucky_numbers:
                for v, w in VALUES.items():
                    out[(h, k + 1, s + v, run, best)] += p * Fr(lucky_numbers - k, left) * Fr(w, total_value)
            misses_left = left - (picks - h) - (lucky_numbers - k)
            if misses_left > 0:
                done[(h, best, s)] += p * Fr(misses_left, left)  # a miss ends the round
        alive = out
    for (h, k, s, run, best), p in alive.items():
        done[(h, best, s)] += p
    return done


def bonus_uncapped(level, picks):
    """Mean of a bonus purchase with no top win, in costs: links only, exact fractions.

    The chain is followed draw by draw (links never fall, a rung every 3 links, Golden Chain
    starts with 6); a draw's mean pay is table[hits] x rung x the mean lucky multiplier of the
    lucky balls it draws.
    """
    from math import comb
    marked, start = (3, 6) if level == "chainmax" else (1, 0)
    pay = R.PAY_TABLES[level][picks]
    total_value = sum(VALUES.values())
    one = Fr(sum(v * w for v, w in VALUES.items()), total_value)
    states, mean = {start: Fr(1)}, Fr(0)
    for _ in range(5):
        out = defaultdict(Fr)
        for links, p in states.items():
            for h in range(min(picks, 10) + 1):
                for k in range(min(marked, 10 - h) + 1):
                    q = Fr(comb(picks, h) * comb(marked, k) * comb(40 - picks - marked, 10 - h - k), comb(40, 10))
                    after = links + h
                    mean += p * q * Fr(str(pay[h])) * BONUS_LADDER[min(after // 3, 7)] * (k * one if k else 1)
                    out[after] += p * q
        states = out
    return float(mean / Fr(str(R.LEVEL_COST[level])))


def bonus_small_cap(level, picks, cap):
    """RTP of a bonus purchase with a small top win `cap` (base bets): every total, exact fractions."""
    from math import comb
    marked, start = (3, 6) if level == "chainmax" else (1, 0)
    pay = R.PAY_TABLES[level][picks]
    total_value = sum(VALUES.values())
    states = {(start, Fr(0)): Fr(1)}
    for _ in range(5):
        out = defaultdict(Fr)
        for (links, total), p in states.items():
            for h in range(min(picks, 10) + 1):
                for k in range(min(marked, 10 - h) + 1):
                    q = Fr(comb(picks, h) * comb(marked, k) * comb(40 - picks - marked, 10 - h - k), comb(40, 10))
                    sums = {0: Fr(1)}
                    for _ in range(k):
                        nxt = defaultdict(Fr)
                        for s, ps in sums.items():
                            for v, w in VALUES.items():
                                nxt[s + v] += ps * Fr(w, total_value)
                        sums = nxt
                    after = links + h
                    for s, ps in sums.items():
                        win = Fr(str(pay[h])) * BONUS_LADDER[min(after // 3, 7)] * (s if s else 1)
                        out[(after, min(cap, total + win))] += p * q * ps
        states = out
    return float(sum(p * total for (_, total), p in states.items()) / Fr(str(R.LEVEL_COST[level])))


def rtp(level, picks):
    name = f"{level}_{picks}"
    pay, cap, cost = R.PAY_TABLES[level][picks], R.MODE_CAP[name], R.LEVEL_COST[level]
    boards = [(3, Fr(1))] if level == "chainmax" else [(1, Fr(4, 5)), (3, Fr(1, 5))]
    total = Fr(0)
    mass = Fr(0)
    for lucky_numbers, share in boards:
        for (h, best, s), p in distribution(level, picks, R.LEVEL_DRAWS[level], lucky_numbers).items():
            mass += share * p
            if h == 0:
                continue
            win = Fr(str(pay[h])) * LADDER[min(best, 7)] * (s if s else 1)
            total += share * p * min(win, cap)
    assert mass == 1, mass
    return float(total / Fr(str(cost)))


def lookup_rtp(name, cost):
    path = os.path.join(HERE, "library", "publish_files", f"lookUpTable_{name}_0.csv")
    weight = paid = 0
    with open(path, encoding="UTF-8") as f:
        for _, w, cents in csv.reader(f):
            weight += int(w)
            paid += int(w) * int(cents)
    return paid / weight / 100 / cost


if __name__ == "__main__":
    worst = 0
    for level in R.LEVELS:
        for picks in R.LEVEL_PICKS[level]:
            name = f"{level}_{picks}"
            if level in BONUS:
                # two checks of bonus_calculations: its mean without the top win, and a small top win
                from bonus_calculations import Bonus
                full = Bonus(level, picks, keep_layers=False)
                a, b = bonus_uncapped(level, picks), full.stats()["rtp"] + full.stats()["cut_off"]
                small = 30 if level == "chain" else 300
                c, d = bonus_small_cap(level, picks, small), Bonus(level, picks, cap=small, keep_layers=False).stats()["rtp"]
                look = lookup_rtp(name, R.LEVEL_COST[level])
                worst = max(worst, abs(a - b), abs(c - d))
                print(f"{name:12s} no top win: fractions {100 * a:.6f}%, computed {100 * b:.6f}%   top win {small}x: fractions {100 * c:.6f}%, "
                      f"computed {100 * d:.6f}%   lookup table {100 * look:.6f}% (computed {100 * full.stats()['rtp']:.6f}%)", flush=True)
                continue
            a, b = rtp(level, picks), lookup_rtp(name, R.LEVEL_COST[level])
            worst = max(worst, abs(a - b))
            print(f"{name:12s} ball by ball {100 * a:.6f}%   lookup table {100 * b:.6f}%   difference {abs(a - b):.2e}", flush=True)
    print(f"largest difference {worst:.2e}")
