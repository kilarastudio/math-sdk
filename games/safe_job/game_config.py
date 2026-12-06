import os
from src.config.config import Config
from src.config.distributions import Distribution
from src.config.betmode import BetMode


class GameConfig(Config):
    """Safe Job: 5x5, 15 lines, four crew wilds. Design and targets: MATH.md."""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        super().__init__()
        self.game_id = "safe_job"
        self.game_name = "safe_job"
        self.provider_name = "kilara"
        self.provider_numer = 0
        self.working_name = "Safe Job"
        self.wincap = 50000.0
        self.win_type = "lines"
        self.rtp = 0.967
        self.construct_paths()

        self.num_reels = 5
        self.num_rows = [5] * self.num_reels

        # Pays for 3, 4 and 5 of a kind on one line, in multiples of the base bet (15 lines).
        line_pays = {
            "H1": (1.5, 6.0, 25.0),
            "H2": (1.0, 3.0, 12.0),
            "H3": (0.5, 2.0, 8.0),
            "H4": (0.4, 1.5, 6.0),
            "L1": (0.3, 0.7, 2.5),
            "L2": (0.2, 0.5, 2.0),
            "L3": (0.1, 0.4, 1.5),
            "L4": (0.1, 0.3, 1.2),
        }
        self.paytable = {(k, sym): v for sym, pays in line_pays.items() for k, v in zip((3, 4, 5), pays)}
        # A line made of crew alone pays as H1.
        for k, v in zip((3, 4, 5), line_pays["H1"]):
            self.paytable[(k, "W")] = v

        self.paylines = {
            i + 1: line
            for i, line in enumerate(
                [
                    [2, 2, 2, 2, 2], [1, 1, 1, 1, 1], [3, 3, 3, 3, 3], [0, 0, 0, 0, 0], [4, 4, 4, 4, 4],
                    [0, 1, 2, 1, 0], [4, 3, 2, 3, 4], [1, 2, 3, 2, 1], [3, 2, 1, 2, 3], [2, 1, 0, 1, 2],
                    [2, 3, 4, 3, 2], [0, 1, 1, 1, 0], [4, 3, 3, 3, 4], [1, 0, 0, 0, 1], [3, 4, 4, 4, 3],
                ]
            )
        }

        self.include_padding = True
        # Crew: WD Driver, WC Safecracker, WM Muscle, WH Hacker. All four are wild.
        self.crew = ("WD", "WC", "WM", "WH")
        self.special_symbols = {"wild": list(self.crew), "scatter": ["S"], "multiplier": list(self.crew)}

        # Multipliers each crew member carries when it lands. The Hacker copies the highest
        # multiplier on the board, at least hacker_min. A line is paid times the sum of the
        # multipliers of the crew on it (no crew multiplier above 1: x1).
        self.crew_mult = {"WD": 2, "WC": 2, "WM": 1}
        # Base game: a Safecracker lands showing one of these multipliers (multiplier: weight).
        self.base_safecracker_mults = {2: 80, 3: 15, 5: 5}
        # In The Job a Safecracker starts at x1 and climbs safecracker_ladder.
        self.job_crew_mult = {"WD": 2, "WC": 1, "WM": 1}
        self.hacker_min = 2
        # The Job: a Safecracker steps up this ladder every time it is part of a win.
        # Reels (0-based) where the crew a round starts with is placed.
        self.start_reels = (1,)
        self.start_rows = (1, 2, 3)  # rows (0-based) the starting crew take: the three middle rows
        self.safecracker_ladder = (1, 2, 3, 4, 5, 6, 8, 10, 15, 20, 30, 50, 100, 150, 250, 500, 1000)
        # The Getaway: when a Driver drives off reel 1, every Safecracker climbs this many steps.
        self.getaway_steps = 2

        # Scatters that start The Job -> free spins. Every scatter that lands during The Job adds
        # one spin.
        self.fs_by_scatters = {3: 10, 4: 10, 5: 10}
        self.freespin_triggers = {
            self.basegame_type: dict(self.fs_by_scatters),
            self.freegame_type: {n: n for n in range(1, 21)},
        }
        self.anticipation_triggers = {self.basegame_type: 2, self.freegame_type: 99}

        reels = {"BR0": "BR0.csv", "FR0": "FR0.csv"}
        self.reels = {r: self.read_reels_csv(os.path.join(self.reels_path, f)) for r, f in reels.items()}
        self.padding_reels[self.basegame_type] = self.reels["BR0"]
        self.padding_reels[self.freegame_type] = self.reels["FR0"]

        # The Job always starts with job_start_crew, sticky: (crew, multiplier). The scatters that
        # started it decide its tier and the extra crew: 3 The Job, 4 Inside Job, 5 The Heist.
        # The bought modes are these tiers (their opening boards show 3, 4 and 5 scatters).
        self.job_start_crew = [("WC", 1)]
        self.tier_start_crew = {3: [], 4: [("WC", 2)], 5: [("WC", 5), ("WC", 5)]}
        self.mode_tier = {"bonus": 3, "inside": 4, "heist": 5}

        # Scatters at the reveal of a base board forced to trigger: the mix unforced play gives
        # (run.py --natural).
        natural_scatters = {3: 65400, 4: 3409, 5: 81}

        # Books at or above BIGWIN_MIN get their own sample ("bigwin") and their own share of the RTP
        # in game_optimization.py; books that reach the max win are sampled as "wincap".
        self.bigwin_min = 5000

        def fs_dist(criteria, quota, scatters, min_win=None, wincap=False):
            conditions = {
                "reel_weights": {self.basegame_type: {"BR0": 1}, self.freegame_type: {"FR0": 1}},
                "scatter_triggers": scatters,
                "force_wincap": wincap,
                "force_freegame": True,
            }
            if min_win is not None:
                conditions["min_win"] = min_win
            return Distribution(criteria=criteria, quota=quota, win_criteria=self.wincap if wincap else None, conditions=conditions)

        def spin_distributions():
            base_only = {"reel_weights": {self.basegame_type: {"BR0": 1}}, "force_wincap": False, "force_freegame": False}
            return [
                fs_dist("wincap", 0.0001, {3: 1, 4: 1, 5: 2}, wincap=True),
                fs_dist("bigwin", 0.006, natural_scatters, min_win=self.bigwin_min),
                fs_dist("freegame", 0.14, natural_scatters),
                Distribution(criteria="0", quota=0.35, win_criteria=0.0, conditions=dict(base_only)),
                Distribution(criteria="basegame", quota=0.5039, conditions=dict(base_only)),
            ]

        def buy_distributions(tier, bigwin_quota):
            return [
                fs_dist("wincap", 0.0002, {tier: 1}, wincap=True),
                fs_dist("bigwin", bigwin_quota, {tier: 1}, min_win=self.bigwin_min),
                fs_dist("freegame", 0.9998 - bigwin_quota, {tier: 1}),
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

        # Costs: MATH.md, "Anggaran". The weights come from the SDK optimizer (game_optimization.py).
        self.bet_modes = [
            mode("base", 1.0, spin_distributions(), False),
            mode("ante", 2.0, spin_distributions(), False),
            mode("bonus", 100.0, buy_distributions(3, 0.008), True),
            mode("inside", 200.0, buy_distributions(4, 0.015), True),
            mode("heist", 650.0, buy_distributions(5, 0.06), True),
        ]
