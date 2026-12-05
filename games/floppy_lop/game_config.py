import os
from src.config.config import Config
from src.config.distributions import Distribution
from src.config.betmode import BetMode


class GameConfig(Config):
    """Floppy Lop: 5x5, 15 lines, numbered rabbits. Design and targets: MATH.md."""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        super().__init__()
        self.game_id = "floppy_lop"
        self.game_name = "floppy_lop"
        self.provider_name = "kilara"
        self.provider_numer = 0
        self.working_name = "Floppy Lop"
        self.wincap = 50000.0
        self.win_type = "lines"
        self.rtp = 0.967
        self.construct_paths()

        # Game Dimensions: 5 reels x 5 rows, 15 fixed lines.
        self.num_reels = 5
        self.num_rows = [5] * self.num_reels
        # Line pays for 3, 4 and 5 of a kind, in total bets (multiples of 0.1; rabbit numbers
        # are whole, so every win is a multiple of 0.1 too).
        pays = {
            "H1": (1.2, 4.0, 12.0),
            "H2": (0.8, 2.5, 8.0),
            "H3": (0.6, 2.0, 5.0),
            "H4": (0.5, 1.2, 4.0),
            "L1": (0.3, 0.6, 2.0),
            "L2": (0.2, 0.6, 1.5),
            "L3": (0.2, 0.5, 1.2),
            "L4": (0.2, 0.5, 1.2),
        }
        self.paytable = {(kind, sym): value for sym, values in pays.items() for kind, value in zip((3, 4, 5), values)}
        lines = [
            [0, 0, 0, 0, 0], [1, 1, 1, 1, 1], [2, 2, 2, 2, 2], [3, 3, 3, 3, 3], [4, 4, 4, 4, 4],
            [0, 1, 2, 1, 0], [4, 3, 2, 3, 4], [1, 2, 3, 2, 1], [3, 2, 1, 2, 3], [2, 1, 0, 1, 2],
            [2, 3, 4, 3, 2], [0, 0, 1, 0, 0], [4, 4, 3, 4, 4], [1, 0, 0, 0, 1], [3, 4, 4, 4, 3],
        ]  # fmt: skip
        self.paylines = {i + 1: line for i, line in enumerate(lines)}

        self.include_padding = True
        self.special_symbols = {"wild": ["W"], "scatter": ["S"]}

        # A rabbit lands on reels 2-5 and falls left or right: Flop covers 2 cells, Big Flop 3.
        # Reel 1, pillows and other rabbits are never covered.
        self.rabbit_reels = (1, 2, 3, 4)
        self.big_flop = 0.2
        # The number a rabbit lands with (value: weight), by the cells it covers. A rabbit with
        # no room to fall (1 cell) draws like a Flop. A line win that crosses rabbits is paid
        # times the sum of their numbers.
        flop = {2: 72, 3: 16, 5: 7, 10: 3, 25: 1.2, 50: 0.5, 100: 0.3}
        big = {3: 58, 5: 25, 10: 11, 25: 4, 50: 1.3, 100: 0.7}
        fs_flop = {2: 92.3, 3: 4, 5: 2, 25: 0.6, 50: 0.4, 100: 0.3, 250: 0.14, 500: 0.09}
        fs_big = {2: 62, 3: 23.5, 5: 9.5, 25: 1.8, 50: 1.2, 100: 0.95, 250: 0.45, 500: 0.3}
        self.rabbit_numbers = {
            self.basegame_type: {1: flop, 2: flop, 3: big},
            self.freegame_type: {1: fs_flop, 2: fs_flop, 3: fs_big},
        }
        # Flop Time: pillows that triggered -> rabbits asleep from the start, and their numbers
        # (None: drawn like any rabbit that lands in Flop Time).
        self.rabbits_by_scatters = {3: 1, 4: 2, 5: 3}
        self.start_numbers = {
            3: None,
            4: {5: 54, 10: 33, 25: 10, 50: 1.7, 100: 0.5, 250: 0.45, 500: 0.35},
            5: {10: 66, 25: 28, 50: 4.6, 100: 0.6, 250: 0.45, 500: 0.35},
        }
        # Fluffle: every new rabbit that falls asleep doubles the number of every rabbit already
        # asleep (up to this) and adds free spins.
        self.number_cap = 5000
        self.spins_per_rabbit = 1
        # Never alone: a session that starts with one rabbit and has no second one by this free
        # spin gets one on it.
        self.never_alone_spin = 3
        # Spin modes: wins from `from` up to (not including) the max win are weighted down
        # smoothly, by (from / win) ** alpha, with alpha solved so the base mode's std dev is
        # `base_std`. Max-win books get `max_scale` of the frequency the reels give them
        # (game_weights.py).
        self.tail_shape = {"from": 5000.0, "base_std": 39.0, "max_scale": 1.0}

        self.freespin_triggers = {
            self.basegame_type: {3: 7, 4: 7, 5: 7},
            self.freegame_type: {n: 5 for n in range(3, 6)},
        }
        self.anticipation_triggers = {
            self.basegame_type: min(self.freespin_triggers[self.basegame_type].keys()) - 1,
            self.freegame_type: min(self.freespin_triggers[self.freegame_type].keys()) - 1,
        }
        # Reels (reels/make_reels.py)
        reels = {"BR0": "BR0.csv", "FR0": "FR0.csv"}
        self.reels = {}
        for r, f in reels.items():
            self.reels[r] = self.read_reels_csv(os.path.join(self.reels_path, f))

        self.padding_reels[self.basegame_type] = self.reels["BR0"]
        self.padding_reels[self.freegame_type] = self.reels["FR0"]

        # Pillows on a base board that is forced to trigger, in the proportions unforced play
        # shows (run.py --natural). There are no cascades, so the reveal is the trigger.
        natural_scatters = {3: 12281, 4: 462, 5: 8}  # 4,000,000 unforced base spins

        def freegame_distribution(criteria: str, quota: float, scatters: dict, min_win=None):
            conditions = {
                "reel_weights": {
                    self.basegame_type: {"BR0": 1},
                    self.freegame_type: {"FR0": 1},
                },
                "scatter_triggers": scatters,
                "force_wincap": False,
                "force_freegame": True,
            }
            if min_win is not None:
                conditions["min_win"] = min_win
            return Distribution(criteria=criteria, quota=quota, conditions=conditions)

        def spin_distributions(min_rabbits: int = 0) -> list:
            """Distributions of the modes played spin by spin (base, pillow_hunt, flop_spin).

            min_rabbits: rabbits that land on every base board at least (flop_spin: 1).
            """
            base_only = {
                "reel_weights": {self.basegame_type: {"BR0": 1}},
                "force_wincap": False,
                "force_freegame": False,
                "min_rabbits": min_rabbits,
            }
            distributions = [
                freegame_distribution("freegame", 0.1, natural_scatters),
                # A large tail sample from 500x up: the 500x-2,000x range and the max-win odds of a
                # spin mode rest on these books (about a quarter of them are 2,000x or more).
                freegame_distribution("freegame_tail", 0.12, natural_scatters, min_win=500),
                Distribution(criteria="0", quota=0.29, win_criteria=0.0, conditions=dict(base_only)),
                Distribution(criteria="basegame", quota=0.49, conditions=dict(base_only)),
            ]
            for d in distributions[:2]:
                d._conditions["min_rabbits"] = min_rabbits
            return distributions

        def feature_distributions(scatters: int, tail_min: float) -> list:
            """Distributions of the modes that go straight to Flop Time."""
            forced = {scatters: 1}
            return [
                freegame_distribution("freegame", 0.97, forced),
                freegame_distribution("freegame_tail", 0.03, forced, min_win=tail_min),
            ]

        def mode(name, cost, distributions, buy):
            return BetMode(
                name=name,
                cost=cost,
                rtp=self.rtp,
                max_win=self.wincap,
                auto_close_disabled=False,
                is_feature=not buy,
                is_buybonus=buy,
                distributions=distributions,
            )

        # Costs are each mode's natural value / RTP (MATH.md, "Anggaran").
        self.bet_modes = [
            mode("base", 1.0, spin_distributions(), False),
            mode("pillow_hunt", 3.0, spin_distributions(), False),
            mode("flop_spin", 3.7, spin_distributions(min_rabbits=1), False),
            mode("flop_time", 140.0, feature_distributions(3, 2000), True),
            mode("snuggle", 300.0, feature_distributions(4, 5000), True),
            mode("fluffle", 1000.0, feature_distributions(5, 10000), True),
        ]
