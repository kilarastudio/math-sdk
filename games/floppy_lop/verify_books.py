"""Replay the published books against the rules in readme.txt, independently of the game code.

Usage (from the math-sdk root):
    uv run python games/floppy_lop/verify_books.py [mode ...] [--limit N]

For every book of every mode it follows the events and checks that:
* rabbits (W) only ever stand on reels 2-5, never on reel 1;
* every rabbit on a revealed board that is not already asleep falls, reel by reel and top to
  bottom, in a rabbitFlop event; it covers 1 or 2 further cells of its own row in one direction,
  never reel 1, a pillow, another rabbit or a cell covered earlier; it keeps its one cell only
  when no neighbour was free, and a 3-cell Big Flop needs both cells free;
* every rabbit carries a number its table holds (by game type and cells covered);
* the lines paid are exactly the board's 15 lines (evaluated here independently): 3+ of a kind
  left to right from reel 1, rabbits substituting, paid times the sum of the numbers of the
  rabbits the line crosses (each rabbit once), or times 1 without a rabbit;
* the base game starts every round without rabbits, and its rabbits leave after the spin;
* Flop Time starts with the rabbits the pillows bring (3: one, 4: two, 5: three), asleep, with
  numbers from the tier's table; every sleeping cell is wild on every later board; a new rabbit
  falls asleep too, doubles the number of every rabbit already asleep (up to 5,000) and adds
  one free spin;
* never alone: a session that started with one rabbit and still has one after free spin 3's
  rabbits have fallen gets one rabbit on free spin 3 on a free cell (no pillow, no sleeper), and
  no other session or spin gets one;
* 3+ pillows award 7 free spins and 5 more on a retrigger; a bought round shows exactly the
  pillows its mode names;
* the round's payout is the sum of its wins, capped at the max win, and equals the lookup table.

It stops at the first book that breaks a rule and prints why. Exit code 1 on a failure.
"""

import csv
import io
import json
import os
import sys

import zstandard as zstd

HERE = os.path.dirname(os.path.abspath(__file__))
PUBLISH = os.path.join(HERE, "library", "publish_files")
REELS, ROWS = 5, 5
PAD = 1  # reveal boards and cells carry one padding row above
BOUGHT = {"flop_time": 3, "snuggle": 4, "fluffle": 5}
MIN_RABBITS = {"flop_spin": 1}  # rabbits on every base board at least
RABBITS = {3: 1, 4: 2, 5: 3}
NUMBER_CAP = 5000
NEVER_ALONE_SPIN = 3
FREE_SPINS = 7
SPINS_PER_RABBIT = 1
MAX_WIN = 50000
PAYS = {
    "H1": (1.2, 4.0, 12.0),
    "H2": (0.8, 2.5, 8.0),
    "H3": (0.6, 2.0, 5.0),
    "H4": (0.5, 1.2, 4.0),
    "L1": (0.3, 0.6, 2.0),
    "L2": (0.2, 0.6, 1.5),
    "L3": (0.2, 0.5, 1.2),
    "L4": (0.2, 0.5, 1.2),
}
LINES = [
    [0, 0, 0, 0, 0], [1, 1, 1, 1, 1], [2, 2, 2, 2, 2], [3, 3, 3, 3, 3], [4, 4, 4, 4, 4],
    [0, 1, 2, 1, 0], [4, 3, 2, 3, 4], [1, 2, 3, 2, 1], [3, 2, 1, 2, 3], [2, 1, 0, 1, 2],
    [2, 3, 4, 3, 2], [0, 0, 1, 0, 0], [4, 4, 3, 4, 4], [1, 0, 0, 0, 1], [3, 4, 4, 4, 3],
]  # fmt: skip
# Numbers a rabbit may land with: game type -> cells covered -> values.
NUMBERS = {
    "basegame": {1: {2, 3, 5, 10, 25, 50, 100}, 2: {2, 3, 5, 10, 25, 50, 100}, 3: {3, 5, 10, 25, 50, 100}},
    "freegame": {k: {2, 3, 5, 25, 50, 100, 250, 500} for k in (1, 2, 3)},
}
START_NUMBERS = {3: None, 4: {5, 10, 25, 50, 100, 250, 500}, 5: {10, 25, 50, 100, 250, 500}}


class Broken(Exception):
    pass


def need(condition, message):
    if not condition:
        raise Broken(message)


def cell(c) -> tuple:
    return (c["reel"], c["row"] - PAD)


def lines(board, owner, numbers) -> dict:
    """{line index: (symbol, kind, multiplier, rabbits crossed, win in cents)} for every paying line."""
    out = {}
    for index, line in enumerate(LINES, start=1):
        sym = board[0][line[0]]
        if sym not in PAYS:
            continue
        kind, crossed = 1, []
        for reel in range(1, REELS):
            name = board[reel][line[reel]]
            if name == sym:
                kind += 1
            elif name == "W":
                kind += 1
                rabbit = owner[(reel, line[reel])]
                if rabbit not in crossed:
                    crossed.append(rabbit)
            else:
                break
        if kind < 3:
            continue
        mult = sum(numbers[r] for r in crossed) if crossed else 1
        out[index] = (sym, kind, mult, crossed, round(PAYS[sym][kind - 3] * 100) * mult)
    return out


def check_flop(board, event, covered):
    """A rabbit at `at` falls onto `cells`; board is updated. Returns its cells."""
    at = cell(event["at"])
    cells = [cell(c) for c in event["cells"]]
    reel, row = at
    need(reel >= 1, f"a rabbit lands on reel 1 at {at}")
    need(board[reel][row] == "W", f"rabbit at {at} is not on the board")

    def free(r, y):
        return 1 <= r < REELS and (r, y) not in covered and board[r][y] not in ("W", "S")

    need(len(cells) <= 2, f"a rabbit covers {len(cells) + 1} cells")
    need(event["bigFlop"] == (len(cells) == 2), "bigFlop flag does not match the cells")
    if cells:
        direction = cells[0][0] - reel
        need(direction in (-1, 1), f"rabbit at {at} falls onto {cells}, not next to it")
        for k, (r, y) in enumerate(cells, start=1):
            need(y == row and r == reel + direction * k, f"rabbit at {at} falls onto {cells}, not one straight row")
            need(free(r, y), f"rabbit at {at} falls onto {r, y}, which is not free")
    else:
        need(not free(reel - 1, row) and not free(reel + 1, row), f"rabbit at {at} keeps one cell though a neighbour was free")
    for r, y in cells:
        board[r][y] = "W"
    return [at] + cells


def verify(book: dict, mode: str, payout_cents: int) -> None:
    events = book["events"]
    i = 0
    paid = 0
    state = {"type": "basegame", "fs": 0, "total": 0, "numbers": [], "owner": {}, "start": 0}

    def add_rabbit(f, cells, sleep):
        """Check the rabbit's number, id and the numbers after it came; register it."""
        if sleep:
            state["numbers"] = [min(n * 2, NUMBER_CAP) for n in state["numbers"]]
        need(f["id"] == len(state["numbers"]), f"rabbit id {f['id']}, expected {len(state['numbers'])}")
        need(f["number"] in NUMBERS[state["type"]][len(cells)], f"a {len(cells)}-cell rabbit carries x{f['number']}")
        state["numbers"].append(f["number"])
        for c in cells:
            state["owner"][c] = f["id"]
        need(f["numbers"] == state["numbers"], f"numbers {f['numbers']}, expected {state['numbers']}")
        need(f["asleep"] == sleep, "asleep flag is wrong")
        extra = SPINS_PER_RABBIT if sleep else 0
        need(f["extraSpins"] == extra, f"a rabbit adds {f['extraSpins']} spins, expected {extra}")
        state["total"] += extra

    board = None
    reveal_pillows = 0
    while i < len(events):
        e = events[i]
        t = e["type"]
        if t == "reveal":
            need(e["gameType"] == state["type"], "reveal game type does not match")
            board = [[s["name"] for s in reel[PAD : PAD + ROWS]] for reel in e["board"]]
            need(all(len(reel) == ROWS for reel in board) and len(board) == REELS, "board is not 5x5")
            need("W" not in board[0], "a rabbit stands on reel 1")
            free_game = state["type"] == "freegame"
            if not free_game:
                need(not state["numbers"], "the base game starts with a rabbit on the board")
                need(sum(reel.count("W") for reel in board) >= MIN_RABBITS.get(mode, 0), f"{mode}: a base board without its rabbit")
            for r, y in state["owner"]:
                need(board[r][y] == "W", f"sleeping cell {r, y} is not wild on the new board")
            reveal_pillows = sum(reel.count("S") for reel in board)
            covered = set(state["owner"])
            landing = [(r, y) for r in range(1, REELS) for y in range(ROWS) if board[r][y] == "W" and (r, y) not in covered]
            # The rabbits fall in order.
            for at in landing:
                if at in covered:
                    continue
                need(i + 1 < len(events) and events[i + 1]["type"] == "rabbitFlop", f"rabbit at {at} does not fall")
                i += 1
                f = events[i]
                need(cell(f["at"]) == at and not f["guaranteed"], f"rabbit {cell(f['at'])} falls, expected {at}")
                cells = check_flop(board, f, covered)
                covered.update(cells)
                add_rabbit(f, cells, free_game)
            if free_game and state["fs"] == NEVER_ALONE_SPIN and state["start"] == 1 and len(state["numbers"]) == 1:
                need(i + 1 < len(events) and events[i + 1]["type"] == "rabbitFlop", f"a lone rabbit gets no company on free spin {NEVER_ALONE_SPIN}")
                i += 1
                f = events[i]
                at = cell(f["at"])
                need(f["guaranteed"], "the never-alone rabbit is not marked")
                need(at[0] >= 1 and at not in covered and board[at[0]][at[1]] not in ("S", "W"), f"never-alone rabbit lands on {at}")
                board[at[0]][at[1]] = "W"
                cells = check_flop(board, f, covered)
                covered.update(cells)
                add_rabbit(f, cells, True)
            need(not (i + 1 < len(events) and events[i + 1]["type"] == "rabbitFlop"), "an extra rabbit falls")
            if free_game:
                k = i + 1
                while k < len(events) and events[k]["type"] in ("winInfo", "setWin", "setTotalWin", "wincap"):
                    k += 1
                retriggers = k < len(events) and events[k]["type"] == "freeSpinRetrigger"
                capped = any(events[x]["type"] == "wincap" for x in range(i + 1, k))
                need(retriggers == (reveal_pillows >= 3) or capped, f"{reveal_pillows} pillows on a free spin, retrigger {retriggers}")
            expected = lines(board, state["owner"], state["numbers"])
            spin_total = sum(w[4] for w in expected.values())
            # The next winInfo (if any) belongs to this board.
            j = i + 1
            if spin_total:
                need(j < len(events) and events[j]["type"] == "winInfo", "a paying board has no winInfo")
                got = {w["meta"]["lineIndex"]: w for w in events[j]["wins"]}
                need(len(got) == len(events[j]["wins"]), "a line is paid twice")
                need(set(got) == set(expected), f"lines paid {sorted(got)}, expected {sorted(expected)}")
                # A board that takes the round to the max win shows its wins cut at the cap.
                capped = paid + spin_total >= MAX_WIN * 100
                for index, (sym, kind, mult, crossed, cents) in expected.items():
                    w = got[index]
                    need(w["symbol"] == sym and w["kind"] == kind, f"line {index}: {w['kind']} {w['symbol']}, expected {kind} {sym}")
                    need(w["meta"]["multiplier"] == mult and w["meta"]["rabbits"] == crossed,
                         f"line {index}: x{w['meta']['multiplier']} through {w['meta']['rabbits']}, expected x{mult} through {crossed}")
                    need([(p["reel"], p["row"] - PAD) for p in w["positions"]] == [(r, LINES[index - 1][r]) for r in range(kind)],
                         f"line {index}: positions are not the line's first {kind} cells")
                    if capped:
                        need(round(w["win"]) <= cents, f"line {index} pays {w['win']}, more than {cents}")
                    else:
                        need(round(w["win"]) == cents, f"line {index} pays {w['win']}, expected {cents}")
                if capped:
                    need(any(events[x]["type"] == "wincap" for x in range(j, min(j + 4, len(events)))), "the max win is passed without a wincap event")
                else:
                    need(round(events[j]["totalWin"]) == spin_total, "winInfo total is wrong")
                paid += spin_total
            else:
                need(not (j < len(events) and events[j]["type"] == "winInfo"), "a board without a line pays")
        elif t == "rabbitFlop":
            raise Broken("a rabbit falls outside a reveal")
        elif t == "freeSpinRetrigger":
            need(state["type"] == "freegame" and reveal_pillows >= 3, f"a retrigger with {reveal_pillows} pillows")
            need(e["totalFs"] == state["total"] + 5, "a retrigger does not add 5 spins")
            state["total"] += 5
        elif t == "freeSpinTrigger":
            pillows = reveal_pillows
            need(state["type"] == "basegame", "freeSpinTrigger inside Flop Time")
            need(pillows >= 3, f"free spins with {pillows} pillows")
            need(e["totalFs"] == FREE_SPINS, f"{e['totalFs']} free spins awarded, expected {FREE_SPINS}")
            if mode in BOUGHT:
                need(pillows == BOUGHT[mode], f"{mode} shows {pillows} pillows")
            state.update(type="freegame", total=FREE_SPINS, fs=0, numbers=[], owner={})
            need(events[i + 1]["type"] == "rabbitsEnter", "Flop Time starts without its rabbits")
            i += 1
            enter = events[i]
            tier = min(pillows, 5)
            n = RABBITS[tier]
            need(len(enter["rabbits"]) == n, f"{len(enter['rabbits'])} rabbits for {pillows} pillows")
            body = set()
            blank = [["." for _ in range(ROWS)] for _ in range(REELS)]
            for index, rabbit in enumerate(enter["rabbits"]):
                cells = [cell(c) for c in rabbit["cells"]]
                need(cells[0][0] >= 1 and cells[0] not in body, f"a starting rabbit lands on {cells[0]}")
                blank[cells[0][0]][cells[0][1]] = "W"
                fake = {"at": rabbit["cells"][0], "cells": rabbit["cells"][1:], "bigFlop": len(cells) == 3}
                check_flop(blank, fake, body)
                body.update(cells)
                allowed = START_NUMBERS[tier] or NUMBERS["freegame"][len(cells)]
                need(rabbit["number"] in allowed, f"a starting rabbit of {pillows} pillows carries x{rabbit['number']}")
                state["numbers"].append(rabbit["number"])
                for c in cells:
                    state["owner"][c] = index
            state["start"] = n
        elif t == "updateFreeSpin":
            state["fs"] += 1
            need(e["amount"] == state["fs"] and e["total"] == state["total"], "free spin count is wrong")
        elif t == "rabbitsEnter":
            raise Broken("rabbits enter outside a trigger")
        i += 1
    if state["type"] == "freegame":
        stopped = round(min(paid, MAX_WIN * 100)) >= MAX_WIN * 100
        need(state["fs"] == state["total"] or stopped, f"Flop Time ends after {state['fs']} of {state['total']} spins")
    elif mode in BOUGHT:
        raise Broken("a bought round has no Flop Time")
    expected = min(paid, MAX_WIN * 100)
    need(abs(expected - book["payoutMultiplier"]) <= 1, f"wins add up to {expected}, the book pays {book['payoutMultiplier']}")
    need(book["payoutMultiplier"] == payout_cents, f"book pays {book['payoutMultiplier']}, lookup table says {payout_cents}")


def run(mode: dict, limit) -> int:
    payouts = {}
    with open(os.path.join(PUBLISH, mode["weights"]), encoding="UTF-8") as f:
        for sim, _, cents in csv.reader(f):
            payouts[int(sim)] = int(cents)
    checked = 0
    with open(os.path.join(PUBLISH, mode["events"]), "rb") as raw:
        reader = io.TextIOWrapper(zstd.ZstdDecompressor().stream_reader(raw, read_across_frames=True), encoding="UTF-8")
        for line in reader:
            book = json.loads(line)
            try:
                verify(book, mode["name"], payouts[book["id"]])
            except Broken as broken:
                print(f"{mode['name']}: book {book['id']} breaks a rule: {broken}")
                return -1
            checked += 1
            if limit and checked >= limit:
                break
    need_all = limit is None
    if need_all and checked != len(payouts):
        print(f"{mode['name']}: read {checked} books, the lookup table has {len(payouts)}")
        return -1
    return checked


if __name__ == "__main__":
    args = sys.argv[1:]
    limit = None
    if "--limit" in args:
        k = args.index("--limit")
        limit = int(args[k + 1])
        del args[k : k + 2]
    index = json.load(open(os.path.join(PUBLISH, "index.json"), encoding="UTF-8"))
    failed = False
    for mode in index["modes"]:
        if args and mode["name"] not in args:
            continue
        checked = run(mode, limit)
        if checked < 0:
            failed = True
        else:
            print(f"{mode['name']}: {checked:,} books follow the rules")
    sys.exit(1 if failed else 0)
