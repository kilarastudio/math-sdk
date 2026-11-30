"""Independent checks of the published files.

    uv run python games/keno_chain/verify_books.py

1. Every book's payoutMultiplier equals its lookup row, ids are 0-based and in order.
2. Every book's numbers show its pattern, the pattern follows the rules of the extra balls, and
   its win is recomputed from that pattern and the lucky values with the rules in readme.txt
   (written out again here, not imported from the game).
3. Lucky rounds (3 marked numbers in Calm, Bold, Wild and Chain) carry their share of a mode's
   weight.
4. A real keno draw (40 numbers, random picks, random draw order, random lucky values, a lucky
   round at its share, extra balls while the chain is alive) is simulated for a few modes and
   compared with the exact RTP of the lookup table.
"""

import csv
import io
import json
import os
import random
import sys

import zstandard

sys.path.insert(0, os.path.dirname(__file__))
from game_config import GameConfig  # noqa: E402

LADDER = {0: 1, 1: 1, 2: 2, 3: 3, 4: 5, 5: 10, 6: 15, 7: 25}
SOFT = ("chain", "chainmax")
MAX_EXTRA = 5
VALUES = {2: 10, 3: 6, 5: 3, 10: 1}


def read_books(path):
    with open(path, "rb") as f:
        data = zstandard.ZstdDecompressor().stream_reader(f, read_across_frames=True).read()
    return [json.loads(line) for line in io.StringIO(data.decode()) if line.strip()]


def rule_win(cfg, level, picks, pattern, lucky_values):
    """Win in hundredths of the bet. 0 = miss, 1 = hit, 2 = lucky ball; lucky_values: the values
    of the lucky balls drawn."""
    hits = pattern.count(1)
    if not hits:
        return 0
    peak = run = 0
    for ball in pattern:
        if ball == 1:
            run += 1
        elif ball == 0:
            run = max(0, run - 1) if level in SOFT else 0
        peak = max(peak, run)
    lucky = sum(lucky_values) if lucky_values else 1
    win = cfg.pay_tables[level][picks][hits] * LADDER[min(peak, 7)] * lucky
    return round(min(win, cfg.mode_cap[f"{level}_{picks}"]) * 100)


def run_at(level, pattern):
    run = 0
    for ball in pattern:
        if ball == 1:
            run += 1
        elif ball == 0:
            run = max(0, run - 1) if level in SOFT else 0
    return run


def follows_extra_rule(level, draws, pattern):
    """Extra balls are drawn only while the chain is alive, and end at the first miss or at 5."""
    extra = len(pattern) - draws
    if extra < 0 or extra > MAX_EXTRA:
        return False
    alive = run_at(level, pattern[:draws]) > 0
    if not alive:
        return extra == 0
    if extra == 0:
        return False
    if any(ball == 0 for ball in pattern[draws:-1]):
        return False
    return pattern[-1] == 0 or extra == MAX_EXTRA


def main():
    cfg = GameConfig()
    pub = cfg.publish_path
    exact = {}
    for bm in cfg.bet_modes:
        mode = bm.get_name()
        level, picks, draws, options = cfg.mode_parts(mode)
        base_kilau = cfg.level_kilau[level]
        allowed = {kilau for kilau, _ in options}
        books = read_books(os.path.join(pub, f"books_{mode}.jsonl.zst"))
        with open(os.path.join(pub, f"lookUpTable_{mode}_0.csv"), encoding="UTF-8") as f:
            rows = [tuple(int(x) for x in r) for r in csv.reader(f)]
        assert len(books) == len(rows), mode
        total = paid = kilau_round_weight = extra_weight = 0
        boards = set()
        top = 0
        for i, (book, (sim, weight, cents)) in enumerate(zip(books, rows)):
            assert book["id"] == sim == i, (mode, i, book["id"], sim)
            assert book["payoutMultiplier"] == cents, (mode, i)
            draw = book["events"][0]
            pattern = draw["pattern"]
            assert draw["type"] == "draw" and draw["picks"] == picks and draw["draws"] == draws
            assert draw["extra"] == len(pattern) - draws and follows_extra_rule(level, draws, pattern), (mode, i)
            chosen, marked, numbers, faces = draw["selected"], draw["kilau"], draw["numbers"], draw["kilauValues"]
            assert len(set(chosen)) == picks and len(set(numbers)) == len(numbers) == len(pattern)
            assert len(set(marked)) == len(marked) and len(marked) in allowed and not set(marked) & set(chosen), (mode, i)
            assert len(faces) == len(marked) and all(v in VALUES for v in faces), (mode, i)
            assert draw["kilauRound"] == (len(marked) > base_kilau), (mode, i)
            assert all(1 <= n <= cfg.board_numbers for n in chosen + marked + numbers)
            assert [1 if n in chosen else 2 if n in marked else 0 for n in numbers] == pattern, (mode, i)
            drawn_values = [faces[marked.index(n)] for n in numbers if n in marked]
            assert rule_win(cfg, level, picks, pattern, drawn_values) == cents, (mode, i)
            assert book["events"][-1]["type"] == "finalWin" and book["events"][-1]["amount"] == cents, (mode, i)
            assert cents <= cfg.mode_cap[mode] * 100 and weight > 0
            boards.add((tuple(chosen), tuple(marked), tuple(numbers)))
            total += weight
            paid += weight * cents
            top = max(top, cents)
            kilau_round_weight += weight * draw["kilauRound"]
            extra_weight += weight * (draw["extra"] > 0)
        rounds, out_of = cfg.kilau_round_share if level in cfg.kilau_round_levels else (0, 1)
        # exact where the weights are exact integers, to 1 part in 10^9 where they were scaled
        assert abs(kilau_round_weight * out_of - total * rounds) <= total * 1e-9, (mode, kilau_round_weight, total)
        assert top == cfg.mode_cap[mode] * 100, (mode, top)
        exact[mode] = paid / total / 100 / bm.get_cost()
        assert total < 2**64
        print(f"{mode:12s} {len(books):7,} books, {len(boards):7,} distinct boards, RTP {100 * exact[mode]:.4f}%, "
              f"extra balls in {100 * extra_weight / total:.1f}% of rounds")
    print(f"books and lookup tables agree for {len(exact)} modes")

    random.seed(7)
    board = list(range(1, cfg.board_numbers + 1))
    faces, chances = list(VALUES), list(VALUES.values())
    for mode, rounds in (("calm_4", 3_000_000), ("calm_10", 3_000_000), ("bold_6", 3_000_000), ("wild_8", 3_000_000),
                         ("yolo_10", 3_000_000), ("chain_8", 3_000_000), ("chain_10", 3_000_000), ("chainmax_8", 3_000_000)):
        level, picks, draws, options = cfg.mode_parts(mode)
        counts = [kilau for kilau, _ in options]
        shares = [share for _, share in options]
        cost = cfg.level_cost[level]
        paid = 0
        for _ in range(rounds):
            kilau = random.choices(counts, shares)[0]
            mine = random.sample(board, picks + kilau)
            value_of = {n: random.choices(faces, chances)[0] for n in mine[picks:]}
            mine = set(mine[:picks])
            order = random.sample(board, draws + MAX_EXTRA)
            pattern = [1 if n in mine else 2 if n in value_of else 0 for n in order[:draws]]
            at = draws
            if run_at(level, pattern) > 0:
                while at < draws + MAX_EXTRA:
                    ball = 1 if order[at] in mine else 2 if order[at] in value_of else 0
                    pattern.append(ball)
                    at += 1
                    if ball == 0:
                        break
            drawn_values = [value_of[n] for n in order[:at] if n in value_of]
            paid += rule_win(cfg, level, picks, pattern, drawn_values)
        print(f"{mode}: real draws {100 * paid / rounds / 100 / cost:.3f}% over {rounds:,} rounds, lookup table {100 * exact[mode]:.3f}%")


if __name__ == "__main__":
    main()
