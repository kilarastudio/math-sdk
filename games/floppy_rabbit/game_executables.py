"""Flop Wild: rabbits land, fall sideways into wilds, and sleep through Flop Time."""

import random

from game_calculations import GameCalculations
from game_events import rabbits_enter_event, rabbit_flop_event
from src.calculations.ways import Ways
from src.events.events import update_freespin_event, reveal_event


class GameExecutables(GameCalculations):
    """Game specific executable functions."""

    def reset_rabbits(self):
        """No rabbit asleep, no wild cell kept."""
        self.asleep = []  # one entry per sleeping rabbit: its cells, the landing cell first
        self.body = set()  # every cell a sleeping rabbit covers

    def fluffle(self) -> int:
        """2 ** (rabbits asleep - 1) in Flop Time, capped; always 1 in the base game."""
        if self.gametype != self.config.freegame_type or not self.asleep:
            return 1
        return min(2 ** (len(self.asleep) - 1), self.config.fluffle_cap)

    def set_wild(self, reel: int, row: int):
        self.board[reel][row] = self.create_symbol("W")

    def free_for_body(self, reel: int, row: int, covered: set) -> bool:
        """A rabbit may fall onto a cell of reels 2-5 that holds no pillow, rabbit or body."""
        return (
            reel in self.config.rabbit_reels
            and (reel, row) not in covered
            and self.board[reel][row].name not in ("W", "S")
        )

    def flop(self, reel: int, row: int, covered: set) -> list:
        """The rabbit on (reel, row) falls left or right; returns its cells, the landing cell first.

        Big Flop (3 cells) is tried first with chance big_flop, else Flop (2 cells); when the
        chosen length has no room either way the other is tried, and with no room at all the
        rabbit keeps its one cell.
        """
        lengths = (3, 2) if random.random() < self.config.big_flop else (2, 3)
        for length in lengths:
            options = []
            for direction in (-1, 1):
                cells = [(reel + direction * k, row) for k in range(1, length)]
                if all(self.free_for_body(r, y, covered) for r, y in cells):
                    options.append(cells)
            if options:
                cells = random.choice(options)
                for r, y in cells:
                    self.set_wild(r, y)
                return [(reel, row)] + cells
        return [(reel, row)]

    def new_rabbits(self) -> list:
        """Rabbits on the revealed board that are not asleep already, reel by reel."""
        return [
            (reel, row)
            for reel in self.config.rabbit_reels
            for row in range(self.config.num_rows[reel])
            if self.board[reel][row].name == "W" and (reel, row) not in self.body
        ]

    def rabbits_fall(self, landing: list, sleep: bool, guaranteed: bool = False):
        """Every rabbit in `landing` falls in turn. In Flop Time it then sleeps until the end."""
        covered = set(self.body)
        for reel, row in landing:
            if (reel, row) in covered:
                continue
            cells = self.flop(reel, row, covered)
            covered.update(cells)
            self.flop_count += 1
            self.big_flop_count += len(cells) == 3
            if sleep:
                self.asleep.append(cells)
                self.body.update(cells)
            rabbit_flop_event(self, cells, guaranteed)
        self.get_special_symbols_on_board()

    def apply_sleepers(self):
        """Flop Time: every cell a sleeping rabbit covers stays wild on the new board."""
        for reel, row in self.body:
            self.set_wild(reel, row)
        self.get_special_symbols_on_board()

    def never_alone(self) -> list:
        """A lone starting rabbit with no company by the named free spin gets one now."""
        if self.fs != self.config.never_alone_spin or self.start_rabbits != 1 or len(self.asleep) != 1:
            return []
        free = [
            (reel, row)
            for reel in self.config.rabbit_reels
            for row in range(self.config.num_rows[reel])
            if (reel, row) not in self.body and self.board[reel][row].name != "S"
        ]
        if not free:
            return []
        reel, row = random.choice(free)
        self.set_wild(reel, row)
        self.never_alone_count += 1
        return [(reel, row)]

    def land_extra_rabbits(self):
        """Flop Spin: if fewer rabbits than the mode names stand on the board, more land on cells
        of reels 2-5 that hold no pillow or rabbit. They are on the board before it is revealed."""
        need = self.get_current_distribution_conditions().get("min_rabbits", 0)
        have = len(self.new_rabbits())
        if have >= need:
            return
        free = [
            (reel, row)
            for reel in self.config.rabbit_reels
            for row in range(self.config.num_rows[reel])
            if self.board[reel][row].name not in ("W", "S")
        ]
        for reel, row in random.sample(free, need - have):
            self.set_wild(reel, row)
            self.extra_rabbit_count += 1
        self.get_special_symbols_on_board()

    def rabbits_for(self, scatters: int) -> int:
        return self.config.rabbits_by_scatters[min(scatters, max(self.config.rabbits_by_scatters))]

    def enter_rabbits(self):
        """Flop Time starts with the rabbits the pillows bring, asleep on an empty board."""
        self.reset_rabbits()
        n = self.rabbits_for(self.trigger_scatters)
        self.start_rabbits = n
        # Place them on a blank board of plain cells; only pillows and rabbits block a fall.
        self.board = [[self.create_symbol("L4") for _ in range(rows)] for rows in self.config.num_rows]
        cells = [(reel, row) for reel in self.config.rabbit_reels for row in range(self.config.num_rows[reel])]
        for _ in range(n):
            reel, row = random.choice([c for c in cells if c not in self.body])
            self.set_wild(reel, row)
            body = self.flop(reel, row, set(self.body))
            self.asleep.append(body)
            self.body.update(body)
            self.flop_count += 1
            self.big_flop_count += len(body) == 3
        rabbits_enter_event(self)

    def run_freespin_from_base(self, scatter_key: str = "scatter") -> None:
        """Remember how many pillows triggered: they decide how many rabbits come."""
        self.trigger_scatters = self.count_special_symbols(scatter_key)
        super().run_freespin_from_base(scatter_key)

    def evaluate_ways_board(self):
        """Pay the board, record the wins, send the win events."""
        self.win_data = self.evaluate_ways_fluffle(self.fluffle())
        if self.win_data["totalWin"] > 0:
            Ways.record_ways_wins(self)
            self.win_manager.update_spinwin(self.win_data["totalWin"])
            # Counter: the part of the win paid through ways that use a rabbit.
            for w in self.win_data["wins"]:
                pay = self.config.paytable[(w["kind"], w["symbol"])]
                self.wild_win += w["win"] - pay * (w["meta"]["ways"] - w["meta"]["fluffleWays"])
        Ways.emit_wayswin_events(self)

    def reveal(self):
        reveal_event(self)

    def update_freespin(self) -> None:
        """Called before a new reveal during free spins. Sleeping rabbits stay."""
        self.fs += 1
        update_freespin_event(self)
        self.win_manager.reset_spin_win()
        self.win_data = {}
