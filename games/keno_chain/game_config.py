"""Keno Chain (math id keno_chain): 40-number keno with a streak multiplier, extra balls and lucky multipliers.

Every mode is one (level, picks) pair: Calm, Bold, Wild and Yolo with 4, 6, 8 or 10 picks (one
round each), Unbroken Chain and Golden Chain with 8 or 10 (five draws with a carried chain). The
design and its measurements are in MATH.md.
"""

from src.config.config import Config
from src.config.distributions import Distribution
from src.config.config import BetMode

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # rules.py, also when the SDK imports this file as a module
import rules as R  # noqa: E402


class GameConfig(Config):
    def __init__(self):
        super().__init__()
        self.game_id = "keno_chain"
        self.provider_numer = 0
        self.working_name = "Keno Chain"
        self.wincap = 100000
        self.win_type = "other"
        self.rtp = 0.967
        self.construct_paths()

        self.num_reels = 0
        self.num_rows = [0] * self.num_reels
        self.paytable = {}
        self.include_padding = False
        self.special_symbols = {"wild": [], "scatter": [], "multiplier": []}
        self.freespin_triggers = {self.basegame_type: {}, self.freegame_type: {}}
        self.anticipation_triggers = {self.basegame_type: 0, self.freegame_type: 0}


        # Board and draw (the numbers of the rules are in rules.py, shared with design_tables.py)
        self.board_numbers = R.BOARD
        self.levels = R.LEVELS
        self.level_draws = R.LEVEL_DRAWS
        self.level_picks = R.LEVEL_PICKS
        self.level_cost = R.LEVEL_COST
        self.level_kilau = R.LEVEL_KILAU
        self.kilau_round_levels = R.KILAU_ROUND_LEVELS
        self.kilau_round_numbers = R.KILAU_ROUND_NUMBERS
        self.kilau_round_share = R.KILAU_ROUND_SHARE
        self.soft_levels = R.SOFT_LEVELS
        # bonus levels: five draws with a carried chain (bonus_calculations.py)
        self.bonus_levels = R.BONUS_LEVELS
        self.bonus_draws = R.BONUS_DRAWS
        self.bonus_ladder = R.BONUS_LADDER
        self.bonus_step = R.BONUS_STEP
        self.bonus_start_rungs = R.BONUS_START_RUNGS
        self.max_extra = R.MAX_EXTRA
        self.lucky_values = R.LUCKY_VALUES
        self.top_streak = R.TOP_STREAK
        self.streak_multiplier = R.STREAK_MULTIPLIER

        # pay_tables[level][picks][hits], in base bets, before the multipliers.
        # Found with design_tables.py.
        self.pay_tables = R.PAY_TABLES
        # The most a round of a mode can win, in base bets: wins above it are paid as this.
        self.mode_cap = R.MODE_CAP

        # Every round (a draw pattern and how many Kilau numbers it marks) is published this many times over, each copy with its own numbers,
        # so that a mode holds at least this many distinct rounds.
        self.min_books = 100_000

        self.bet_modes = []
        for level in self.levels:
            for picks in self.level_picks[level]:
                self.bet_modes.append(
                    BetMode(
                        name=f"{level}_{picks}",
                        cost=self.level_cost[level],
                        rtp=self.rtp,
                        max_win=float(self.mode_cap[f"{level}_{picks}"]),
                        auto_close_disabled=False,
                        is_feature=True,
                        is_buybonus=False,
                        distributions=[
                            Distribution(
                                criteria="basegame",
                                quota=1.0,
                                conditions={"reel_weights": {}, "force_wincap": False, "force_freegame": False},
                            ),
                        ],
                    )
                )

    def kilau_options(self, level: str) -> list:
        """[(lucky numbers marked, share of the rounds as an integer weight)] of a level."""
        return R.kilau_options(level)

    def mode_parts(self, mode: str) -> tuple:
        """(level, picks, draws, Kilau options) of a mode name such as "wild_8"."""
        level, picks = mode.rsplit("_", 1)
        return level, int(picks), self.level_draws[level], self.kilau_options(level)
