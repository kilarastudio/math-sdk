# Floppy Lop — 5×5, 15 lines, numbered rabbits

Kilara's second slot. The rules below are what the simulation implements; the game's rules page
and paytable are written from this file. The design, its targets and the last measurements are in
MATH.md.

#### Summary

* 5 reels × 5 rows, 15 fixed lines. Wins pay left to right from reel 1, for 3 or more adjacent
  reels on a line. A win pays the symbol's line pay × the multiplier of the line.
* 8 paying symbols (H1–H4, L1–L4), the rabbit wild (W) and the pillow scatter (S, at most one
  per reel).
* Max win 50,000× the base bet in every mode. Reaching it ends the round.
* High volatility. RTP 96.70% in every mode.

#### Paytable (per line, multiples of the base bet)

| symbol | 3   | 4   | 5    |
|--------|-----|-----|------|
| H1     | 1.2 | 4.0 | 12.0 |
| H2     | 0.8 | 2.5 | 8.0  |
| H3     | 0.6 | 2.0 | 5.0  |
| H4     | 0.5 | 1.2 | 4.0  |
| L1     | 0.3 | 0.6 | 2.0  |
| L2     | 0.2 | 0.6 | 1.5  |
| L3     | 0.2 | 0.5 | 1.2  |
| L4     | 0.2 | 0.5 | 1.2  |

Every pay is a multiple of 0.1 and rabbit numbers are whole, so every win is a multiple of 0.1×
the base bet.

#### Lines (row per reel, 0 = top row)

1: 0 0 0 0 0    2: 1 1 1 1 1    3: 2 2 2 2 2    4: 3 3 3 3 3    5: 4 4 4 4 4
6: 0 1 2 1 0    7: 4 3 2 3 4    8: 1 2 3 2 1    9: 3 2 1 2 3   10: 2 1 0 1 2
11: 2 3 4 3 2   12: 0 0 1 0 0   13: 4 4 3 4 4   14: 1 0 0 0 1   15: 3 4 4 4 3

#### The rabbit

* The rabbit lands on reels 2–5 only. It is wild and substitutes for every paying symbol.
* When it lands it falls left or right onto 1 more cell (Flop) or 2 more cells (Big Flop) of its
  own row. Every cell under its body is wild.
* It never falls onto reel 1, a pillow, another rabbit or a cell another rabbit already
  covers. If a Big Flop has no room it falls as a Flop; with no room at all it keeps its one
  cell. Direction and length are decided by the round, not by the player.
* Rabbits fall one after another, reel by reel from reel 2, top to bottom.
* Every rabbit carries a number. A line win that crosses rabbits is paid × the sum of their
  numbers; a rabbit counts once however many of its cells the line uses. A line without a
  rabbit pays × 1.
* Numbers in the base game: Flop ×2, ×3, ×5, ×10, ×25, ×50 or ×100; Big Flop ×3 to ×100.
* Base game: the rabbit leaves after the spin.

#### Flop Time (free spins)

* 3, 4 or 5 pillows award 7 free spins:
  * 3 pillows (Bonus): 1 rabbit already asleep on the board.
  * 4 pillows (Super): 2 rabbits asleep, each ×5 to ×500.
  * 5 pillows (Epic): 3 rabbits asleep, each ×10 to ×500.
* A sleeping rabbit stays where it is, wild, with its number, until Flop Time ends. A new rabbit
  that lands falls the same way and falls asleep too.
* Numbers of rabbits that land in Flop Time (and of the Bonus starting rabbit): ×2, ×3, ×5,
  ×25, ×50, ×100, ×250 or ×500.
* Fluffle: every new rabbit that falls asleep doubles the number of every rabbit already asleep
  (up to ×5,000) and adds 1 free spin.
* Never alone: if Flop Time started with one rabbit and no second rabbit has come by free
  spin 3, one rabbit lands on free spin 3, on a cell without a pillow or a rabbit, and falls
  asleep like the others.
* 3 or more pillows on a free spin award 5 more spins. Pillows under a sleeping rabbit do not
  count.
* A round with Flop Time always pays something: the books hold no Flop Time round that returns
  nothing.

#### Modes

Mode names are the same in the math, the game and the replay (Stake social rules).

| mode        | cost   | what it is                                                     |
|-------------|--------|----------------------------------------------------------------|
| base        | 1×     | normal play                                                    |
| pillow_hunt | 3×     | Flop Time triggers about 6 times as often                      |
| flop_spin   | 3.7×   | at least one rabbit lands on every base spin                   |
| flop_time   | 140×   | Flop Time straight away with 3 pillows: one rabbit (Bonus)     |
| snuggle     | 300×   | Flop Time straight away with 4 pillows: two rabbits (Super)    |
| fluffle     | 1,000× | Flop Time straight away with 5 pillows: three rabbits (Epic)   |

A bought round shows exactly the pillows its mode names.

Flop Spin: when fewer than one rabbit stands on reels 2–5 of the revealed base board, one lands
on a cell of reels 2–5 without a pillow or a rabbit before the board is revealed. Everything
else, Flop Time included, plays as in the base game.
