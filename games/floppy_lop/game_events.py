RABBITS_ENTER = "rabbitsEnter"
RABBIT_FLOP = "rabbitFlop"


def _cell(gamestate, pos):
    """A board position as the frontend reads it: rows include the padding row, like winInfo."""
    padding = 1 if gamestate.config.include_padding else 0
    return {"reel": pos[0], "row": pos[1] + padding}


def _rabbits(gamestate) -> list:
    """Every rabbit on the board, in the order they came: its cells (landing cell first) and number."""
    return [
        {"cells": [_cell(gamestate, c) for c in cells], "number": number}
        for cells, number in zip(gamestate.asleep, gamestate.numbers)
    ]


def rabbits_enter_event(gamestate):
    """Flop Time starts: the rabbits the pillows bring are asleep on the board with their numbers."""
    gamestate.book.add_event(
        {
            "index": len(gamestate.book.events),
            "type": RABBITS_ENTER,
            "rabbits": _rabbits(gamestate),
        }
    )


def rabbit_flop_event(gamestate, cells: list, guaranteed: bool, extra_spins: int):
    """A rabbit lands on cells[0] and falls onto the rest, which turn wild.

    `id` is the rabbit's place in the round's list of rabbits; winInfo names rabbits by it
    (meta.rabbits). `number` is what it carries. `numbers` lists every rabbit's number after
    this one came: in Flop Time the ones already asleep have just doubled (Fluffle).
    `guaranteed` marks the rabbit the never-alone rule brings (it was not on the revealed board).
    `extraSpins` is what its arrival adds to Flop Time.
    """
    gamestate.book.add_event(
        {
            "index": len(gamestate.book.events),
            "type": RABBIT_FLOP,
            "id": len(gamestate.numbers) - 1,
            "at": _cell(gamestate, cells[0]),
            "cells": [_cell(gamestate, c) for c in cells[1:]],
            "bigFlop": len(cells) == 3,
            "number": gamestate.numbers[-1],
            "numbers": list(gamestate.numbers),
            "guaranteed": guaranteed,
            "asleep": gamestate.gametype == gamestate.config.freegame_type,
            "extraSpins": extra_spins,
        }
    )
