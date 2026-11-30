RABBITS_ENTER = "rabbitsEnter"
RABBIT_FLOP = "rabbitFlop"


def _cell(gamestate, pos):
    """A board position as the frontend reads it: rows include the padding row, like winInfo."""
    padding = 1 if gamestate.config.include_padding else 0
    return {"reel": pos[0], "row": pos[1] + padding}


def _sleepers(gamestate) -> list:
    return [[_cell(gamestate, c) for c in cells] for cells in gamestate.asleep]


def rabbits_enter_event(gamestate):
    """Flop Time starts: the rabbits the pillows bring are asleep on the board.

    `rabbits` holds each sleeping rabbit's cells, the cell it landed on first.
    """
    gamestate.book.add_event(
        {
            "index": len(gamestate.book.events),
            "type": RABBITS_ENTER,
            "rabbits": _sleepers(gamestate),
            "fluffle": min(2 ** (len(gamestate.asleep) - 1), gamestate.config.fluffle_cap),
        }
    )


def rabbit_flop_event(gamestate, cells: list, guaranteed: bool):
    """A rabbit lands on cells[0] and falls onto the rest, which turn wild.

    `guaranteed` marks the rabbit the never-alone rule brings (it was not on the revealed board).
    In Flop Time the rabbit falls asleep: `asleep` and `fluffle` are the counts afterwards.
    In the base game both stay 0 and 1.
    """
    in_free = gamestate.gametype == gamestate.config.freegame_type
    gamestate.book.add_event(
        {
            "index": len(gamestate.book.events),
            "type": RABBIT_FLOP,
            "at": _cell(gamestate, cells[0]),
            "cells": [_cell(gamestate, c) for c in cells[1:]],
            "bigFlop": len(cells) == 3,
            "guaranteed": guaranteed,
            "asleep": len(gamestate.asleep) if in_free else 0,
            "fluffle": gamestate.fluffle(),
        }
    )
