"""Line pays where a win that crosses rabbits is paid times the sum of their numbers."""

from src.executables.executables import Executables


class GameCalculations(Executables):
    """Game specific calculations for Floppy Lop."""

    def evaluate_lines_rabbits(self) -> dict:
        """Pay every line that runs 3+ reels left to right from reel 1, rabbits substituting.

        A rabbit never stands on reel 1, so every line starts on a paying symbol (or a pillow,
        which pays nothing). The line's multiplier is the sum of the numbers of the rabbits it
        crosses, each rabbit once however many of its cells the line uses; 1 without a rabbit.
        """
        board = self.board
        return_data = {"totalWin": 0, "wins": []}
        total = 0.0
        for line_index, line in self.config.paylines.items():
            sym = board[0][line[0]].name
            if sym in ("W", "S"):
                continue
            kind = 1
            crossed = []
            for reel in range(1, len(line)):
                name = board[reel][line[reel]].name
                if name == sym:
                    kind += 1
                elif name == "W":
                    kind += 1
                    rabbit = self.owner[(reel, line[reel])]
                    if rabbit not in crossed:
                        crossed.append(rabbit)
                else:
                    break
            if (kind, sym) not in self.config.paytable:
                continue
            pay = self.config.paytable[(kind, sym)]
            mult = sum(self.numbers[r] for r in crossed) if crossed else 1
            win = round(pay * mult, 2)
            total += win
            return_data["wins"].append(
                {
                    "symbol": sym,
                    "kind": kind,
                    "win": win,
                    "positions": [{"reel": reel, "row": line[reel]} for reel in range(kind)],
                    "meta": {
                        "lineIndex": line_index,
                        "multiplier": mult,
                        "rabbits": list(crossed),
                        "winWithoutMult": pay,
                    },
                }
            )
        return_data["totalWin"] = round(total, 2)
        return return_data
