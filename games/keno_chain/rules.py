"""The numbers of Keno Chain's rules, shared by the game config and the design tool (no SDK import)."""

BOARD = 40
# Four risk levels at 1x and two bonus levels (the player reads Unbroken Chain and Golden Chain).
LEVELS = ["calm", "bold", "wild", "yolo", "chain", "chainmax"]
RISK_LEVELS = ["calm", "bold", "wild", "yolo"]
# Four sizes, so that four risk levels and two sizes of each bonus level make Engine's 20 modes.
# With 3 numbers a table has two or three paying values: too few to tell four levels apart.
SIZES = [4, 6, 8, 10]
BONUS_SIZES = [8, 10]
LEVEL_PICKS = {"calm": SIZES, "bold": SIZES, "wild": SIZES, "yolo": SIZES, "chain": BONUS_SIZES, "chainmax": BONUS_SIZES}
# balls of a draw; a bonus purchase is BONUS_DRAWS such draws
LEVEL_DRAWS = {"calm": 10, "bold": 10, "wild": 10, "yolo": 10, "chain": 10, "chainmax": 10}
LEVEL_COST = {"calm": 1.0, "bold": 1.0, "wild": 1.0, "yolo": 1.0, "chain": 10.0, "chainmax": 100.0}
# Lucky numbers (code name: kilau): marked numbers the player did not pick.
LEVEL_KILAU = {"calm": 1, "bold": 1, "wild": 1, "yolo": 1, "chain": 1, "chainmax": 3}
# Lucky round: in these levels 1 round in 5 marks 3 lucky numbers instead of 1.
KILAU_ROUND_LEVELS = {"calm", "bold", "wild", "yolo"}
KILAU_ROUND_NUMBERS = 3
KILAU_ROUND_SHARE = (1, 5)
# Levels where a miss lowers the run by one instead of ending it (none since math v4).
SOFT_LEVELS = set()
# Bonus levels (math v4): one purchase is BONUS_DRAWS draws of BONUS_BALLS balls on the player's
# numbers. Every hit adds a link that is never lost; the chain multiplier is one rung of
# BONUS_LADDER per BONUS_STEP[picks] links. Golden Chain starts BONUS_START_RUNGS rungs up and
# marks 3 fresh lucky numbers in every draw (LEVEL_KILAU), Unbroken Chain 1. A draw pays table[hits] x chain x lucky.
BONUS_LEVELS = ["chain", "chainmax"]
BONUS_DRAWS = 5
BONUS_BALLS = 10
BONUS_LADDER = [1, 2, 3, 5, 10, 25, 50, 100]
BONUS_STEP = {8: 3, 10: 3}
BONUS_START_RUNGS = {"chain": 0, "chainmax": 2}
# Extra balls: drawn after the regular draw while the chain is alive, until one misses.
MAX_EXTRA = 5
# The multiplier a lucky number shows on its tile -> its weight. Drawn values add up.
LUCKY_VALUES = {2: 10, 3: 6, 5: 3, 10: 1}
# Best run of hits -> multiplier on the whole win.
TOP_STREAK = 7
STREAK_MULTIPLIER = {0: 1, 1: 1, 2: 2, 3: 3, 4: 5, 5: 10, 6: 15, 7: 25}

# PAY_TABLES[level][picks][hits], in base bets, before the multipliers (math v3, tables of 2026-11-30).
# Found with design_tables.py --optimise, against the feel each level should have.
PAY_TABLES = {
    "calm": {
        4: [0, 0.4, 1, 1.4, 2.7],
        6: [0, 0.4, 0.5, 0.6, 0.9, 1.5, 13],
        8: [0, 0.2, 0.3, 0.5, 0.6, 0.9, 1.6, 4.5, 32],
        # 2026-12-01: the top values raised so the 1,000x top win is reached 1 round in 4.7 million
        # (was 1 in 8.9 million, close to Engine's guide of 1 in 10 million)
        10: [0, 0, 0.2, 0.3, 0.4, 0.7, 1.0, 1.6, 2.8, 4.0, 35],
    },
    "bold": {
        4: [0, 0, 1.2, 2.7, 9.3],
        6: [0, 0, 0.5, 0.6, 2.4, 8.1, 24],
        8: [0, 0, 0.3, 0.5, 0.6, 1.1, 4.6, 12, 95],
        10: [0, 0, 0, 0.3, 0.5, 0.6, 1.3, 3.5, 6.4, 49, 285],
    },
    "wild": {
        4: [0, 0, 0.5, 4.1, 24],
        6: [0, 0, 0, 1.1, 2.9, 12, 71],
        8: [0, 0, 0, 0.5, 0.6, 2.3, 8.3, 26.5, 175],
        10: [0, 0, 0, 0, 0.8, 1, 1.2, 1.4, 7.9, 71, 635],
    },
    "yolo": {
        4: [0, 0, 0.3, 3.1, 44],
        6: [0, 0, 0, 0.4, 3.1, 20.5, 190],
        8: [0, 0, 0, 0.2, 0.3, 2.9, 9.1, 100, 570],
        10: [0, 0, 0, 0, 0.2, 0.4, 1.9, 9.5, 53, 275, 1850],
    },
    # Bonus levels (math v4, tables of 2026-12-01): per draw, before the chain and lucky multipliers.
    # A flat body (most purchases win, about a quarter win their price back) and a high top end,
    # set so that the range under the top win is not rarer than the top win itself.
    "chain": {
        8: [0, 0, 0.3, 0.5, 0.7, 1.9, 10, 165, 2500],
        10: [0, 0, 0.1, 0.2, 0.4, 0.7, 1.2, 7.5, 130, 1500, 5000],
    },
    "chainmax": {
        8: [0, 0, 0.5, 0.7, 1.0, 2.7, 13.5, 200, 5000],
        10: [0, 0, 0.2, 0.3, 0.5, 1.1, 2.5, 13, 170, 5000, 5000],
    },
}
# The most a round of a mode can win, in base bets: a larger win is paid as this. Set so that
# every mode reaches its top win more often than 1 round in 9 million.
MODE_CAP = {
    "calm_4": 150, "calm_6": 400, "calm_8": 750, "calm_10": 1000,
    "bold_4": 500, "bold_6": 2500, "bold_8": 3000, "bold_10": 5000,
    "wild_4": 1500, "wild_6": 7500, "wild_8": 10000, "wild_10": 15000,
    "yolo_4": 2500, "yolo_6": 20000, "yolo_8": 50000, "yolo_10": 50000,
    "chain_8": 50000, "chain_10": 50000,
    "chainmax_8": 100000, "chainmax_10": 100000,
}


def kilau_options(level: str) -> list:
    """[(lucky numbers marked, share of the rounds as an integer weight)] of a level."""
    if level not in KILAU_ROUND_LEVELS:
        return [(LEVEL_KILAU[level], 1)]
    rounds, out_of = KILAU_ROUND_SHARE
    return [(LEVEL_KILAU[level], out_of - rounds), (KILAU_ROUND_NUMBERS, rounds)]
