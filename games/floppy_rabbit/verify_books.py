"""Replay the published books against the rules in readme.txt, independently of the game code.

Usage (from the math-sdk root):
    uv run python games/floppy_rabbit/verify_books.py [mode ...] [--limit N]

For every book of every mode it follows the events and checks that:
* rabbits (W) only ever stand on reels 2-5, never on reel 1;
* every rabbit on a revealed board that is not already asleep falls, reel by reel and top to
  bottom, in a rabbitFlop event; it covers 1 or 2 further cells of its own row in one direction,
  never reel 1, a pillow, another rabbit or a cell covered earlier; it keeps its one cell only
  when no neighbour was free, and a 3-cell Big Flop needs both cells free;
* the ways paid are exactly the board's ways (found here by an independent count): a symbol on
  reel 1 running 3+ reels left to right, rabbits substituting, paid per way, with ways through a
  rabbit times the Fluffle;
* the base game pays rabbits x1 and starts every round without sleepers;
* Flop Time starts with the rabbits the pillows bring (3: one, 4: two, 5: three), asleep; every
  sleeping cell is wild on every later board; new rabbits fall asleep too; Fluffle is
  2 ** (rabbits asleep - 1), capped at 256;
* never alone: a session that started with one rabbit and still has one after free spin 5's
  rabbits have fallen gets one rabbit on free spin 5 on a free cell (no pillow, no sleeper), and
  no other session or spin gets one;
* 3+ pillows award 10 free spins and 5 more on a retrigger; a bought round shows exactly the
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
REELS, ROWS = 5, 4
PAD = 1  # reveal boards and cells carry one padding row above
BOUGHT = {"flop_time": 3, "snuggle": 4, "fluffle": 5}
MIN_RABBITS = {"flop_spin": 1}  # rabbits on every base board at least
RABBITS = {3: 1, 4: 2, 5: 3}
CAP_FLUFFLE = 256
NEVER_ALONE_SPIN = 5
MAX_WIN = 25000
PAYS = {
    "H1": (0.2, 0.5, 1.0),
    "H2": (0.2, 0.4, 0.8),
    "H3": (0.1, 0.3, 0.6),
    "H4": (0.1, 0.2, 0.5),
    "L1": (0.1, 0.2, 0.4),
    "L2": (0.1, 0.2, 0.3),
    "L3": (0.1, 0.2, 0.3),
    "L4": (0.1, 0.2, 0.3),
}


class Broken(Exception):
    pass


def need(condition, message):
    if not condition:
        raise Broken(message)


def cell(c) -> tuple:
    return (c["reel"], c["row"] - PAD)


def ways(board, fluffle) -> dict:
    """{symbol: (kind, ways, ways through a rabbit, win in cents)} for every paying symbol."""
    out = {}
    for sym in dict.fromkeys(board[0]):
        if sym not in PAYS:
            continue
        kind, all_ways, plain = 0, 1, 1
        for column in board:
            same = column.count(sym)
            wild = column.count("W")
            if same + wild == 0:
                break
            kind += 1
            all_ways *= same + wild
            plain *= same
        if kind < 3:
            continue
        pay_cents = round(PAYS[sym][kind - 3] * 100)
        out[sym] = (kind, all_ways, all_ways - plain, pay_cents * (plain + fluffle * (all_ways - plain)))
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
    state = {"type": "basegame", "fs": 0, "total": 0, "asleep": [], "body": set(), "start": 0}

    def fluffle():
        if state["type"] != "freegame" or not state["asleep"]:
            return 1
        return min(2 ** (len(state["asleep"]) - 1), CAP_FLUFFLE)

    board = None
    pending_board = False
    covered = set()
    reveal_pillows = 0
    never_alone_due = False
    while i < len(events):
        e = events[i]
        t = e["type"]
        if t == "reveal":
            need(e["gameType"] == state["type"], "reveal game type does not match")
            board = [[s["name"] for s in reel[PAD : PAD + ROWS]] for reel in e["board"]]
            need(all(len(reel) == ROWS for reel in board) and len(board) == REELS, "board is not 5x4")
            need("W" not in board[0], "a rabbit stands on reel 1")
            if state["type"] == "basegame":
                need(sum(reel.count("W") for reel in board) >= MIN_RABBITS.get(mode, 0), f"{mode}: a base board without its rabbit")
            for r, y in state["body"]:
                need(board[r][y] == "W", f"sleeping cell {r, y} is not wild on the new board")
            reveal_pillows = sum(reel.count("S") for reel in board)
            covered = set(state["body"])
            landing = [(r, y) for r in range(1, REELS) for y in range(ROWS) if board[r][y] == "W" and (r, y) not in state["body"]]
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
                if state["type"] == "freegame":
                    state["asleep"].append(cells)
                    state["body"].update(cells)
                need(f["fluffle"] == fluffle(), f"fluffle {f['fluffle']}, expected {fluffle()}")
                need(f["asleep"] == (len(state["asleep"]) if state["type"] == "freegame" else 0), "asleep count is wrong")
            never_alone_due = (
                state["type"] == "freegame"
                and state["fs"] == NEVER_ALONE_SPIN
                and state["start"] == 1
                and len(state["asleep"]) == 1
            )
            if never_alone_due:
                need(i + 1 < len(events) and events[i + 1]["type"] == "rabbitFlop", "a lone rabbit gets no company on free spin 5")
                i += 1
                f = events[i]
                at = cell(f["at"])
                need(f["guaranteed"], "the never-alone rabbit is not marked")
                need(at[0] >= 1 and at not in state["body"] and board[at[0]][at[1]] not in ("S", "W"), f"never-alone rabbit lands on {at}")
                board[at[0]][at[1]] = "W"
                cells = check_flop(board, f, covered)
                covered.update(cells)
                state["asleep"].append(cells)
                state["body"].update(cells)
                need(f["fluffle"] == fluffle(), "fluffle after the never-alone rabbit is wrong")
            need(not (i + 1 < len(events) and events[i + 1]["type"] == "rabbitFlop"), "an extra rabbit falls")
            pending_board = True
            if state["type"] == "freegame":
                k = i + 1
                while k < len(events) and events[k]["type"] in ("winInfo", "setWin", "setTotalWin", "wincap"):
                    k += 1
                retriggers = k < len(events) and events[k]["type"] == "freeSpinRetrigger"
                capped = any(events[x]["type"] == "wincap" for x in range(i + 1, k))
                need(retriggers == (reveal_pillows >= 3) or capped, f"{reveal_pillows} pillows on a free spin, retrigger {retriggers}")
            expected = ways(board, fluffle())
            spin_total = sum(w[3] for w in expected.values())
            # The next winInfo (if any) belongs to this board.
            j = i + 1
            if spin_total:
                need(j < len(events) and events[j]["type"] == "winInfo", "a paying board has no winInfo")
                got = {w["symbol"]: w for w in events[j]["wins"]}
                need(set(got) == set(expected), f"symbols paid {sorted(got)}, expected {sorted(expected)}")
                # A board that takes the round to the max win shows its wins cut at the cap.
                capped = paid + spin_total >= MAX_WIN * 100
                for sym, (kind, all_ways, wild_ways, cents) in expected.items():
                    w = got[sym]
                    need(w["kind"] == kind and w["meta"]["ways"] == all_ways and w["meta"]["fluffleWays"] == wild_ways,
                         f"{sym}: kind/ways {w['kind']}/{w['meta']['ways']}/{w['meta']['fluffleWays']}, expected {kind}/{all_ways}/{wild_ways}")
                    if capped:
                        need(round(w["win"]) <= cents, f"{sym} pays {w['win']}, more than {cents}")
                    else:
                        need(round(w["win"]) == cents, f"{sym} pays {w['win']}, expected {cents}")
                if capped:
                    need(any(events[x]["type"] == "wincap" for x in range(j, min(j + 4, len(events)))), "the max win is passed without a wincap event")
                else:
                    need(round(events[j]["totalWin"]) == spin_total, "winInfo total is wrong")
                paid += spin_total
            else:
                need(not (j < len(events) and events[j]["type"] == "winInfo"), "a board without ways pays")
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
            need(e["totalFs"] == 10, f"{e['totalFs']} free spins awarded, expected 10")
            if mode in BOUGHT:
                need(pillows == BOUGHT[mode], f"{mode} shows {pillows} pillows")
            state.update(type="freegame", total=10, fs=0)
            need(events[i + 1]["type"] == "rabbitsEnter", "Flop Time starts without its rabbits")
            i += 1
            enter = events[i]
            n = RABBITS[min(pillows, 5)]
            need(len(enter["rabbits"]) == n, f"{len(enter['rabbits'])} rabbits for {pillows} pillows")
            body = set()
            blank = [["." for _ in range(ROWS)] for _ in range(REELS)]
            for cells_json in enter["rabbits"]:
                cells = [cell(c) for c in cells_json]
                need(cells[0][0] >= 1 and cells[0] not in body, f"a starting rabbit lands on {cells[0]}")
                blank[cells[0][0]][cells[0][1]] = "W"
                fake = {"at": cells_json[0], "cells": cells_json[1:], "bigFlop": len(cells) == 3}
                check_flop(blank, fake, body)
                body.update(cells)
                state["asleep"].append(cells)
            state["body"] = body
            state["start"] = n
            need(enter["fluffle"] == fluffle(), "starting fluffle is wrong")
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
