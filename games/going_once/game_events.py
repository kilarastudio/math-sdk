"""Events beyond the SDK's standard ones. Rows include the padding row, like winInfo."""

BASE_GAVEL = "baseGavel"
AUCTION_START = "auctionStart"
AUCTION_RESPIN = "auctionRespin"
BID_RAISE = "bidRaise"
BUYER_COLLECT = "buyerCollect"
AUCTION_END = "auctionEnd"


def _cell(gamestate, reel, row):
    padding = 1 if gamestate.config.include_padding else 0
    return {"reel": reel, "row": row + padding}


def _add(gamestate, event: dict):
    if getattr(gamestate, "quiet", False):
        return
    event["index"] = len(gamestate.book.events)
    gamestate.book.add_event(event)


def _lots(gamestate):
    return [{"cell": _cell(gamestate, reel, row), "value": value} for (reel, row), value in sorted(gamestate.lots.items())]


def base_gavel_event(gamestate, cell, mult):
    """Base game: a gavel on the board multiplies the spin's line wins."""
    _add(gamestate, {"type": BASE_GAVEL, "cell": _cell(gamestate, *cell), "multiplier": mult})


def auction_start_event(gamestate):
    """The auction opens: the lots that stay on the board, the respins and the bid meter (x1)."""
    _add(
        gamestate,
        {
            "type": AUCTION_START,
            "lots": _lots(gamestate),
            "respins": gamestate.respins_left,
            "meterStep": gamestate.meter_step,
            "meter": gamestate.meter,
        },
    )


def auction_respin_event(gamestate, number: int, landed: list):
    """One respin of the empty cells: what landed (kind P/G/B, value for lots), respins left after it and the meter before this respin's gavels raise it."""
    _add(
        gamestate,
        {
            "type": AUCTION_RESPIN,
            "respin": number,
            "landed": [{"cell": _cell(gamestate, reel, row), "kind": kind, "value": value} for (reel, row), kind, value in landed],
            "respinsLeft": gamestate.respins_left,
            "meter": gamestate.meter,
        },
    )


def buyer_collect_event(gamestate, cell, value):
    """A buyer becomes a lot worth every other lot in its reel (at least 1x)."""
    _add(gamestate, {"type": BUYER_COLLECT, "cell": _cell(gamestate, *cell), "value": value})


def bid_raise_event(gamestate, cell):
    """A gavel raises the bid meter one step, then leaves; `meter` is the multiplier after the raise.

    `cell` is None for a raise a buy mode starts with.
    """
    _add(
        gamestate,
        {
            "type": BID_RAISE,
            "cell": None if cell is None else _cell(gamestate, *cell),
            "meterStep": gamestate.meter_step,
            "meter": gamestate.meter,
        },
    )


def auction_end_event(gamestate, lots_total, total, full_house: bool):
    """Sold: lots' total x bid meter (x2 on a Full House) = the auction's total (before the cap)."""
    _add(
        gamestate,
        {
            "type": AUCTION_END,
            "lots": _lots(gamestate),
            "lotsTotal": int(round(lots_total * 100)),
            "meterStep": gamestate.meter_step,
            "meter": gamestate.meter,
            "fullHouse": full_house,
            "total": int(round(total * 100)),
        },
    )
