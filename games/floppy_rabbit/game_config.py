import os
from src.config.config import Config
from src.config.distributions import Distribution
from src.config.betmode import BetMode


class GameConfig(Config):
    """Floppy Rabbit: 5x4 ways, Flop Wild. Design and targets: MATH.md."""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        super().__init__()
        self.game_id = "floppy_rabbit"
        self.game_name = "floppy_rabbit"
        self.provider_name = "kilara"
        self.provider_numer = 0
        self.working_name = "Floppy Rabbit"
        self.wincap = 25000.0
        self.win_type = "ways"
        self.rtp = 0.967
        self.construct_paths()

        # Game Dimensions: 5 reels x 4 rows, 1,024 ways.
        self.num_reels = 5
        self.num_rows = [4] * self.num_reels
        # Pay per way for 3, 4 and 5 of a kind (multiples of 0.1, so every win is one too).
        pays = {
            "H1": (0.2, 0.5, 1.0),
            "H2": (0.2, 0.4, 0.8),
            "H3": (0.1, 0.3, 0.6),
            "H4": (0.1, 0.2, 0.5),
            "L1": (0.1, 0.2, 0.4),
            "L2": (0.1, 0.2, 0.3),
            "L3": (0.1, 0.2, 0.3),
            "L4": (0.1, 0.2, 0.3),
        }
        self.paytable = {(kind, sym): value for sym, values in pays.items() for kind, value in zip((3, 4, 5), values)}

        self.include_padding = True
        self.special_symbols = {"wild": ["W"], "scatter": ["S"]}

        # Flop Wild. A rabbit lands on reels 2-5 and falls left or right: Flop covers 2 cells,
        # Big Flop 3. Reel 1, pillows and other rabbits are never covered.
        self.rabbit_reels = (1, 2, 3, 4)
        self.big_flop = 0.2
        # Flop Time: pillows that triggered -> rabbits asleep from the start.
        self.rabbits_by_scatters = {3: 1, 4: 2, 5: 3}
        # Fluffle = 2 ** (rabbits asleep - 1), up to this.
        self.fluffle_cap = 256
        # Never alone: a session that starts with one rabbit and has no second one by this free
        # spin gets one on it.
        self.never_alone_spin = 5

        self.freespin_triggers = {
            self.basegame_type: {3: 10, 4: 10, 5: 10},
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
        natural_scatters = {3: 55658, 4: 2035, 5: 24}  # 20,000,000 unforced base spins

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
                # A large tail sample: the max-win odds of a spin mode rest on these books.
                freegame_distribution("freegame_tail", 0.03, natural_scatters, min_win=2000),
                Distribution(criteria="0", quota=0.38, win_criteria=0.0, conditions=dict(base_only)),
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
            mode("flop_spin", 2.3, spin_distributions(min_rabbits=1), False),
            mode("flop_time", 139.0, feature_distributions(3, 2000), True),
            mode("snuggle", 235.0, feature_distributions(4, 2000), True),
            mode("fluffle", 1000.0, feature_distributions(5, 10000), True),
        ]
