"""Targets for the SDK's Rust optimizer (optimization_program). The design is in MATH.md.

How the optimizer shapes a fence, read from its source (optimization_program/src/main.rs):
it gives a weight to every *distinct payout* of the fence (a sum of bell curves over the payout
axis, plus a floor), not to every book, so how often the reels give a payout is not an input.
A fence that spans from 0.1x to thousands of times the bet therefore comes out as a spike below
half its average plus a thin, flat spread over everything above it: wins of 1-2x nearly vanish
and the long range is as likely at 4,000x as at 300x.

So the fences here are narrow. Every mode is cut into win bands (BAND_EDGES), each band is a
fence of its own, and each gets its odds and its share of the RTP as targets. The optimizer then
only shapes the inside of a band, where its floor and bell curves cannot open a hole.

* wincap    books that pay the max win, at the odds in TARGETS.
* bigwin_*  bands from the config's bigwin_min up to just under the max win. Together they come
            once every TARGETS[mode]["bigwin_every"] rounds.
* freegame_*  the other rounds with The Job, by win band.
* basegame_*  base game wins without The Job, by win band (spin modes only).
* 0         spins that pay nothing (spin modes only); takes the remaining probability.

A band's targets are its odds and RTP share under game_weights.py (TARGETS, with the reels' own
frequencies below them), so both ways of weighting aim at the same design and can be compared.
The optimizer cannot select books by a payout range (only by one payout value or by a
force-record key), so write_band_records() adds a {"winband": <name>} record per band to the
mode's force file. A fence's rtp is per unit of the mode's cost. Fences are given as rtp + hit
rate: the optimizer reads av_win in units of the mode's cost in one place and of the base bet in
another, so av_win is wrong for modes that cost more than 1x.
"""

import json
import os

from optimization_program.optimization_config import (
    ConstructScaling,
    ConstructParameters,
    ConstructConditions,
    ConstructFenceBias,
)
from game_weights import RTP_MARGIN, build_mode, read_books

# mode: cost, max win every N rounds, bigwin every N rounds and its average, The Job every N rounds
# (spin modes), base game win every N spins and that part's RTP (spin modes).
# The reels give a big win 2.0 to 2.3 times as often as these targets (pass 5, unforced: bonus
# 1 in 713, inside 1 in 266, heist 1 in 38.8). game_weights.py uses wincap_every and bigwin_every
# only. bonus wincap_every is 75,000 since pass 5: at 60,000 the max win was more likely than the
# whole 25,000-50,000x range under it.
# base wincap_every sits a hair under 10 million: the optimizer's weights do not sum to exactly 1,
# and the max win must not come out rarer than 1 in 10,000,000.
TARGETS = {
    "base": {"cost": 1, "wincap_every": 9_999_000, "bigwin_every": 250_000, "bigwin_avg": 9400, "job_every": 189, "base_hr": 3.4, "base_rtp": 0.43},
    "ante": {"cost": 2, "wincap_every": 3_500_000, "bigwin_every": 89_000, "bigwin_avg": 9400, "job_every": 66.4, "base_hr": 3.4, "base_rtp": 0.215},
    "bonus": {"cost": 100, "wincap_every": 75_000, "bigwin_every": 1665, "bigwin_avg": 9700},
    "inside": {"cost": 200, "wincap_every": 25_000, "bigwin_every": 567, "bigwin_avg": 9500},
    "heist": {"cost": 650, "wincap_every": 5_000, "bigwin_every": 79, "bigwin_avg": 9900},
}

# Lower edges of the win bands, in bets. A band runs up to the next edge; the last one up to the
# next fence. Narrow where most rounds end and where a hole would be seen first.
BAND_EDGES = {
    "basegame": [0, 0.5, 1, 1.5, 2, 3, 4, 5, 7.5, 10, 15, 20, 30, 50, 75, 100, 150, 200, 300, 500, 750, 1000, 1500, 2000, 3000],
    "freegame": [0, 1, 2, 3, 5, 7.5, 10, 15, 20, 30, 40, 50, 75, 100, 150, 200, 300, 400, 500, 750, 1000, 1500, 2000, 3000, 4000],
    "bigwin": [5000, 6000, 7500, 10000, 12500, 15000, 20000, 25000, 30000, 40000],
}
# A band needs enough books and payouts for the optimizer to fit it; a thinner one joins the next.
MIN_BOOKS = {"basegame": 60, "freegame": 60, "bigwin": 30}
MIN_PAYOUTS = 4


def band_plan(config, mode: str) -> list:
    """The mode's fences in order: [{"name", "sims", "p", "value"}] (value = p x average win)."""
    with open(os.path.join(config.library_path, "natural.json"), encoding="UTF-8") as f:
        natural = json.load(f)
    books = read_books(config.library_path, mode)
    probs, _ = build_mode(config, mode, books, natural, TARGETS[mode])
    cap, low = config.wincap, config.bigwin_min
    kinds = {"wincap": [], "bigwin": [], "freegame": [], "basegame": [], "0": []}
    for sim, criteria, cents in books:
        win = cents / 100
        kinds["wincap" if win >= cap else "bigwin" if win >= low else criteria].append((sim, win))

    def fence(name, rows):
        return {
            "name": name,
            "sims": [sim for sim, _ in rows],
            "p": sum(probs[sim] for sim, _ in rows),
            "value": sum(probs[sim] * win for sim, win in rows),
            "payouts": len({win for _, win in rows}),
        }

    plan = [fence("wincap", kinds["wincap"])]
    for kind in ("bigwin", "freegame", "basegame"):
        rows = sorted(kinds[kind], key=lambda r: r[1])
        if not rows:
            continue
        edges = BAND_EDGES[kind]
        bands, current, start = [], [], edges[0]
        for i, edge in enumerate(edges):
            upper = edges[i + 1] if i + 1 < len(edges) else float("inf")
            current += [r for r in rows if edge <= r[1] < upper]
            if len(current) >= MIN_BOOKS[kind] and len({w for _, w in current}) >= MIN_PAYOUTS:
                bands.append((start, current))
                current, start = [], upper
        if current:
            if bands:
                bands[-1] = (bands[-1][0], bands[-1][1] + current)
            else:
                bands.append((start, current))
        plan += [fence(f"{kind}_{lo:g}", band) for lo, band in bands]
    if kinds["0"]:
        plan.append(fence("0", kinds["0"]))
    return plan


def write_band_records(config, mode: str, plan: list) -> None:
    """Give every band a {"winband": name} record in the mode's force file."""
    path = os.path.join(config.library_path, "forces", f"force_record_{mode}.json")
    with open(path, encoding="UTF-8") as f:
        records = [r for r in json.load(f) if not any(k["name"] == "winband" for k in r["search"])]
    for fence in plan:
        if fence["name"] not in ("wincap", "0"):
            records.append({"search": [{"name": "winband", "value": fence["name"]}], "timesTriggered": len(fence["sims"]), "bookIds": fence["sims"]})
    with open(path, "w", encoding="UTF-8") as f:
        json.dump(records, f)


def parameters(test_spins):
    return ConstructParameters(
        num_show=5000,
        num_per_fence=10000,
        min_m2m=4,
        max_m2m=8,
        pmb_rtp=1.0,
        sim_trials=5000,
        test_spins=test_spins,
        test_weights=[0.3, 0.4, 0.3],
        score_type="rtp",
    ).return_dict()


class OptimizationSetup:
    """Attach opt_params to the game config and write the bands' force records."""

    def __init__(self, game_config, modes=None):
        self.game_config = game_config
        costs = {bm.get_name(): bm.get_cost() for bm in game_config.bet_modes}
        opt, self.plans = {}, {}
        for mode in modes or list(TARGETS):
            cost = costs[mode]
            plan = band_plan(game_config, mode)
            write_band_records(game_config, mode, plan)
            self.plans[mode] = plan
            spin_mode = plan[-1]["name"] == "0"
            # A bought mode has no "0" fence to take the remaining probability: its most common
            # band does (hr "x").
            free = None if spin_mode else max((f for f in plan if f["name"] != "wincap"), key=lambda f: f["p"])["name"]
            conditions = {}
            for f in plan:
                rtp = f["value"] / cost
                if f["name"] == "wincap":
                    conditions[f["name"]] = ConstructConditions(rtp=rtp, av_win=game_config.wincap, search_conditions=game_config.wincap).return_dict()
                elif f["name"] == "0":
                    conditions[f["name"]] = ConstructConditions(rtp=0, av_win=0, search_conditions=0).return_dict()
                else:
                    hr = "x" if f["name"] == free else 1 / f["p"]
                    conditions[f["name"]] = ConstructConditions(rtp=rtp, hr=hr, search_conditions={"winband": f["name"]}).return_dict()
            total = sum(c["rtp"] for c in conditions.values())
            # The SDK's own input check wants the mode's RTP to five decimals and fences named
            # after the simulation criteria; here the fences are bands and the sum sits RTP_MARGIN
            # under the RTP on purpose (game_weights.py), so it is checked here instead.
            assert abs(total - (game_config.rtp - RTP_MARGIN)) < 1e-6, f"{mode}: fences sum to {total}"
            if spin_mode:
                spins = [50, 100, 200] if cost == 1 else [25, 50, 100]
            else:
                spins = [10, 20, 50]
            opt[mode] = {
                "conditions": conditions,
                "scaling": ConstructScaling([]).return_dict(),
                "parameters": parameters(spins),
                "distribution_bias": ConstructFenceBias(applied_criteria=[], bias_ranges=[], bias_weights=[]).return_dict(),
            }
        self.game_config.opt_params = opt
