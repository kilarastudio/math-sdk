"""Numbered rabbits: they land, fall sideways into wilds, and sleep through Flop Time."""

import random

from game_calculations import GameCalculations
from game_events import rabbits_enter_event, rabbit_flop_event
from src.calculations.lines import Lines
from src.events.events import update_freespin_event, reveal_event


class GameExecutables(GameCalculations):
    """Game specific executable functions."""

    def reset_rabbits(self):
        """No rabbit on the board, no wild cell kept."""
        self.asleep = []  # one entry per rabbit: its cells, the landing cell first
        self.numbers = []  # the number each rabbit carries, same order
        self.body = set()  # every cell a rabbit covers
        self.owner = {}  # cell -> index of the rabbit that covers it

    def draw_number(self, table: dict) -> int:
        values = list(table)
        return random.choices(values, weights=[table[v] for v in values])[0]

    def add_rabbit(self, cells: list, number: int):
        index = len(self.numbers)
        self.asleep.append(cells)
        self.numbers.append(number)
        self.body.update(cells)
        for cell in cells:
            self.owner[cell] = index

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
        """Every rabbit in `landing` falls in turn and draws its number.

        In Flop Time it then sleeps until the end: its arrival doubles the number of every rabbit
        already asleep (Fluffle) and adds free spins. In the base game it leaves after the spin.
        """
        for reel, row in landing:
            if (reel, row) in self.body:
                continue
            cells = self.flop(reel, row, set(self.body))
            self.flop_count += 1
            self.big_flop_count += len(cells) == 3
            extra = 0
            if sleep:
                self.numbers = [min(n * 2, self.config.number_cap) for n in self.numbers]
                extra = self.config.spins_per_rabbit
                self.tot_fs += extra
            self.add_rabbit(cells, self.draw_number(self.config.rabbit_numbers[self.gametype][len(cells)]))
            rabbit_flop_event(self, cells, guaranteed, extra)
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
        table = self.config.start_numbers[min(self.trigger_scatters, max(self.config.start_numbers))]
        for _ in range(n):
            reel, row = random.choice([c for c in cells if c not in self.body])
            self.set_wild(reel, row)
            body = self.flop(reel, row, set(self.body))
            self.add_rabbit(body, self.draw_number(table or self.config.rabbit_numbers[self.config.freegame_type][len(body)]))
            self.flop_count += 1
            self.big_flop_count += len(body) == 3
        rabbits_enter_event(self)

    def run_freespin_from_base(self, scatter_key: str = "scatter") -> None:
        """Remember how many pillows triggered: they decide how many rabbits come."""
        self.trigger_scatters = self.count_special_symbols(scatter_key)
        super().run_freespin_from_base(scatter_key)

    def evaluate_lines_board(self):
        """Pay the board, record the wins, send the win events."""
        self.win_data = self.evaluate_lines_rabbits()
        if self.win_data["totalWin"] > 0:
            Lines.record_lines_wins(self)
            self.win_manager.update_spinwin(self.win_data["totalWin"])
            # Counter: the part of the win paid on lines that cross a rabbit.
            self.wild_win += sum(w["win"] for w in self.win_data["wins"] if w["meta"]["rabbits"])
        Lines.emit_linewin_events(self)

    def reveal(self):
        reveal_event(self)

    def update_freespin(self) -> None:
        """Called before a new reveal during free spins. Sleeping rabbits stay."""
        self.fs += 1
        update_freespin_event(self)
        self.win_manager.reset_spin_win()
        self.win_data = {}
