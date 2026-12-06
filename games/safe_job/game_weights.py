"""Reel-frequency weights: the targets of game_optimization.py without the Rust optimizer.

Two uses. game_optimization.py takes every win band's odds and RTP share from here, as the
optimizer's targets. And `run.py --weights fences` writes these weights as the lookup tables, to
compare with the optimizer's.

The fences are wincap, bigwin, freegame, basegame and 0. The max win and the big wins
(config.bigwin_min up to the max win) get the odds in TARGETS, The Job the rate that returns the
RTP, base game wins the rate the reels give. Inside a fence every book keeps the frequency the
reels give it:

* wincap    books that reached the max win share 1 / wincap_every.
* bigwin    every book from bigwin_min up to the max win, whichever sample it came from: both
            the ordinary free spins sample and the dedicated "bigwin" sample draw such books at
            the reels' own relative frequencies, so they weigh the same. An optional smooth tilt
            (1 + win) ** bigwin_tilt thins the top of the fence.
* freegame  the other rounds with The Job, equal weights. In a bought mode a smooth tilt closes
            the gap between their average and what the cost needs; in a spin mode their rate is
            solved for the RTP.
* basegame  base game wins, equal weights, at the reels' own hit rate (library/natural.json).
* 0         the rest.
"""

import csv
import json
import os

SCALE = 2**50  # total weight per mode; integer weights must fit in uint64
# Engine's RTP band ends at 96.70%. Aim a hair under the configured RTP so that rounding the
# weights to integers can never put a mode above it (the result still reads 96.70%).
RTP_MARGIN = 0.00002
# Spin modes and the mode whose unforced base game they play.
SPIN_MODES = {"base": "base", "ante": "base"}


def read_books(library_path: str, mode: str) -> list:
    """Return [(sim, criteria, payout_cents)] in lookup-table order."""
    payouts = {}
    with open(os.path.join(library_path, "lookup_tables", f"lookUpTable_{mode}.csv"), encoding="UTF-8") as f:
        for sim, _, cents in csv.reader(f):
            payouts[int(sim)] = int(cents)
    books = []
    with open(os.path.join(library_path, "lookup_tables", f"lookUpTableSegmented_{mode}.csv"), encoding="UTF-8") as f:
        for sim, criteria, _, _ in csv.reader(f):
            books.append((int(sim), criteria, payouts[int(sim)]))
    return books


def tilt(wins: list, theta: float) -> list:
    return [(1 + w) ** theta for w in wins]


def solve_tilt(wins: list, target_avg: float) -> tuple:
    """Relative weights (1 + win) ** theta whose weighted average is target_avg."""

    def avg(theta):
        t = tilt(wins, theta)
        return sum(ti * w for ti, w in zip(t, wins)) / sum(t)

    lo, hi = -1.0, 1.0
    assert avg(lo) <= target_avg <= avg(hi), f"average {target_avg} is far from natural: change the cost or the feature"
    for _ in range(100):
        mid = (lo + hi) / 2
        if avg(mid) < target_avg:
            lo = mid
        else:
            hi = mid
    theta = (lo + hi) / 2
    return tilt(wins, theta), theta


def build_mode(config, mode: str, books: list, natural: dict, t: dict) -> tuple:
    """Return ({sim: probability}, summary) for one mode. `t` is the mode's entry in TARGETS."""
    betmode = next(bm for bm in config.bet_modes if bm.get_name() == mode)
    target = (config.rtp - RTP_MARGIN) * betmode.get_cost()  # expected payout per round, in base bets
    cap, low = config.wincap, config.bigwin_min
    fences = {"wincap": [], "bigwin": [], "freegame": [], "basegame": [], "0": []}
    for sim, criteria, cents in books:
        win = cents / 100
        if win >= cap:
            fences["wincap"].append((sim, win))
        elif win >= low:
            fences["bigwin"].append((sim, win))
        else:
            fences[criteria].append((sim, win))
    probs, summary = {}, {}

    def put(name, p, rel=None):
        rows = fences[name]
        rel = rel or [1.0] * len(rows)
        total = sum(rel)
        for (sim, _), r in zip(rows, rel):
            probs[sim] = p * r / total
        avg = sum(r * w for (_, w), r in zip(rows, rel)) / total if rows else 0.0
        summary[name] = {"hr": 1 / p, "avg": avg, "books": len(rows)}
        return p * avg

    value = put("wincap", 1 / t["wincap_every"])
    big_rel = tilt([w for _, w in fences["bigwin"]], t.get("bigwin_tilt", 0.0))
    value += put("bigwin", 1 / t["bigwin_every"], big_rel)
    p_rare = 1 / t["wincap_every"] + 1 / t["bigwin_every"]
    fg_wins = [w for _, w in fences["freegame"]]
    fg_avg = sum(fg_wins) / len(fg_wins)

    if mode not in SPIN_MODES:
        p_fg = 1 - p_rare
        rel, theta = solve_tilt(fg_wins, (target - value) / p_fg)
        put("freegame", p_fg, rel)
        summary["freegame"].update({"natural_avg": fg_avg, "theta": theta})
        return probs, summary

    nat = natural[SPIN_MODES[mode]]
    hit = nat["p_basegame"] / (1 - nat["p_freegame"])  # a spin without The Job wins this often
    base_avg = sum(w for _, w in fences["basegame"]) / len(fences["basegame"])
    # target = value + p_fs * fg_avg + (1 - p_rare - p_fs) * hit * base_avg
    p_fs = (target - value - (1 - p_rare) * hit * base_avg) / (fg_avg - hit * base_avg)
    assert 0 < p_fs < 1, f"{mode}: The Job rate {p_fs} is not a probability; check the targets"
    p_base = (1 - p_rare - p_fs) * hit
    put("freegame", p_fs)
    put("basegame", p_base)
    put("0", 1 - p_rare - p_fs - p_base)
    summary["freegame"]["natural_hr"] = 1 / nat["p_freegame"]
    return probs, summary


def write_fence_lookups(config, modes: list, targets: dict) -> dict:
    """Write library/publish_files/lookUpTable_<mode>_0.csv for each mode and return a summary."""
    with open(os.path.join(config.library_path, "natural.json"), encoding="UTF-8") as f:
        natural = json.load(f)
    report = {}
    for mode in modes:
        books = read_books(config.library_path, mode)
        probs, summary = build_mode(config, mode, books, natural, targets[mode])
        path = os.path.join(config.publish_path, f"lookUpTable_{mode}_0.csv")
        with open(path, "w", encoding="UTF-8") as f:
            for sim, _, cents in books:
                f.write(f"{sim},{max(1, round(probs[sim] * SCALE))},{cents}\n")
        report[mode] = summary
    return report


def describe_as_conditions(config, report: dict) -> dict:
    """Express the chosen categories in the optimizer's `opt_params` shape.

    Only descriptive: the SDK writes them to math_config.json, and the stat sheet reads them
    to split each mode into base game and free spins.
    """
    costs = {bm.get_name(): bm.get_cost() for bm in config.bet_modes}
    opt_params = {}
    for mode, categories in report.items():
        conditions = {}
        for criteria, s in categories.items():
            conditions[criteria] = {
                "hr": round(s["hr"], 4),
                "av_win": round(s["avg"], 4),
                "rtp": round(s["avg"] / s["hr"] / costs[mode], 6),
                "search_range": (-1, -1),
                "force_search": {},
            }
        opt_params[mode] = {"conditions": conditions, "scaling": [], "parameters": {}}
    return opt_params
