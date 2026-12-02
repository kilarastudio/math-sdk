from game_override import GameStateOverride


class GameState(GameStateOverride):
    """Gamestate for a single round."""

    def run_spin(self, sim: int, simulation_seed=None):
        self.reset_seed(sim)
        self.tail_attempts = 0
        self.repeat = True
        while self.repeat:
            self.reset_book()
            self.play_base_board()

            self.win_manager.update_gametype_wins(self.gametype)
            if self.check_fs_condition() and self.check_freespin_entry():
                self.run_freespin_from_base()

            self.evaluate_finalwin()
            self.check_repeat()

        if self.tail_attempts:
            self.record({"tail_attempts": self.tail_attempts})
        self.imprint_wins()

    def play_base_board(self):
        """Reveal, let every rabbit fall and draw its number (gone after the spin), pay."""
        self.draw_board(emit_event=False)
        self.land_extra_rabbits()
        self.reveal()
        self.rabbits_fall(self.new_rabbits(), sleep=False)
        self.evaluate_lines_board()

    def run_natural_spin(self) -> tuple:
        """One unconditioned base spin (run.py --natural). Returns (base win, pillows, rabbits)."""
        self.reset_book()
        self.create_board_reelstrips()
        self.land_extra_rabbits()
        landing = self.new_rabbits()
        self.rabbits_fall(landing, sleep=False)
        self.win_data = self.evaluate_lines_rabbits()
        return self.win_data["totalWin"], self.count_special_symbols("scatter"), len(landing)

    def run_natural_feature(self, scatters: int) -> dict:
        """One unconditioned Flop Time session as `scatters` pillows would trigger it (run.py --feature)."""
        self.reset_book()
        self.trigger_scatters = scatters
        self.tot_fs = self.config.freespin_triggers[self.config.basegame_type][scatters]
        self.run_freespin()
        return {
            "win": self.win_manager.running_bet_win,
            "rabbits": len(self.asleep),
            "top": max(self.numbers),
            "cells": len(self.body),
            "spins": self.fs,
            "flops": self.flop_count,
            "big_flops": self.big_flop_count,
            "never_alone": self.never_alone_count,
            "wild_win": self.wild_win,
        }

    def run_freespin(self):
        self.reset_fs_spin()
        self.enter_rabbits()
        while self.fs < self.tot_fs and not self.wincap_triggered:
            self.update_freespin()
            self.draw_board(emit_event=False)
            self.apply_sleepers()
            self.reveal()
            landing = self.new_rabbits()
            self.rabbits_fall(landing, sleep=True)
            extra = self.never_alone()
            if extra:
                self.rabbits_fall(extra, sleep=True, guaranteed=True)
            self.evaluate_lines_board()

            self.win_manager.update_gametype_wins(self.gametype)
            if self.check_fs_condition():
                self.update_fs_retrigger_amt()

        self.end_freespin()
