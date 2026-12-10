"""Events beyond the SDK's standard ones."""

from copy import deepcopy

TERRITORY = "territory"


def territory_event(gamestate, reason: str, tier: str = None):
    """The whole territory: `marks` [reel][row] is 0 none, 1 phoenix, 2 dragon, 3 clash; `clash`
    holds each Clash cell's value (0 elsewhere). Rows exclude the padding rows. `reason` is
    "marked" after a winning cascade, "start" when the Duel begins; a "start" event also carries
    `tier` ("duel", "blaze" or "eclipse") and is sent for every Duel, the empty one included.
    The territory is empty at every base round's reveal; no event says so."""
    if getattr(gamestate, "quiet", False):
        return
    event = {
        "index": len(gamestate.book.events),
        "type": TERRITORY,
        "reason": reason,
        "marks": deepcopy(gamestate.marks),
        "clash": deepcopy(gamestate.clash),
    }
    if tier is not None:
        event["tier"] = tier
    gamestate.book.add_event(event)
