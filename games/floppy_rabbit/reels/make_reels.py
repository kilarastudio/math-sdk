"""Generate the Floppy Rabbit reel strips (5x4 ways, Flop Wild) from exact symbol counts.

Run from anywhere:  python games/floppy_rabbit/reels/make_reels.py

A ways game's hit rate depends on how stacked the symbols are, and a plain shuffle leaves that
to chance (one reshuffle moves RTP by several percent). So every strip is built from runs in fixed
numbers: a symbol with repeat chance rho is split into runs of 1 to 4 stops in the proportions
(1 - rho) * rho ** (k - 1), the runs are ordered so two runs of one symbol never touch, and pillows
(S) go between runs, at least a board's height apart, so a reel never shows two. Rabbits (W) sit
between runs on reels 2-5 only. The seed is fixed: a change here is one known change.
"""

import os
import random

ROWS = 4
REELS = 5
SYMBOLS = ("H1", "H2", "H3", "H4", "L1", "L2", "L3", "L4")

STRIPS = {
    # stops per symbol, repeat chance per symbol, pillows per reel, rabbit runs per reel (reels 2-5),
    # rabbit run lengths, seed
    "BR0": {
        "counts": {"H1": 18, "H2": 22, "H3": 25, "H4": 29, "L1": 34, "L2": 37, "L3": 40, "L4": 43},
        "rho": {"H1": 0.65, "H2": 0.65, "H3": 0.65, "H4": 0.65, "L1": 0.55, "L2": 0.55, "L3": 0.55, "L4": 0.55},
        "scatters": [5, 4, 5, 4, 4],
        "rabbits": [0, 2, 3, 2, 3],
        "rabbit_run": [1],
        "seed": 7,
    },
    # Flop Time: a strip ten times as long, so new rabbits can be rare; they come in pairs.
    # More pillows for the retrigger.
    "FR0": {
        "counts": {"H1": 180, "H2": 220, "H3": 250, "H4": 290, "L1": 340, "L2": 370, "L3": 400, "L4": 430},
        "rho": {"H1": 0.65, "H2": 0.65, "H3": 0.65, "H4": 0.65, "L1": 0.55, "L2": 0.55, "L3": 0.55, "L4": 0.55},
        "scatters": [50, 50, 50, 50, 50],
        "rabbits": [0, 2, 1, 2, 1],
        "rabbit_run": [1, 3],
        "seed": 11,
    },
}


def split_runs(n: int, rho: float) -> list:
    """Run lengths (1-4) summing to n, in the proportions a repeat chance rho gives on average."""
    shares = [(1 - rho) * rho ** (k - 1) for k in (1, 2, 3)]
    shares.append(1 - sum(shares))  # 4 takes the rest of the geometric tail
    mean = sum(k * s for k, s in zip((1, 2, 3, 4), shares))
    runs_total = n / mean
    counts = [int(runs_total * s) for s in shares]
    lengths = [k for k, c in zip((1, 2, 3, 4), counts) for _ in range(c)]
    left = n - sum(lengths)
    lengths += [1] * left  # what rounding leaves becomes single stops
    return lengths


def order_runs(runs: list, rng: random.Random) -> list:
    """Shuffle the runs, then swap runs until no two of one symbol touch (the strip wraps round)."""
    runs = list(runs)
    rng.shuffle(runs)
    n = len(runs)
    for _ in range(200):
        clean = True
        for i in range(n):
            if runs[i][0] != runs[i - 1][0]:
                continue
            clean = False
            candidates = [
                j
                for j in range(n)
                if runs[j][0] != runs[i - 1][0]
                and runs[j][0] != runs[(i + 1) % n][0]
                and runs[i][0] != runs[j - 1][0]
                and runs[i][0] != runs[(j + 1) % n][0]
                and 1 < abs(i - j) < n - 1
            ]
            j = rng.choice(candidates)
            runs[i], runs[j] = runs[j], runs[i]
        if clean:
            return runs
    raise RuntimeError("could not separate the runs")


def make_reel(spec: dict, reel: int, length: int, rng: random.Random) -> list:
    counts = dict(spec["counts"])
    n_s = spec["scatters"][reel]
    n_w_runs = spec["rabbits"][reel]
    w_lengths = [spec["rabbit_run"][i % len(spec["rabbit_run"])] for i in range(n_w_runs)]
    # Every reel is as long as the longest: the shorter ones get extra L4 stops.
    filler = length - sum(counts.values()) - n_s - sum(w_lengths)
    counts["L4"] += filler
    runs = [[sym] * k for sym in SYMBOLS for k in split_runs(counts[sym], spec["rho"][sym])]
    runs = order_runs(runs, rng)
    # Pillows and rabbits go between runs; pillows at least ROWS stops apart (wrap included).
    starts, stop = [], 0
    for run in runs:
        starts.append(stop)
        stop += len(run)
    total = stop
    for _ in range(10000):
        chosen = sorted(rng.sample(range(len(runs)), n_s))
        stops = [starts[i] for i in chosen]
        gaps = [(b - a) % total for a, b in zip(stops, stops[1:] + stops[:1])]
        if n_s <= 1 or min(gaps) >= ROWS:
            break
    else:
        raise RuntimeError("could not space the pillows")
    rest = [i for i in range(len(runs)) if i not in chosen]
    rabbit_at = dict(zip(rng.sample(rest, n_w_runs), w_lengths))
    out = []
    for i, run in enumerate(runs):
        if i in chosen:
            out.append("S")
        if i in rabbit_at:
            out += ["W"] * rabbit_at[i]
        out += run
    assert len(out) == length, (len(out), length)
    return out


def make_strip(spec: dict) -> list:
    rng = random.Random(spec["seed"])
    w_total = [spec["rabbits"][r] * max(spec["rabbit_run"]) for r in range(REELS)]
    length = sum(spec["counts"].values()) + max(s + w for s, w in zip(spec["scatters"], w_total))
    return [make_reel(spec, reel, length, rng) for reel in range(REELS)]


def write_strips(names=None) -> None:
    here = os.path.dirname(os.path.abspath(__file__))
    for name, spec in STRIPS.items():
        if names and name not in names:
            continue
        reels = make_strip(spec)
        with open(os.path.join(here, f"{name}.csv"), "w", encoding="UTF-8") as f:
            for stop in range(len(reels[0])):
                f.write(",".join(reel[stop] for reel in reels) + "\n")
        same = sum(1 for reel in reels for i in range(len(reel)) if reel[i] == reel[i - 1] and reel[i] not in "SW")
        print(f"wrote {name}.csv: {len(reels[0])} stops, same symbol twice in a row on {same / (REELS * len(reels[0])):.1%} of stops")


if __name__ == "__main__":
    import sys

    write_strips(sys.argv[1:] or None)
