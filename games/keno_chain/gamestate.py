"""One round: book `sim` is a round of class `sim % classes` of the mode, with its own draw order
and its own numbers."""

import random
from itertools import accumulate

from game_override import GameStateOverride
from game_calculations import mode_classes, HIT, KILAU


class GameState(GameStateOverride):
    _modes = {}

    def classes_for(self, mode: str) -> tuple:
        """(class keys in a fixed order, {group key: (patterns, cumulative weights)}) of a mode."""
        if mode not in self._modes:
            level, picks, draws, options = self.config.mode_parts(mode)
            classes, groups = mode_classes(
                picks, draws, options, level in self.config.soft_levels, self.config.max_extra,
                self.config.lucky_values, self.config.board_numbers,
            )
            drawn_from = {}
            for key, (patterns, weights) in groups.items():
                top = max(weights)
                drawn_from[key] = (patterns, list(accumulate(w / top for w in weights)))
            self._modes[mode] = (sorted(classes), drawn_from)
        return self._modes[mode]

    def deal_numbers(self, pattern: list, picks: int, kilau: int, drawn_values: tuple) -> tuple:
        """A board that shows this pattern: selected numbers, lucky numbers with their values, and
        the draw in order."""
        board = range(1, self.config.board_numbers + 1)
        selected = sorted(random.sample(board, picks))
        others = [n for n in board if n not in selected]
        marked = sorted(random.sample(others, kilau))
        plain = [n for n in others if n not in marked]
        hits = random.sample(selected, pattern.count(HIT))
        glows = random.sample(marked, pattern.count(KILAU))
        misses = random.sample(plain, len(pattern) - len(hits) - len(glows))
        # the lucky balls drawn carry the class's values; the others show a value of their own
        faces = list(self.config.lucky_values)
        chances = [self.config.lucky_values[v] for v in faces]
        value_of = {n: random.choices(faces, chances)[0] for n in marked}
        for n, v in zip(glows, random.sample(drawn_values, len(drawn_values))):
            value_of[n] = v
        numbers = [hits.pop() if ball == HIT else glows.pop() if ball == KILAU else misses.pop() for ball in pattern]
        return selected, marked, [value_of[n] for n in marked], numbers

    def run_spin(self, sim, simulation_seed=None):
        self.reset_seed(sim)
        self.repeat = True
        while self.repeat:
            self.reset_book()
            level, picks, draws, _ = self.config.mode_parts(self.betmode)
            keys, drawn_from = self.classes_for(self.betmode)
            key = keys[sim % len(keys)]
            kilau, hits, run, values = key
            patterns, cumulative = drawn_from[(kilau, hits, run, len(values))]
            pattern = list(random.choices(patterns, cum_weights=cumulative)[0])
            selected, marked, marked_values, numbers = self.deal_numbers(pattern, picks, kilau, values)
            result = self.evaluate_class(level, picks, key)

            self.win_manager.update_spinwin(result["win"])
            self.win_manager.update_gametype_wins(self.gametype)
            self.book.add_event(
                {
                    "index": len(self.book.events),
                    "type": "draw",
                    "level": level,
                    "picks": picks,
                    "draws": draws,
                    # balls drawn after the regular draw, while the chain was alive
                    "extra": len(pattern) - draws,
                    "selected": selected,
                    "kilau": marked,
                    # the multiplier each lucky number shows, in the order of "kilau"
                    "kilauValues": marked_values,
                    # a lucky round: this level marks 1 number, this round marks 3
                    "kilauRound": kilau > self.config.level_kilau[level],
                    "numbers": numbers,
                    "pattern": pattern,
                    "hits": result["hits"],
                    "streak": result["streak"],
                    "kilauHits": len(values),
                    "multiplier": result["ladder"],
                    "luckyMultiplier": result["lucky"],
                    "pay": int(round(result["pay"] * 100)),
                }
            )
            self.evaluate_finalwin()
        self.imprint_wins()

    def run_freespin(self):
        pass
