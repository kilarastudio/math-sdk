"""Counters the standard files do not hold, read from the published books and their weights.

Usage (from the math-sdk root):
    uv run python games/floppy_lop/analyze_books.py [mode ...]

Per mode, weighted by the published lookup table:
* base spins with a rabbit, their average win and their share of the base game's RTP;
* the share of falls that are Big Flops;
* for rounds with Flop Time: spins played, retriggers, how often never alone brought the second
  rabbit, rabbits asleep and the highest number at the end, cells covered at the end, the share
  of the feature's win paid on lines that cross a rabbit, sessions under a tenth of the mode's
  cost, and the share of sessions and of RTP by rabbits at the end and by highest number.
Writes library/book_stats.json, which MATH.md quotes.
"""

import csv
import io
import json
import os
import sys

import zstandard as zstd

HERE = os.path.dirname(os.path.abspath(__file__))
PUBLISH = os.path.join(HERE, "library", "publish_files")


def read_weights(mode: dict) -> dict:
    weights = {}
    with open(os.path.join(PUBLISH, mode["weights"]), encoding="UTF-8") as f:
        for sim, weight, _ in csv.reader(f):
            weights[int(sim)] = int(weight)
    total = sum(weights.values())
    return {sim: w / total for sim, w in weights.items()}


def analyze(mode: dict) -> dict:
    probs = read_weights(mode)
    cost = float(mode["cost"])
    acc = {
        "rtp": 0.0, "base_win": 0.0, "rabbit_spin": 0.0, "rabbit_win": 0.0, "flops": 0.0, "big": 0.0,
        "fs_p": 0.0, "fs_win": 0.0, "fs_wild_win": 0.0, "spins": 0.0, "retrig": 0.0, "never_alone": 0.0,
        "cells": 0.0, "under_tenth": 0.0,
    }
    by_rabbits = {}
    by_top = {}
    with open(os.path.join(PUBLISH, mode["events"]), "rb") as raw:
        reader = io.TextIOWrapper(zstd.ZstdDecompressor().stream_reader(raw, read_across_frames=True), encoding="UTF-8")
        for line in reader:
            book = json.loads(line)
            p = probs[book["id"]]
            payout = book["payoutMultiplier"] / 100
            acc["rtp"] += p * payout
            gametype = "basegame"
            base_rabbit = False
            fs = False
            rabbits = 0
            top = 0
            cells = 0
            fs_win = wild_win = 0.0
            retrig = False
            spins = 0
            for e in book["events"]:
                t = e["type"]
                if t == "reveal":
                    gametype = e["gameType"]
                elif t == "rabbitFlop":
                    acc["flops"] += p
                    acc["big"] += p * e["bigFlop"]
                    if gametype == "basegame":
                        base_rabbit = True
                    else:
                        rabbits = len(e["numbers"])
                        top = max(e["numbers"])
                        cells += 1 + len(e["cells"])
                        acc["never_alone"] += p * e["guaranteed"]
                elif t == "rabbitsEnter":
                    fs = True
                    rabbits = len(e["rabbits"])
                    top = max(r["number"] for r in e["rabbits"])
                    cells = sum(len(r["cells"]) for r in e["rabbits"])
                elif t == "winInfo":
                    win = e["totalWin"] / 100
                    if gametype == "basegame":
                        acc["base_win"] += p * win
                        if base_rabbit:
                            acc["rabbit_win"] += p * win
                    else:
                        fs_win += win
                        wild_win += sum(w["win"] / 100 for w in e["wins"] if w["meta"]["rabbits"])
                elif t == "freeSpinRetrigger":
                    retrig = True
                elif t == "updateFreeSpin":
                    spins = e["amount"]
            acc["rabbit_spin"] += p * base_rabbit
            if fs:
                acc["fs_p"] += p
                acc["fs_win"] += p * fs_win
                acc["fs_wild_win"] += p * wild_win
                acc["spins"] += p * spins
                acc["retrig"] += p * retrig
                acc["cells"] += p * cells
                acc["under_tenth"] += p * (payout < cost / 10)
                b = by_rabbits.setdefault(rabbits, [0.0, 0.0])
                b[0] += p
                b[1] += p * payout
                band = next(t for t in (500, 100, 25, 10, 5, 0) if top >= t)
                b = by_top.setdefault(band, [0.0, 0.0])
                b[0] += p
                b[1] += p * payout
    fs_p = acc["fs_p"] or 1.0
    out = {
        "rtp": round(acc["rtp"] / cost, 5),
        "base_spins_with_rabbit_1_in": round(1 / acc["rabbit_spin"], 2) if acc["rabbit_spin"] else None,
        "rabbit_share_of_base_rtp": round(acc["rabbit_win"] / acc["base_win"], 4) if acc["base_win"] else None,
        "big_flop_share": round(acc["big"] / acc["flops"], 4) if acc["flops"] else None,
    }
    if acc["fs_p"]:
        out.update(
            {
                "feature_spins": round(acc["spins"] / fs_p, 2),
                "feature_retriggered": round(acc["retrig"] / fs_p, 4),
                "never_alone_used": round(acc["never_alone"] / fs_p, 4),
                "cells_at_end": round(acc["cells"] / fs_p, 2),
                "feature_win_through_rabbits": round(acc["fs_wild_win"] / acc["fs_win"], 4) if acc["fs_win"] else None,
                "feature_under_tenth_of_cost": round(acc["under_tenth"] / fs_p, 4),
                "rabbits_at_end": {
                    str(k): {"sessions": round(v[0] / fs_p, 5), "rtp_share": round(v[1] / acc["rtp"], 4) if acc["rtp"] else None}
                    for k, v in sorted(by_rabbits.items())
                },
                "top_number_at_end": {
                    f">={k}": {"sessions": round(v[0] / fs_p, 5), "rtp_share": round(v[1] / acc["rtp"], 4) if acc["rtp"] else None}
                    for k, v in sorted(by_top.items())
                },
            }
        )
    return out


if __name__ == "__main__":
    wanted = sys.argv[1:]
    index = json.load(open(os.path.join(PUBLISH, "index.json"), encoding="UTF-8"))
    result = {}
    for mode in index["modes"]:
        if wanted and mode["name"] not in wanted:
            continue
        result[mode["name"]] = analyze(mode)
        print(mode["name"], json.dumps(result[mode["name"]], indent=1))
    with open(os.path.join(HERE, "library", "book_stats.json"), "w", encoding="UTF-8") as f:
        json.dump(result, f, indent=1)
