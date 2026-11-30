# Floppy Rabbit — 1,024 Ways with Flop Wild

Kilara's second slot. The rules below are what the simulation implements; the game's rules page
and paytable are written from this file. The design, its targets and the last measurements are in
MATH.md.

#### Summary

* 5 reels × 4 rows, 1,024 ways. Wins pay left to right from reel 1, for 3 or more adjacent
  reels. A win pays the symbol's pay per way × the number of ways.
* 8 paying symbols (H1–H4, L1–L4), the rabbit wild (W) and the pillow scatter (S).
* Max win 25,000× the base bet in every mode. Reaching it ends the round.
* High volatility. RTP 96.70% in every mode.

#### Paytable (per way, multiples of the base bet)

| symbol | 3   | 4   | 5   |
|--------|-----|-----|-----|
| H1     | 0.2 | 0.5 | 1.0 |
| H2     | 0.2 | 0.4 | 0.8 |
| H3     | 0.1 | 0.3 | 0.6 |
| H4     | 0.1 | 0.2 | 0.5 |
| L1     | 0.1 | 0.2 | 0.4 |
| L2     | 0.1 | 0.2 | 0.3 |
| L3     | 0.1 | 0.2 | 0.3 |
| L4     | 0.1 | 0.2 | 0.3 |

Every pay is a multiple of 0.1 and ways and Fluffle are whole numbers, so every win is a
multiple of 0.1× the base bet.

#### Flop Wild

* The rabbit lands on reels 2–5 only. It is wild and substitutes for every paying symbol.
* When it lands it falls left or right onto 1 more cell (Flop) or 2 more cells (Big Flop) of its
  own row. Every cell under its body is wild.
* It never falls onto reel 1, a pillow, another rabbit or a cell another rabbit already
  covers. If the length it falls has no room, it tries the other length; with no room at all it
  keeps its one cell. Direction and length are decided by the round, not by the player.
* Rabbits fall one after another, reel by reel from reel 2, top to bottom.
* Base game: the rabbit pays ×1 and leaves after the spin.

#### Flop Time (free spins)

* 3, 4 or 5 pillows award 10 free spins with 1, 2 or 3 rabbits already asleep on the board.
* A sleeping rabbit stays where it is, wild, until Flop Time ends. A new rabbit that lands
  falls the same way and falls asleep too.
* Fluffle: ways that use at least one rabbit cell are paid × Fluffle, other ways × 1.
  Fluffle = 2 ^ (rabbits asleep − 1): 1 rabbit ×1, 2 ×2, 3 ×4, 4 ×8, up to ×256.
  Per symbol: pay × (ways without a rabbit + Fluffle × ways through a rabbit).
* Never alone: if Flop Time started with one rabbit and no second rabbit has come by free
  spin 5, one rabbit lands on free spin 5, on a cell without a pillow or a rabbit, and falls
  asleep like the others.
* 3 or more pillows on a free spin award 5 more spins. Pillows under a sleeping rabbit do not
  count.
* A round with Flop Time always pays something: the books hold no Flop Time round that returns
  nothing.

#### Modes

Mode names are the same in the math, the game and the replay (Stake social rules).

| mode        | cost   | what it is                                                |
|-------------|--------|-----------------------------------------------------------|
| base        | 1×     | normal play                                               |
| pillow_hunt | 3×     | Flop Time triggers about 6 times as often                 |
| flop_spin   | 2.3×   | at least one rabbit lands on every base spin              |
| flop_time   | 139×   | Flop Time straight away with 3 pillows: one rabbit        |
| snuggle     | 235×   | Flop Time straight away with 4 pillows: two rabbits, ×2   |
| fluffle     | 1,000× | Flop Time straight away with 5 pillows: three rabbits, ×4 |

A bought round shows exactly the pillows its mode names.

Flop Spin: when fewer than one rabbit stands on reels 2–5 of the revealed base board, one lands
on a cell of reels 2–5 without a pillow or a rabbit before the board is revealed. Everything
else, Flop Time included, plays as in the base game.
