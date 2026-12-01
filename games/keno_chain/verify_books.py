"""Independent checks of the published files.

    uv run python games/keno_chain/verify_books.py

1. Every book's payoutMultiplier equals its lookup row, ids are 0-based and in order.
2. Every book's numbers show its pattern, the pattern follows the rules of the extra balls, and
   its win is recomputed from that pattern and the lucky values with the rules in readme.txt
   (written out again here, not imported from the game).
3. Lucky rounds (3 marked numbers in Calm, Bold, Wild and Chain) carry their share of a mode's
   weight.
4. Bonus levels (five draws with a carried chain): every draw is recomputed from its numbers, the
   chain and the total are followed draw by draw, and the weighted share of every number of hits
   per draw is compared with a real draw's.
5. A real keno draw (40 numbers, random picks, random draw order, random lucky values, a lucky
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
SOFT = ()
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


# Bonus levels, as readme.txt states them
BONUS = ("chain", "chainmax")
BONUS_LADDER = [1, 2, 3, 5, 10, 25, 50, 100]
BONUS_STEP = 3
BONUS_START = {"chain": 0, "chainmax": 6}
BONUS_LUCKY = {"chain": 1, "chainmax": 3}
BONUS_DRAWS, BONUS_BALLS = 5, 10


def bonus_draw_win(cfg, level, picks, links_after, hits, lucky_values):
    """A draw's win in hundredths of the base bet."""
    lucky = sum(lucky_values) if lucky_values else 1
    return round(cfg.pay_tables[level][picks][hits] * BONUS_LADDER[min(links_after // BONUS_STEP, 7)] * lucky * 100)


def check_bonus_mode(cfg, bm, pub):
    from math import comb
    mode = bm.get_name()
    level, picks = mode.rsplit("_", 1)
    picks = int(picks)
    cap = round(cfg.mode_cap[mode] * 100)
    books = read_books(os.path.join(pub, f"books_{mode}.jsonl.zst"))
    with open(os.path.join(pub, f"lookUpTable_{mode}_0.csv"), encoding="UTF-8") as f:
        rows = [tuple(int(x) for x in r) for r in csv.reader(f)]
    assert len(books) == len(rows), mode
    total = paid = links_weight = 0
    top = 0
    hit_weight = [[0] * (BONUS_BALLS + 1) for _ in range(BONUS_DRAWS)]
    lucky_weight = 0
    boards = set()
    for i, (book, (sim, weight, cents)) in enumerate(zip(books, rows)):
        assert book["id"] == sim == i and book["payoutMultiplier"] == cents and weight > 0, (mode, i)
        draws = book["events"][:-1]
        assert len(draws) == BONUS_DRAWS and book["events"][-1]["type"] == "finalWin" and book["events"][-1]["amount"] == cents, (mode, i)
        links, so_far = BONUS_START[level], 0
        chosen = draws[0]["selected"]
        assert len(set(chosen)) == picks and all(1 <= n <= cfg.board_numbers for n in chosen), (mode, i)
        for at, draw in enumerate(draws):
            assert draw["type"] == "draw" and draw["round"] == at + 1 and draw["rounds"] == BONUS_DRAWS, (mode, i)
            assert draw["selected"] == chosen and draw["picks"] == picks and draw["draws"] == BONUS_BALLS and draw["extra"] == 0
            marked, faces, numbers, pattern = draw["kilau"], draw["kilauValues"], draw["numbers"], draw["pattern"]
            assert len(set(numbers)) == len(numbers) == BONUS_BALLS and all(1 <= n <= cfg.board_numbers for n in numbers + marked)
            assert len(set(marked)) == len(marked) == BONUS_LUCKY[level] and not set(marked) & set(chosen), (mode, i)
            assert len(faces) == len(marked) and all(v in VALUES for v in faces) and not draw["kilauRound"], (mode, i)
            assert [1 if n in chosen else 2 if n in marked else 0 for n in numbers] == pattern, (mode, i)
            hits = pattern.count(1)
            drawn_values = [faces[marked.index(n)] for n in numbers if n in marked]
            assert draw["linksBefore"] == links and draw["links"] == links + hits and draw["hits"] == hits, (mode, i)
            links += hits
            assert draw["multiplier"] == BONUS_LADDER[min(links // BONUS_STEP, 7)], (mode, i)
            assert draw["kilauHits"] == len(drawn_values) and draw["luckyMultiplier"] == (sum(drawn_values) if drawn_values else 1), (mode, i)
            assert draw["pay"] == round(cfg.pay_tables[level][picks][hits] * 100), (mode, i)
            win = bonus_draw_win(cfg, level, picks, links, hits, drawn_values)
            so_far = min(cap, so_far + win)
            assert draw["win"] == win and draw["total"] == so_far, (mode, i, at, draw["win"], win, draw["total"], so_far)
            hit_weight[at][hits] += weight
            lucky_weight += weight * len(drawn_values)
            boards.add((tuple(chosen), at, tuple(numbers)))
        assert so_far == cents and cents % 10 == 0, (mode, i, so_far, cents)
        total += weight
        paid += weight * cents
        links_weight += weight * links
        top = max(top, cents)
    assert top == cap, (mode, top)
    assert total < 2**64
    # the books show real draws: hits per draw, links at the end and lucky balls drawn, by weight
    worst = 0
    for at in range(BONUS_DRAWS):
        for hits in range(min(picks, BONUS_BALLS) + 1):
            real = comb(picks, hits) * comb(cfg.board_numbers - picks, BONUS_BALLS - hits) / comb(cfg.board_numbers, BONUS_BALLS)
            worst = max(worst, abs(hit_weight[at][hits] / total - real))
    mean_links = links_weight / total
    real_links = BONUS_START[level] + BONUS_DRAWS * BONUS_BALLS * picks / cfg.board_numbers
    lucky = lucky_weight / total
    real_lucky = BONUS_DRAWS * BONUS_BALLS * BONUS_LUCKY[level] / cfg.board_numbers
    assert worst < 0.01 and abs(mean_links - real_links) < 0.1 and abs(lucky - real_lucky) < 0.05, (mode, worst, mean_links, real_links, lucky, real_lucky)
    rtp = paid / total / 100 / bm.get_cost()
    print(f"{mode:12s} {len(books):7,} books, {len(boards):7,} distinct draws, RTP {100 * rtp:.4f}%, hits per draw within "
          f"{100 * worst:.2f}% of a real draw, links at the end {mean_links:.2f} (real {real_links:.2f})")
    return rtp


def real_bonus(cfg, mode, rounds, rnd):
    """RTP of purchases played with real draws."""
    level, picks = mode.rsplit("_", 1)
    picks = int(picks)
    board = list(range(1, cfg.board_numbers + 1))
    faces, chances = list(VALUES), list(VALUES.values())
    cap = round(cfg.mode_cap[mode] * 100)
    paid = 0
    for _ in range(rounds):
        mine = set(rnd.sample(board, picks))
        others = [n for n in board if n not in mine]
        links, total = BONUS_START[level], 0
        for _ in range(BONUS_DRAWS):
            value_of = {n: rnd.choices(faces, chances)[0] for n in rnd.sample(others, BONUS_LUCKY[level])}
            numbers = rnd.sample(board, BONUS_BALLS)
            hits = sum(n in mine for n in numbers)
            links += hits
            total += bonus_draw_win(cfg, level, picks, links, hits, [value_of[n] for n in numbers if n in value_of])
        paid += min(cap, total)
    return paid / rounds / 100 / cfg.level_cost[level]


def main():
    cfg = GameConfig()
    pub = cfg.publish_path
    exact = {}
    for bm in cfg.bet_modes:
        mode = bm.get_name()
        level, picks, draws, options = cfg.mode_parts(mode)
        if level in BONUS:
            exact[mode] = check_bonus_mode(cfg, bm, pub)
            continue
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
                         ("yolo_10", 3_000_000), ("chain_8", 2_000_000), ("chain_10", 2_000_000), ("chainmax_8", 2_000_000),
                         ("chainmax_10", 2_000_000)):
        level, picks, draws, options = cfg.mode_parts(mode)
        if level in BONUS:
            print(f"{mode}: real draws {100 * real_bonus(cfg, mode, rounds, random):.3f}% over {rounds:,} purchases, lookup table {100 * exact[mode]:.3f}%")
            continue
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
