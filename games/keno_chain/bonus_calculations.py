"""Unbroken Chain and Golden Chain (math v4): one purchase is five draws with a carried chain.

The rules, as readme.txt states them:
  - The player's numbers stay for the whole purchase. Each draw takes 10 balls from the 40.
  - Every hit adds one link to the chain. Links are never lost. Golden Chain starts with links.
  - The chain multiplier follows the links: one rung of the ladder per `step` links.
  - Each draw marks fresh lucky numbers, each showing a value. A draw's lucky multiplier is the
    sum of the values of the lucky numbers it draws (1 when it draws none).
  - A draw pays table[its hits] x chain multiplier after its hits were added x lucky multiplier.
  - The purchase pays the sum of its five draws, at most the mode's top win.

Wins are whole tenths of the base bet, so the distribution of a purchase's total is computed
exactly (to float precision) draw by draw: for every number of links, the probability of every
total so far. `Bonus.sample` walks that computation backwards to give a purchase with a chosen
total, with the true chance of each way of reaching it.
"""

import bisect
import random
from math import comb

import numpy as np

import rules as R

TENTHS = 10


def lucky_sums(values: dict, count: int) -> dict:
    """{sum of the values of `count` lucky balls: probability}."""
    total = sum(values.values())
    sums = {0: 1.0}
    for _ in range(count):
        nxt = {}
        for s, p in sums.items():
            for v, w in values.items():
                nxt[s + v] = nxt.get(s + v, 0.0) + p * w / total
        sums = nxt
    return sums


def draw_outcomes(picks: int, marked: int) -> list:
    """[(hits, lucky balls drawn, lucky multiplier, probability)] of one draw."""
    balls, board = R.BONUS_BALLS, R.BOARD
    out = []
    for hits in range(min(picks, balls) + 1):
        for drawn in range(min(marked, balls - hits) + 1):
            p = comb(picks, hits) * comb(marked, drawn) * comb(board - picks - marked, balls - hits - drawn) / comb(board, balls)
            for s, q in lucky_sums(R.LUCKY_VALUES, drawn).items():
                out.append((hits, drawn, s if drawn else 1, p * q))
    return out


def rung(links: int, step: int) -> int:
    return min(links // step, len(R.BONUS_LADDER) - 1)


class Bonus:
    """The exact distribution of a bonus mode's purchases, and purchases drawn from it."""

    def __init__(self, level: str, picks: int, table: list = None, cap: float = None, keep_layers: bool = True):
        self.level, self.picks = level, picks
        self.table = [int(round(v * TENTHS)) for v in (table or R.PAY_TABLES[level][picks])]
        self.cap = int(round((cap or R.MODE_CAP[f"{level}_{picks}"]) * TENTHS))
        self.step = R.BONUS_STEP[picks]
        self.start = R.BONUS_START_RUNGS[level] * self.step
        self.marked = R.LEVEL_KILAU[level]
        self.cost = R.LEVEL_COST[level]
        outcomes = draw_outcomes(picks, self.marked)
        # a draw that pays nothing has nothing to multiply: its lucky outcomes are one case here
        merged = {}
        for hits, drawn, lucky, p in outcomes:
            key = (hits, lucky) if self.table[hits] else (hits, 0)
            merged[key] = merged.get(key, 0.0) + p
        self.outcomes = [(h, m, p) for (h, m), p in sorted(merged.items())]
        self.lucky_given = {}  # (hits, lucky multiplier or 0) -> [(drawn, lucky), ...], [p, ...]
        for hits, drawn, lucky, p in outcomes:
            key = (hits, lucky) if self.table[hits] else (hits, 0)
            ways = self.lucky_given.setdefault(key, ([], []))
            ways[0].append((drawn, lucky))
            ways[1].append(p)
        self.layers = []
        self._compute(keep_layers)

    def shift(self, links_after: int, hits: int, lucky: int) -> int:
        """A draw's pay in tenths of the base bet."""
        return self.table[hits] * R.BONUS_LADDER[rung(links_after, self.step)] * max(lucky, 1)

    def _compute(self, keep_layers: bool):
        cap = self.cap
        # links -> (P(total = i tenths) for i below the cap, P(total >= cap), sum of P x (total - cap) there)
        layer = {self.start: (np.array([1.0]), 0.0, 0.0)}
        for _ in range(R.BONUS_DRAWS):
            if keep_layers:
                self.layers.append(layer)
            parts = {}
            for links, (arr, over, excess) in layer.items():
                for hits, lucky, p in self.outcomes:
                    after = links + hits
                    parts.setdefault(after, []).append((arr, over, excess, self.shift(after, hits, lucky), p))
            layer = {}
            for after, items in parts.items():
                size = min(cap, max(len(a) + s for a, _, _, s, _ in items))
                out = np.zeros(size)
                top = beyond = 0.0
                for arr, over, excess, s, p in items:
                    top += over * p
                    beyond += (excess + over * s) * p
                    end = max(0, min(len(arr), cap - s))
                    if end:
                        out[s:s + end] += arr[:end] * p
                    if end < len(arr):
                        lifted = arr[end:]
                        top += float(lifted.sum()) * p
                        beyond += float((lifted * (np.arange(end, len(arr)) + s - cap)).sum()) * p
                layer[after] = (out, top, beyond)
        self.final = layer
        size = max(len(a) for a, _, _ in layer.values())
        dist = np.zeros(size)
        for arr, _, _ in layer.values():
            dist[: len(arr)] += arr
        wins = np.nonzero(dist)[0]
        self.wins = np.append(wins, cap)  # tenths of the base bet
        self.probs = np.append(dist[wins], sum(top for _, top, _ in layer.values()))
        # what the top win cuts off, in base bets: the uncapped mean is the capped mean plus this
        self.cut_off = sum(beyond for _, _, beyond in layer.values()) / TENTHS
        if keep_layers:
            self._tails = {}

    def stats(self) -> dict:
        w, p, c = self.wins / TENTHS, self.probs, self.cost
        rtp = float((w * p).sum()) / c
        order = np.cumsum(p)
        return dict(
            rtp=rtp, std=float((p * (w / c - rtp) ** 2).sum()) ** 0.5, hit=float(p[w > 0].sum()),
            back=float(p[w >= c].sum()), median=float(w[np.searchsorted(order, 0.5)]) / c,
            x10=float(p[w >= 10 * c].sum()), x100=float(p[w >= 100 * c].sum()), x1000=float(p[w >= 1000 * c].sum()),
            top_p=float(p[-1]), mass=float(p.sum()), values=len(w),
            links=sum(k * float(a.sum() + t) for k, (a, t, _) in self.final.items()),
            top_rung=sum(float(a.sum() + t) for k, (a, t, _) in self.final.items() if rung(k, self.step) == len(R.BONUS_LADDER) - 1),
            cut_off=self.cut_off / self.cost,
        )

    # ---------- a purchase with a chosen total ----------
    def _tail(self, draw: int, links: int):
        """Cumulative sums of a layer's array, to weigh the totals at or above an index."""
        key = (draw, links)
        if key not in self._tails:
            self._tails[key] = np.concatenate(([0.0], np.cumsum(self.layers[draw][links][0])))
        return self._tails[key]

    def sample(self, total: int, rnd: random.Random) -> list:
        """A purchase whose total is `total` tenths (the cap: any total at or above it).

        Returns its five draws, first to last: (hits, lucky balls drawn, lucky multiplier,
        links after, pay in tenths).
        """
        cap = self.cap
        capped = total >= cap
        ends, weights = [], []
        for links, (arr, top, _) in self.final.items():
            w = top if capped else (float(arr[total]) if total < len(arr) else 0.0)
            if w > 0:
                ends.append(links)
                weights.append(w)
        links = rnd.choices(ends, weights)[0]
        draws = []
        for draw in range(R.BONUS_DRAWS - 1, -1, -1):
            layer = self.layers[draw]
            options, weights = [], []
            for hits, lucky, p in self.outcomes:
                before = links - hits
                if before not in layer:
                    continue
                arr, top, _ = layer[before]
                s = self.shift(links, hits, lucky)
                if not capped:
                    at = total - s
                    if 0 <= at < len(arr) and arr[at] > 0:
                        options.append((hits, lucky, s, at, False))
                        weights.append(float(arr[at]) * p)
                else:
                    # the draw lifted an uncapped total to the cap or beyond it ...
                    lowest = max(0, cap - s)
                    if lowest < len(arr):
                        tail = self._tail(draw, before)
                        w = float(tail[-1] - tail[lowest])
                        if w > 0:
                            options.append((hits, lucky, s, lowest, None))
                            weights.append(w * p)
                    # ... or the total was beyond the cap before it
                    if top > 0:
                        options.append((hits, lucky, s, cap, True))
                        weights.append(top * p)
            hits, lucky, s, at, was_capped = rnd.choices(options, weights)[0]
            if was_capped is None:  # choose the total before the draw among those at or above `at`
                tail = self._tail(draw, links - hits)
                at = bisect.bisect_right(tail, rnd.uniform(float(tail[at]), float(tail[-1]))) - 1
                at = min(max(at, 0), len(layer[links - hits][0]) - 1)
                was_capped = False
            ways, chances = self.lucky_given[(hits, lucky)]
            drawn, shown = rnd.choices(ways, chances)[0]
            draws.append((hits, drawn, shown, links, self.shift(links, hits, shown)))
            links -= hits
            total, capped = at, was_capped
        assert links == self.start and total == 0 and not capped
        return draws[::-1]


def book_plan(bonus: Bonus, books: int, span: float = 1.005) -> list:
    """[(total in tenths, probability)]: one entry per book to publish, in order of the total.

    A total met at least once in `books` purchases gets that many books, each with an equal share
    of its probability. Rarer totals that are neighbours (within `span` of each other, together
    rarer than one purchase in `books`) share one book: it shows the total nearest their mean and
    carries their probability. The top win always has a book of its own.
    """
    wins, probs, cap = bonus.wins, bonus.probs, bonus.cap
    plan = []
    i, n = 0, len(wins)
    while i < n:
        w, p = int(wins[i]), float(probs[i])
        copies = int(round(p * books))
        if copies >= 1 or w >= cap or w == 0:
            copies = max(1, copies)
            plan.extend([(w, p / copies)] * copies)
            i += 1
            continue
        j, mass, mean = i, 0.0, 0.0
        while j < n and wins[j] < cap and wins[j] <= w * span and mass < 1 / books and round(float(probs[j]) * books) < 1:
            mass += float(probs[j])
            mean += float(probs[j]) * int(wins[j])
            j += 1
        nearest = min(range(i, j), key=lambda k: abs(int(wins[k]) - mean / mass))
        plan.append((int(wins[nearest]), mass))
        i = j
    return plan


def value_combos(values: dict, count: int, total: int) -> tuple:
    """([values of `count` lucky balls that add up to `total`], [their chances])."""
    combos = [()]
    for _ in range(count):
        combos = [c + (v,) for c in combos for v in values]
    combos = [c for c in combos if sum(c) == total]
    weights = []
    for c in combos:
        w = 1
        for v in c:
            w *= values[v]
        weights.append(w)
    return combos, weights
