# Safe Job — 5×5, 15 Lines, Crew Wilds

Kilara's third game (working title). The rules below are what the simulation implements; the
game's rules page and paytable are written from this file. The design, its targets and the last
measurements are in MATH.md.

#### Summary

* 5 reels × 5 rows, 15 fixed lines. A line pays for 3, 4 or 5 like symbols from the leftmost
  reel. Only the highest win per line is paid; wins on different lines are added.
* 8 paying symbols (H1–H4, L1–L4), three crew wilds (WD Driver, WC Safecracker, WM Muscle)
  and a scatter (S). Crew land on reels 2–5 only; scatters on any reel.
* Max win 50,000× the base bet in every mode. Reaching it ends the round.
* High volatility. RTP 96.70% in every mode.

#### Paytable (multiples of the base bet, per line)

| symbol | 3    | 4    | 5    |
|--------|------|------|------|
| H1     | 1.5  | 6    | 25   |
| H2     | 1    | 3    | 12   |
| H3     | 0.5  | 2    | 8    |
| H4     | 0.4  | 1.5  | 6    |
| L1     | 0.3  | 0.7  | 2.5  |
| L2     | 0.2  | 0.5  | 2    |
| L3     | 0.1  | 0.4  | 1.5  |
| L4     | 0.1  | 0.3  | 1.2  |

A line made only of crew pays as H1. When a line starts with crew followed by a paying symbol,
it pays whichever is higher: the paying symbol's line or the crew-only line.

#### Lines (row per reel, 0 = top)

 1 22222   2 11111   3 33333   4 00000   5 44444
 6 01210   7 43234   8 12321   9 32123  10 21012
11 23432  12 01110  13 43334  14 10001  15 34443

#### Crew wilds

Every crew member is a wild and substitutes for every paying symbol (not the scatter). A line
win is multiplied by the **sum** of the multipliers of the crew on its winning positions that
carry more than ×1; a line with no such crew is paid ×1.

* **Driver (WD)** carries ×2.
* **Safecracker (WC)** lands in the base game showing ×2, ×3 or ×5 (weights 80 : 15 : 5).
* **Muscle (WM)** carries ×1 and fills its whole reel with Muscle wilds when it lands. Cells
  holding a scatter or another crew member keep them.

Order on every board: the board is revealed, Muscles fill their reels, then the lines
are paid.

#### The Job (free spins)

* 3, 4 or 5 scatters in the base game start The Job with 10 free spins. The number of
  scatters is its tier:
  - 3 scatters, **The Job**: a Safecracker at ×1 on reel 2.
  - 4 scatters, **Inside Job**: that Safecracker and a second one at ×2 on reel 2.
  - 5 scatters, **The Heist**: that Safecracker and two more at ×5 on reel 2.
  The starting Safecrackers take random cells among the three middle rows of reel 2.
* Drivers and Safecrackers that land in The Job are sticky for the rest of the feature.
  A Muscle acts only on the spin it lands, as in the base game.
* In The Job a Safecracker carries ×1 when it lands, and every time it is on a winning line it
  climbs one step of its ladder after the spin is paid:
  1 → 2 → 3 → 4 → 5 → 6 → 8 → 10 → 15 → 20 → 30 → 50 → 100 → 150 → 250 → 500 → 1,000 (top).
* Before every free spin each sticky Driver drives one reel to the left, keeping its row and
  its ×2. It passes over cells other sticky crew hold. A Driver on reel 1 drives off the board.
* The Getaway: every Driver that drives off lifts every Safecracker on the board two steps up
  the ladder, before the reels spin.
* Sticky crew cover whatever the reels show in their cells.
* Every scatter that lands during The Job adds one free spin.

#### Bet modes

| mode   | cost  | what it does |
|--------|-------|--------------|
| base   | 1×    | normal play |
| ante   | 2×    | The Job about 3× as often |
| bonus  | 100×  | starts The Job (3 scatters) |
| inside | 200×  | starts Inside Job (4 scatters) |
| heist  | 650×  | starts The Heist (5 scatters) |

A bought round's opening board shows its tier's scatters (3, 4 or 5); its own line wins are paid.

#### Events (beyond the SDK's standard ones)

Cells are {reel, row} with rows counting the padding row, like winInfo.

* `crewStart` — The Job begins: the crew it starts with (cell, crew, multiplier).
* `crewMove` — before a free spin: Drivers move (from, to; to is null when one drives off).
* `crewExpand` — Muscles fill their reels (reel, the Muscle's cell).
* `crewBoard` — every crew member on the board as the lines are paid (cell, crew, multiplier,
  sticky). Sent after the reveal and the crew actions on every board that holds crew.
* `crewGetaway` — after `crewMove`, when Drivers drove off: how many (drivers) and the
  Safecrackers that climbed (cell, new multiplier).
* `crewUpgrade` — after a free spin is paid: Safecrackers that climbed (cell, new multiplier).

The Safecracker's ladder value (for the dial beside the board) is in the events at every step:
`crewStart` gives each starting Safecracker's value, `crewBoard` (sent on every board of The Job,
which always holds a sticky Safecracker) gives every Safecracker's value as the lines are paid,
and `crewGetaway` and `crewUpgrade` give the new value of each Safecracker that climbed. A
Safecracker that lands during The Job starts at ×1 and first appears in that spin's `crewBoard`.

Pass 5 (2026-12-10): the Hacker (WH) and its `crewHack` event were removed.
