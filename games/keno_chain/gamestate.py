"""One round: book `sim` is a round of class `sim % classes` of the mode, with its own draw order
and its own numbers."""

import random
from itertools import accumulate

from game_override import GameStateOverride
from game_calculations import mode_classes, MISS, HIT, KILAU
from bonus_calculations import Bonus, book_plan, value_combos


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

    _bonus = {}

    def bonus_for(self, mode: str) -> tuple:
        """(the exact distribution of a bonus mode, its plan: one (total, probability) per book)."""
        if mode not in self._bonus:
            self._bonus.clear()  # a mode's layers are large: keep one mode at a time
            level, picks = mode.rsplit("_", 1)
            bonus = Bonus(level, int(picks))
            self._bonus[mode] = (bonus, book_plan(bonus, self.config.min_books))
        return self._bonus[mode]

    def run_bonus(self, sim: int):
        """A purchase of a bonus level: five draws on the same numbers, the chain carried."""
        config = self.config
        level, picks, balls, _ = config.mode_parts(self.betmode)
        bonus, plan = self.bonus_for(self.betmode)
        total, _ = plan[sim]
        draws = bonus.sample(total, random)
        board = range(1, config.board_numbers + 1)
        selected = sorted(random.sample(board, picks))
        others = [n for n in board if n not in selected]
        faces = list(config.lucky_values)
        chances = [config.lucky_values[v] for v in faces]
        links = bonus.start
        paid = 0
        cap = int(round(config.mode_cap[self.betmode] * 100))
        for at, (hits, drawn, lucky, after, tenths) in enumerate(draws):
            marked = sorted(random.sample(others, bonus.marked))
            plain = [n for n in others if n not in marked]
            pattern = [HIT] * hits + [KILAU] * drawn + [MISS] * (balls - hits - drawn)
            random.shuffle(pattern)
            hit_numbers = random.sample(selected, hits)
            glows = random.sample(marked, drawn)
            misses = random.sample(plain, balls - hits - drawn)
            value_of = {n: random.choices(faces, chances)[0] for n in marked}
            if drawn:
                # a draw that pays nothing may show any values; a paying draw shows its multiplier
                combos, weights = value_combos(config.lucky_values, drawn, lucky)
                for n, v in zip(glows, random.choices(combos, weights)[0]):
                    value_of[n] = v
            numbers = [hit_numbers.pop() if ball == HIT else glows.pop() if ball == KILAU else misses.pop() for ball in pattern]
            paid = min(cap, paid + tenths * 10)
            self.book.add_event(
                {
                    "index": len(self.book.events),
                    "type": "draw",
                    "level": level,
                    "picks": picks,
                    "draws": balls,
                    "extra": 0,
                    # the draw's place in the purchase
                    "round": at + 1,
                    "rounds": len(draws),
                    "selected": selected,
                    "kilau": marked,
                    "kilauValues": [value_of[n] for n in marked],
                    "kilauRound": False,
                    "numbers": numbers,
                    "pattern": pattern,
                    "hits": hits,
                    "kilauHits": drawn,
                    # the chain before and after this draw's hits, and the multiplier it gives the draw
                    "linksBefore": links,
                    "links": after,
                    "multiplier": config.bonus_ladder[min(after // bonus.step, len(config.bonus_ladder) - 1)],
                    "luckyMultiplier": lucky,
                    "pay": bonus.table[hits] * 10,
                    # this draw's win and the purchase's total so far, in hundredths of the base bet
                    "win": tenths * 10,
                    "total": paid,
                }
            )
            links = after
        assert paid == min(cap, total * 10), (self.betmode, sim, paid, total)
        self.win_manager.update_spinwin(paid / 100)
        self.win_manager.update_gametype_wins(self.gametype)
        self.evaluate_finalwin()

    def run_spin(self, sim, simulation_seed=None):
        self.reset_seed(sim)
        self.repeat = True
        while self.repeat:
            self.reset_book()
            level, picks, draws, _ = self.config.mode_parts(self.betmode)
            if level in self.config.bonus_levels:
                self.run_bonus(sim)
                continue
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
