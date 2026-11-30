"""Fast design model for Floppy Rabbit: Flop Wild (5x4 ways, 1,024 ways).

Not SDK code. Draws boards from a Markov-chain reel model (stacks), lets rabbits flop,
evaluates ways, and runs Flop Time sessions. Used to check that the design can land on its
targets before the SDK build.

Symbols: 0-3 H1-H4, 4-7 L1-L4, 8 = W (rabbit), 9 = S (pillow scatter).
"""

import json
import math
import random
import sys
from multiprocessing import Pool

REELS, ROWS = 5, 5
W, S = 98, 99

DEFAULT = {
    # per-way pays for 3/4/5 of a kind (multiples of 0.1)
    "pay": [
        [0.5, 1.5, 4.0],   # H1
        [0.4, 1.0, 2.5],   # H2
        [0.3, 0.8, 2.0],   # H3
        [0.2, 0.6, 1.5],   # H4
        [0.1, 0.3, 0.8],   # L1
        [0.1, 0.3, 0.6],   # L2
        [0.1, 0.2, 0.5],   # L3
        [0.1, 0.2, 0.4],   # L4
    ],
    "sym_w": [5, 6, 7, 8, 11, 12, 13, 14],
    "rho": [0.45, 0.45, 0.45, 0.45, 0.35, 0.35, 0.35, 0.35],  # chance a cell repeats the one above
    "base_w_rabbit": [0, 3.0, 3.0, 3.0, 3.0],   # rabbit weight per reel (reel 1 never)
    "base_w_scatter": [2.2, 2.2, 2.2, 2.2, 2.2],
    "fs_w_rabbit": [0, 2.0, 2.0, 2.0, 2.0],
    "fs_w_scatter": [1.4, 1.4, 1.4, 1.4, 1.4],
    "big_flop": 0.25,            # share of flops that cover 3 cells
    "fs_spins": 10,
    "retrigger_spins": 5,
    "start_rabbits": {3: 1, 4: 2, 5: 3},
    "wincap": 25000.0,
}

# Configuration the design sheet (MATH.md, 2026-11-28) was read from. DEFAULT above is the first
# guess that showed a 5x5 board with 8 symbols is far too generous; FINAL overrides it.
FINAL = {
    "rows": 4,
    "pay": [
        [0.2, 0.5, 1.0],  # H1
        [0.2, 0.4, 0.8],  # H2
        [0.1, 0.3, 0.6],  # H3
        [0.1, 0.2, 0.5],  # H4
        [0.1, 0.2, 0.4],  # L1
        [0.1, 0.2, 0.3],  # L2
        [0.1, 0.2, 0.3],  # L3
        [0.1, 0.2, 0.3],  # L4
    ],
    "base_w_rabbit": [0, 1.0, 1.0, 1.0, 1.0],
    "base_w_scatter": [2.05] * 5,
    "big_flop": 0.2,
    "mult_rule": "double",       # Fluffle = 2^(rabbits asleep - 1)
    "mult_cap": 256,
    "guarantee_spin": 5,         # never alone: a lone rabbit gets company by free spin 5
    "guarantee_alone_only": True,
    "fs_w_rabbit": [0, 0.06, 0.06, 0.06, 0.06],
    "fs_rho_w": 0.5,             # rabbits arrive in clumps in Flop Time
    "fs_w_scatter": [3] * 5,
    "fs_rho": [0.55, 0.55, 0.55, 0.55, 0.45, 0.45, 0.45, 0.45],
}


def draw_reel(rng, sym_w, rho, w_rabbit, w_scatter, fixed=None, rows=5, rho_w=0.0):
    """One reel window of ROWS cells. fixed: dict row -> symbol already there (sticky)."""
    weights = list(sym_w) + [w_rabbit, w_scatter]
    ids = list(range(len(sym_w))) + [W, S]
    total = sum(weights)
    col = []
    has_s = False
    prev = None
    for row in range(rows):
        if fixed and row in fixed:
            col.append(fixed[row])
            prev = None
            continue
        if prev is not None and prev < W and rng.random() < rho[prev]:
            sym = prev
        elif prev == W and rng.random() < rho_w:
            sym = W
        else:
            while True:
                x = rng.random() * total
                acc = 0.0
                for sym, wt in zip(ids, weights):
                    acc += wt
                    if x < acc:
                        break
                if sym == S and has_s:
                    continue
                break
        if sym == S:
            has_s = True
        col.append(sym)
        prev = sym
    return col


def flop(rng, board, body, reel, row, big_flop):
    """Rabbit at (reel,row) falls left or right. Marks body cells as W. Returns length."""
    lengths = [3, 2] if rng.random() < big_flop else [2, 3]
    for length in lengths:
        options = []
        for direction in (-1, 1):
            cells = [reel + direction * k for k in range(1, length)]
            if all(1 <= c <= 4 and board[c][row] != S and (c, row) not in body and board[c][row] != W for c in cells):
                options.append(cells)
        if options:
            cells = rng.choice(options)
            for c in cells:
                board[c][row] = W
                body.add((c, row))
            body.add((reel, row))
            return length
    body.add((reel, row))
    return 1


def eval_ways(board, pay, mult):
    total = 0.0
    seen = set()
    for s in board[0]:
        if s >= W or s in seen:
            continue
        seen.add(s)
        ways_all = 1
        ways_plain = 1
        kind = 0
        for i in range(REELS):
            col = board[i]
            sc = col.count(s)
            wc = col.count(W)
            c = sc + wc
            if c == 0:
                break
            kind += 1
            ways_all *= c
            ways_plain *= sc
        if kind >= 3:
            p = pay[s][kind - 3]
            total += p * (ways_plain + mult * (ways_all - ways_plain))
    return total


def base_spin(rng, cfg):
    board = [draw_reel(rng, cfg["sym_w"], cfg["rho"], cfg["base_w_rabbit"][r], cfg["base_w_scatter"][r], None, cfg.get("rows", 5)) for r in range(REELS)]
    body = set()
    rabbits = [(r, y) for r in range(1, REELS) for y in range(cfg.get("rows", 5)) if board[r][y] == W]
    for (r, y) in rabbits:
        if (r, y) in body:
            continue
        flop(rng, board, body, r, y, cfg["big_flop"])
    win = eval_ways(board, cfg["pay"], 1)
    scat = sum(col.count(S) for col in board)
    return win, scat, len(rabbits)


def place_start_rabbits(rng, cfg, n, body):
    """Start rabbits on an empty board (cells only W or empty)."""
    board = [[-1] * cfg.get("rows", 5) for _ in range(REELS)]
    for (c, y) in body:
        board[c][y] = W
    placed = 0
    tries = 0
    while placed < n and tries < 200:
        tries += 1
        r = rng.randint(1, 4)
        y = rng.randint(0, cfg.get("rows", 5) - 1)
        if (r, y) in body:
            continue
        board[r][y] = W
        flop(rng, board, body, r, y, cfg["big_flop"])
        placed += 1
    return placed


def free_session(rng, cfg, scatters, stats=None):
    body = set()
    asleep = place_start_rabbits(rng, cfg, cfg["start_rabbits"][min(scatters, 5)], body)
    start_n = asleep
    spins_left = cfg["fs_spins"]
    total = 0.0
    played = 0
    while spins_left > 0:
        spins_left -= 1
        played += 1
        fixed_by_reel = [{y: W for (c, y) in body if c == r} for r in range(REELS)]
        board = [draw_reel(rng, cfg.get("fs_sym_w", cfg["sym_w"]), cfg.get("fs_rho", cfg["rho"]), cfg["fs_w_rabbit"][r], cfg["fs_w_scatter"][r], fixed_by_reel[r], cfg.get("rows", 5), cfg.get("fs_rho_w", 0.0)) for r in range(REELS)]
        new = [(r, y) for r in range(1, REELS) for y in range(cfg.get("rows", 5)) if board[r][y] == W and (r, y) not in body]
        g = cfg.get("guarantee_spin")
        if g and played == g and asleep == start_n and (asleep == 1 or not cfg.get("guarantee_alone_only")) and not new:
            free = [(r, y) for r in range(1, REELS) for y in range(cfg.get("rows", 5)) if (r, y) not in body and board[r][y] != S]
            if free:
                r, y = rng.choice(free)
                board[r][y] = W
                new = [(r, y)]
        for (r, y) in new:
            if (r, y) in body:
                continue
            flop(rng, board, body, r, y, cfg["big_flop"])
            asleep += 1
        if cfg.get("mult_rule") == "double":
            mult = min(2 ** (max(asleep, 1) - 1), cfg.get("mult_cap", 1024))
        elif cfg.get("mult_rule") == "ladder":
            lad = cfg["ladder"]
            mult = lad[min(max(asleep, 1), len(lad)) - 1]
        else:
            mult = max(asleep, 1)
        win = eval_ways(board, cfg.get("fs_pay", cfg["pay"]), mult)
        total += win
        if sum(col.count(S) for col in board) >= 3:
            spins_left += cfg["retrigger_spins"]
            if stats is not None:
                stats["retrig"] = stats.get("retrig", 0) + 1
        if total >= cfg["wincap"]:
            total = cfg["wincap"]
            break
    if stats is not None:
        stats["asleep"] = asleep
        stats["cells"] = len(body)
        stats["played"] = played
    return min(total, cfg["wincap"])


def worker_base(args):
    seed, n, cfg = args
    rng = random.Random(seed)
    out = {"n": n, "win_sum": 0.0, "win_sq": 0.0, "hits": 0, "trig": {3: 0, 4: 0, 5: 0},
           "rabbit_spins": 0, "rabbit_win": 0.0, "below_bet": 0}
    for _ in range(n):
        win, scat, nr = base_spin(rng, cfg)
        if win > 0:
            out["hits"] += 1
            if win < 1:
                out["below_bet"] += 1
        if nr:
            out["rabbit_spins"] += 1
            out["rabbit_win"] += win
        out["win_sum"] += win
        out["win_sq"] += win * win
        if scat >= 3:
            out["trig"][min(scat, 5)] += 1
    return out


def worker_fs(args):
    seed, n, cfg, scat = args
    rng = random.Random(seed)
    wins = []
    asleep = []
    retrig = 0
    for _ in range(n):
        st = {}
        wins.append(free_session(rng, cfg, scat, st))
        asleep.append(st["asleep"])
        retrig += 1 if st.get("retrig") else 0
    return wins, asleep, retrig


def summarize_fs(wins):
    wins = sorted(wins)
    n = len(wins)
    mean = sum(wins) / n
    std = math.sqrt(sum((w - mean) ** 2 for w in wins) / n)
    pct = lambda q: wins[min(n - 1, int(q * n))]
    bands = {}
    for lo in (1000, 5000, 10000, 25000):
        bands[f">={lo}"] = sum(1 for w in wins if w >= lo) / n
    return {"mean": round(mean, 2), "std": round(std, 1), "median": round(pct(0.5), 1),
            "p10": round(pct(0.1), 1), "p90": round(pct(0.9), 1), "p99": round(pct(0.99), 1), **bands}


def run(cfg, n_base=400_000, n_fs=20_000, procs=8):
    with Pool(procs) as pool:
        chunks = [(1000 + i, n_base // procs, cfg) for i in range(procs)]
        parts = pool.map(worker_base, chunks)
        fs = {}
        for scat in (3, 4, 5):
            chunks = [(5000 + 100 * scat + i, n_fs // procs, cfg, scat) for i in range(procs)]
            res = pool.map(worker_fs, chunks)
            wins = [w for r in res for w in r[0]]
            asleep = [a for r in res for a in r[1]]
            fs[scat] = (wins, asleep, sum(r[2] for r in res) / len(wins))
    n = sum(p["n"] for p in parts)
    ws = sum(p["win_sum"] for p in parts)
    wq = sum(p["win_sq"] for p in parts)
    hits = sum(p["hits"] for p in parts)
    trig = {k: sum(p["trig"][k] for p in parts) for k in (3, 4, 5)}
    below = sum(p["below_bet"] for p in parts)
    rab = sum(p["rabbit_spins"] for p in parts)
    rabw = sum(p["rabbit_win"] for p in parts)
    trig_total = sum(trig.values())
    base_rtp = ws / n
    fs_means = {k: sum(fs[k][0]) / len(fs[k][0]) for k in fs}
    mix = {k: trig[k] / trig_total for k in trig} if trig_total else {}
    fs_avg = sum(mix[k] * fs_means[k] for k in mix) if mix else 0
    fs_every = n / trig_total if trig_total else float("inf")
    fs_rtp = fs_avg / fs_every
    # overall std for base mode (approx: base-only variance + feature variance as compound)
    e2_base = wq / n
    e2_fs = sum(mix[k] * sum(w * w for w in fs[k][0]) / len(fs[k][0]) for k in mix) / fs_every
    mean_tot = base_rtp + fs_rtp
    std_tot = math.sqrt(e2_base + e2_fs - mean_tot ** 2)
    # tail of base mode from feature
    p_ge = {}
    for lo in (1000, 5000, 10000, 25000):
        p = sum(mix[k] * sum(1 for w in fs[k][0] if w >= lo) / len(fs[k][0]) for k in mix) / fs_every
        p_ge[lo] = (1 / p) if p > 0 else None
    return {
        "base_rtp_no_fs": round(base_rtp, 4),
        "hit_rate": round(hits / n, 4),
        "below_bet_of_hits": round(below / hits, 3) if hits else None,
        "rabbit_spin_share": round(rab / n, 4),
        "rabbit_rtp": round(rabw / n, 4),
        "fs_every": round(fs_every, 1),
        "fs_mix": {k: round(v, 4) for k, v in mix.items()},
        "fs_means": {k: round(v, 1) for k, v in fs_means.items()},
        "fs_avg_natural": round(fs_avg, 1),
        "fs_rtp": round(fs_rtp, 4),
        "total_rtp": round(mean_tot, 4),
        "std_base_mode": round(std_tot, 1),
        "base_mode_1_in": {k: (round(v) if v else None) for k, v in p_ge.items()},
        "fs3": summarize_fs(fs[3][0]),
        "fs4": summarize_fs(fs[4][0]),
        "fs5": summarize_fs(fs[5][0]),
        "asleep_end_fs3": round(sum(fs[3][1]) / len(fs[3][1]), 2),
        "asleep_dist_fs3": {k: round(sum(1 for a in fs[3][1] if a == k) / len(fs[3][1]), 3) for k in range(1, 9)},
        "retrigger_fs3": round(fs[3][2], 3),
        "fs3_pays_back_100": round(sum(1 for w in fs[3][0] if w >= 100) / len(fs[3][0]), 3),
    }


def buy_metrics(cfg, sessions=300_000, procs=12):
    """Bought Flop Time per pillow count: price = mean / RTP and what a buyer gets back."""
    out = {}
    with Pool(procs) as pool:
        for scat in (3, 4, 5):
            res = pool.map(worker_fs, [(900 + scat * 50 + i, sessions // procs, cfg, scat) for i in range(procs)])
            ws = sorted(w for r in res for w in r[0])
            n = len(ws)
            mean = sum(ws) / n
            price = mean / 0.967
            out[scat] = {
                "mean": round(mean, 1), "price": round(price),
                "pays_back": round(sum(w >= price for w in ws) / n, 3),
                "median_of_price": round(ws[n // 2] / price, 3),
                "below_tenth": round(sum(w < price / 10 for w in ws) / n, 3),
                "p5k": round(sum(w >= 5000 for w in ws) / n, 5),
                "p10k": round(sum(w >= 10000 for w in ws) / n, 5),
                "p25k": round(sum(w >= 25000 for w in ws) / n, 5),
            }
    return out


if __name__ == "__main__":
    # python3 design_model.py [overrides-json] [base spins] [sessions per pillow count] [--buys]
    cfg = dict(DEFAULT)
    cfg.update(FINAL)
    if "--buys" in sys.argv:
        print(json.dumps(buy_metrics(cfg), indent=1))
        sys.exit(0)
    if len(sys.argv) > 1:
        cfg.update(json.loads(sys.argv[1]))
    nb = int(sys.argv[2]) if len(sys.argv) > 2 else 400_000
    nf = int(sys.argv[3]) if len(sys.argv) > 3 else 20_000
    print(json.dumps(run(cfg, nb, nf), indent=1))
