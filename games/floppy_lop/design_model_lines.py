"""Fast design model for Floppy Lop, third design (2026-12-02): 5x5, 15 lines, numbered rabbits.

Not SDK code. Draws boards from a stacked-reel model, lets rabbits flop sideways, pays 15 lines
and runs Flop Time sessions. Used to check that the design can land on its targets before the
SDK build. The earlier ways model is design_model.py.

Rules modelled:
- 5 reels x 5 rows, 15 fixed lines, left to right from reel 1, 3+ of a kind. Pays are multiples
  of the total bet.
- Rabbit (wild) lands on reels 2-5 and flops left or right over 2 cells (Flop) or 3 cells
  (Big Flop), never onto reel 1, a pillow or another rabbit. Every rabbit carries a number.
  A line win that crosses rabbits is multiplied by the sum of their numbers (each rabbit once).
- Flop Time: rabbits stay asleep with their numbers. Fluffle: every new rabbit that falls asleep
  doubles the number of every rabbit already asleep.

Symbols: 0-3 H1-H4, 4-7 L1-L4, W rabbit, S pillow.
"""

import json
import math
import random
import sys
from multiprocessing import Pool

REELS, ROWS = 5, 5
W, S = 98, 99

LINES = [
    [0, 0, 0, 0, 0], [1, 1, 1, 1, 1], [2, 2, 2, 2, 2], [3, 3, 3, 3, 3], [4, 4, 4, 4, 4],
    [0, 1, 2, 1, 0], [4, 3, 2, 3, 4], [1, 2, 3, 2, 1], [3, 2, 1, 2, 3], [2, 1, 0, 1, 2],
    [2, 3, 4, 3, 2], [0, 0, 1, 0, 0], [4, 4, 3, 4, 4], [1, 0, 0, 0, 1], [3, 4, 4, 4, 3],
]

CFG = {
    # line pays for 3/4/5 of a kind, in total bets (multiples of 0.1)
    "pay": [
        [1.2, 4.0, 12.0],  # H1
        [0.8, 2.5, 8.0],   # H2
        [0.6, 2.0, 5.0],   # H3
        [0.5, 1.2, 4.0],   # H4
        [0.3, 0.6, 2.0],   # L1
        [0.2, 0.6, 1.5],   # L2
        [0.2, 0.5, 1.2],   # L3
        [0.2, 0.5, 1.2],   # L4
    ],
    "sym_w": [5, 6, 7, 8, 11, 12, 13, 14],
    "rho": [0.45, 0.45, 0.45, 0.45, 0.35, 0.35, 0.35, 0.35],  # chance a cell repeats the one above
    "base_w_rabbit": [0, 0.65, 0.65, 0.65, 0.65],
    "base_w_scatter": [1.63] * 5,
    "big_flop": 0.2,
    # number a rabbit lands with: value -> weight
    "num_flop": {2: 66, 3: 18, 5: 9, 10: 4, 25: 1.6, 50: 0.9, 100: 0.5},
    "num_big": {3: 52, 5: 26, 10: 13, 25: 5.5, 50: 2.2, 100: 1.3},
    "fs_num_flop": {2: 92.3, 3: 4, 5: 2, 25: 0.7, 50: 0.5, 100: 0.38, 250: 0.08, 500: 0.04},
    "fs_num_big": {2: 62, 3: 23.5, 5: 9.5, 25: 2, 50: 1.4, 100: 1.15, 250: 0.3, 500: 0.15},
    "num_cap": 5000,
    "fs_spins": 7,
    "spin_per_rabbit": 1,                 # every new rabbit in Flop Time adds one spin
    "retrigger_spins": 5,
    "start_rabbits": {3: 1, 4: 2, 5: 3},
    "start_min": {3: 2, 4: 2, 5: 2},
    # numbers of the rabbits already asleep when Super (4 pillows) and Epic (5) start
    "start_num": {4: {5: 40, 10: 35, 25: 20, 50: 5}, 5: {10: 50, 25: 35, 50: 15}},
    "fs_w_rabbit": [0, 0.13, 0.13, 0.13, 0.13],
    "fs_w_scatter": [1.4] * 5,
    "guarantee_spin": 3,                  # never alone: a lone rabbit gets company by free spin 3
    "wincap": 50000.0,
}


def pick(rng, table, floor=0):
    items = [(int(v), w) for v, w in table.items() if int(v) >= floor]
    if not items:
        return floor
    x = rng.random() * sum(w for _, w in items)
    for v, w in items:
        x -= w
        if x < 0:
            return v
    return items[-1][0]


def draw_reel(rng, sym_w, rho, w_rabbit, w_scatter, fixed=None):
    weights = list(sym_w) + [w_rabbit, w_scatter]
    ids = list(range(len(sym_w))) + [W, S]
    total = sum(weights)
    col, has_s, prev = [], False, None
    for row in range(ROWS):
        if fixed and row in fixed:
            col.append(W)
            prev = None
            continue
        if prev is not None and prev < W and rng.random() < rho[prev]:
            sym = prev
        else:
            while True:
                x = rng.random() * total
                for sym, wt in zip(ids, weights):
                    x -= wt
                    if x < 0:
                        break
                if sym == S and has_s:
                    continue
                break
        if sym == S:
            has_s = True
        col.append(sym)
        prev = sym
    return col


def flop(rng, board, body, rabbit_id, reel, row, big_flop):
    """Rabbit at (reel,row) falls left or right. body: cell -> rabbit id. Returns length."""
    lengths = [3, 2] if rng.random() < big_flop else [2]
    body[(reel, row)] = rabbit_id
    for length in lengths:
        options = []
        for direction in (-1, 1):
            cells = [reel + direction * k for k in range(1, length)]
            if all(1 <= c <= 4 and board[c][row] not in (S, W) and (c, row) not in body for c in cells):
                options.append(cells)
        if options:
            for c in rng.choice(options):
                board[c][row] = W
                body[(c, row)] = rabbit_id
            return length
    return 1


def eval_lines(board, body, nums, pay):
    total = 0.0
    for line in LINES:
        sym = board[0][line[0]]
        if sym >= W:
            continue
        kind = 1
        crossed = set()
        for i in range(1, REELS):
            cell = board[i][line[i]]
            if cell == sym:
                kind += 1
            elif cell == W:
                kind += 1
                crossed.add(body[(i, line[i])])
            else:
                break
        if kind >= 3:
            mult = sum(nums[r] for r in crossed) if crossed else 1
            total += pay[sym][kind - 3] * mult
    return total


def land_rabbits(rng, cfg, board, body, nums, fs):
    """Flop every rabbit that landed this spin. Returns number of new rabbits."""
    new = [(r, y) for r in range(1, REELS) for y in range(ROWS) if board[r][y] == W and (r, y) not in body]
    count = 0
    for (r, y) in new:
        if (r, y) in body:
            continue
        rid = len(nums)
        if fs:
            for k in range(len(nums)):
                nums[k] = min(nums[k] * 2, cfg["num_cap"])
        length = flop(rng, board, body, rid, r, y, cfg["big_flop"])
        table = cfg[("fs_" if fs else "") + ("num_big" if length == 3 else "num_flop")]
        nums.append(pick(rng, table))
        count += 1
    return count


def base_spin(rng, cfg):
    board = [draw_reel(rng, cfg["sym_w"], cfg["rho"], cfg["base_w_rabbit"][r], cfg["base_w_scatter"][r]) for r in range(REELS)]
    body, nums = {}, []
    n = land_rabbits(rng, cfg, board, body, nums, False)
    win = eval_lines(board, body, nums, cfg["pay"])
    scat = sum(col.count(S) for col in board)
    return win, scat, n


def free_session(rng, cfg, scatters, stats=None):
    scatters = min(scatters, 5)
    body, nums = {}, []
    board = [[-1] * ROWS for _ in range(REELS)]
    tries = 0
    while len(nums) < cfg["start_rabbits"][scatters] and tries < 200:
        tries += 1
        r, y = rng.randint(1, 4), rng.randint(0, ROWS - 1)
        if (r, y) in body:
            continue
        board[r][y] = W
        rid = len(nums)
        length = flop(rng, board, body, rid, r, y, cfg["big_flop"])
        table = cfg.get("start_num", {}).get(scatters)
        if table:
            nums.append(pick(rng, table))
        else:
            nums.append(pick(rng, cfg["fs_num_big" if length == 3 else "fs_num_flop"], cfg["start_min"][scatters]))
    start_n = len(nums)
    spins_left, played, total = cfg["fs_spins"], 0, 0.0
    while spins_left > 0:
        spins_left -= 1
        played += 1
        fixed = [{y for (c, y) in body if c == r} for r in range(REELS)]
        board = [draw_reel(rng, cfg.get("fs_sym_w", cfg["sym_w"]), cfg.get("fs_rho", cfg["rho"]), cfg["fs_w_rabbit"][r], cfg["fs_w_scatter"][r], fixed[r]) for r in range(REELS)]
        g = cfg.get("guarantee_spin")
        has_new = any(board[r][y] == W and (r, y) not in body for r in range(1, REELS) for y in range(ROWS))
        if g and played == g and len(nums) == 1 and start_n == 1 and not has_new:
            free = [(r, y) for r in range(1, REELS) for y in range(ROWS) if (r, y) not in body and board[r][y] != S]
            if free:
                r, y = rng.choice(free)
                board[r][y] = W
        spins_left += cfg.get("spin_per_rabbit", 0) * land_rabbits(rng, cfg, board, body, nums, True)
        total += eval_lines(board, body, nums, cfg.get("fs_pay", cfg["pay"]))
        if sum(col.count(S) for col in board) >= 3:
            spins_left += cfg["retrigger_spins"]
        if total >= cfg["wincap"]:
            total = cfg["wincap"]
            break
    if stats is not None:
        stats["asleep"] = len(nums)
        stats["top"] = max(nums) if nums else 0
    return total


def worker_base(args):
    seed, n, cfg = args
    rng = random.Random(seed)
    out = {"n": n, "s": 0.0, "q": 0.0, "hits": 0, "trig": {3: 0, 4: 0, 5: 0}, "rab": 0, "rabw": 0.0, "below": 0, "big": {20: 0, 100: 0, 1000: 0}}
    for _ in range(n):
        win, scat, nr = base_spin(rng, cfg)
        if win > 0:
            out["hits"] += 1
            if win < 1:
                out["below"] += 1
        for k in out["big"]:
            if win >= k:
                out["big"][k] += 1
        if nr:
            out["rab"] += 1
            out["rabw"] += win
        out["s"] += win
        out["q"] += win * win
        if scat >= 3:
            out["trig"][min(scat, 5)] += 1
    return out


def worker_fs(args):
    seed, n, cfg, scat = args
    rng = random.Random(seed)
    wins, asleep, top = [], [], []
    for _ in range(n):
        st = {}
        wins.append(free_session(rng, cfg, scat, st))
        asleep.append(st["asleep"])
        top.append(st["top"])
    return wins, asleep, top


def summarize(wins, price=None):
    wins = sorted(wins)
    n = len(wins)
    mean = sum(wins) / n
    price = price or mean / 0.967
    pct = lambda q: wins[min(n - 1, int(q * n))]
    out = {"mean": round(mean, 1), "price": round(price, 1), "median_of_price": round(pct(0.5) / price, 2),
           "pays_back": round(sum(w >= price for w in wins) / n, 3),
           "below_tenth": round(sum(w < price / 10 for w in wins) / n, 3),
           "p90": round(pct(0.9), 1), "p99": round(pct(0.99), 1)}
    for lo in (1000, 5000, 10000, 50000):
        k = sum(1 for w in wins if w >= lo)
        out[f"1in_{lo}"] = round(n / k) if k else None
    return out


def run(cfg, n_base=400_000, n_fs=40_000, procs=10):
    with Pool(procs) as pool:
        parts = pool.map(worker_base, [(1000 + i, n_base // procs, cfg) for i in range(procs)])
        fs = {}
        for scat in (3, 4, 5):
            res = pool.map(worker_fs, [(5000 + 100 * scat + i, n_fs // procs, cfg, scat) for i in range(procs)])
            fs[scat] = ([w for r in res for w in r[0]], [a for r in res for a in r[1]], [t for r in res for t in r[2]])
    n = sum(p["n"] for p in parts)
    tot = lambda k: sum(p[k] for p in parts)
    trig = {k: sum(p["trig"][k] for p in parts) for k in (3, 4, 5)}
    tt = sum(trig.values())
    base_rtp = tot("s") / n
    mix = {k: trig[k] / tt for k in trig}
    means = {k: sum(fs[k][0]) / len(fs[k][0]) for k in fs}
    fs_avg = sum(mix[k] * means[k] for k in mix)
    every = n / tt
    fs_rtp = fs_avg / every
    e2 = tot("q") / n + sum(mix[k] * sum(w * w for w in fs[k][0]) / len(fs[k][0]) for k in mix) / every
    total = base_rtp + fs_rtp
    tail = {}
    for lo in (1000, 5000, 10000, 50000):
        p = sum(mix[k] * sum(1 for w in fs[k][0] if w >= lo) / len(fs[k][0]) for k in mix) / every
        tail[lo] = round(1 / p) if p else None
    dist = lambda xs, keys: {k: round(sum(1 for a in xs if a == k) / len(xs), 3) for k in keys}
    return {
        "base_rtp_no_fs": round(base_rtp, 4), "hit": round(tot("hits") / n, 4),
        "below_bet_of_hits": round(tot("below") / tot("hits"), 3),
        "rabbit_every": round(n / tot("rab"), 1), "rabbit_rtp": round(tot("rabw") / n, 4),
        "base_big_1in": {k: round(n / max(1, sum(p["big"][k] for p in parts))) for k in (20, 100, 1000)},
        "fs_every": round(every, 1), "fs_mix": {k: round(v, 4) for k, v in mix.items()},
        "fs_avg": round(fs_avg, 1), "fs_rtp": round(fs_rtp, 4), "total_rtp": round(total, 4),
        "std": round(math.sqrt(e2 - total ** 2), 1), "tail_1in": tail,
        "e2_base_spins": round(tot("q") / n, 1), "e2_flop_time": round(e2 - tot("q") / n, 1),
        "fs3": summarize(fs[3][0]), "fs4": summarize(fs[4][0]), "fs5": summarize(fs[5][0]),
        "asleep_fs3": dist(fs[3][1], range(1, 8)),
        "top_number_fs3": {f">={k}": round(sum(1 for t in fs[3][2] if t >= k) / len(fs[3][2]), 3) for k in (5, 10, 25, 50, 100, 500)},
    }


if __name__ == "__main__":
    # python3 design_model_lines.py [overrides-json] [base spins] [sessions per pillow count]
    cfg = dict(CFG)
    if len(sys.argv) > 1:
        cfg.update(json.loads(sys.argv[1]))
    nb = int(sys.argv[2]) if len(sys.argv) > 2 else 400_000
    nf = int(sys.argv[3]) if len(sys.argv) > 3 else 40_000
    print(json.dumps(run(cfg, nb, nf)))
