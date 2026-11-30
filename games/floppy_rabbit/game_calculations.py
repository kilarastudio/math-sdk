"""Ways pays where ways through a sleeping rabbit are paid times the Fluffle."""

from src.executables.executables import Executables


class GameCalculations(Executables):
    """Game specific calculations for Floppy Rabbit."""

    def evaluate_ways_fluffle(self, fluffle: int) -> dict:
        """Pay every symbol on reel 1 that runs 3+ reels left to right, wilds substituting.

        Per symbol: pay x (ways without a wild + fluffle x ways through at least one wild).
        A wild never stands on reel 1, so every way starts on a paying symbol.
        """
        board = self.board
        return_data = {"totalWin": 0, "wins": []}
        total = 0.0
        seen = []
        for cell in board[0]:
            sym = cell.name
            if sym in seen or sym in ("W", "S"):
                continue
            seen.append(sym)
            kind, ways_all, ways_plain = 0, 1, 1
            positions = []
            for reel, column in enumerate(board):
                same = [row for row, s in enumerate(column) if s.name == sym]
                wild = [row for row, s in enumerate(column) if s.name == "W"]
                if not same and not wild:
                    break
                kind += 1
                ways_all *= len(same) + len(wild)
                ways_plain *= len(same)
                positions += [{"reel": reel, "row": row} for row in sorted(same + wild)]
            if (kind, sym) not in self.config.paytable:
                continue
            pay = self.config.paytable[(kind, sym)]
            ways_wild = ways_all - ways_plain
            base_win = round(pay * ways_all, 2)
            win = round(pay * (ways_plain + fluffle * ways_wild), 2)
            total += win
            return_data["wins"].append(
                {
                    "symbol": sym,
                    "kind": kind,
                    "win": win,
                    "positions": positions,
                    "meta": {
                        "ways": ways_all,
                        "fluffleWays": ways_wild,
                        "globalMult": fluffle if ways_wild else 1,
                        "winWithoutMult": base_win,
                    },
                }
            )
        return_data["totalWin"] = round(total, 2)
        return return_data
