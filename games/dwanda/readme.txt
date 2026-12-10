# Phoenix Dragon — Cluster Pays with Phoenix and Dragon Territory

Kilara's game Phoenix Dragon (code id `dwanda`; the name was Dwanda until 2026-12-10). The rules
below are what the simulation implements; the game's rules page and paytable are written from this file.
The design, its targets and the last measurements are in MATH.md.

#### Summary

* 7 reels × 7 rows. A cluster of 5 or more of one symbol, touching side to side or top to
  bottom, pays.
* Winning symbols are removed and the board tumbles until it stops paying.
* 8 paying symbols on two sides: phoenix P1–P4 (warm) and dragon D1–D4 (cool), paying the same
  by rank; and a scatter (S). No wilds.
* Max win 45,000× the base bet in every mode. Reaching it ends the round.
* Very high volatility. RTP 96.70% in every mode.

#### Paytable (multiples of the base bet)

| symbol  | 5   | 6–8 | 9–12 | 13+ |
|---------|-----|-----|------|-----|
| P1 / D1 | 5   | 13  | 32   | 80  |
| P2 / D2 | 2   | 5   | 13   | 40  |
| P3 / D3 | 0.8 | 2   | 5    | 16  |
| P4 / D4 | 0.4 | 1   | 3.2  | 8   |

#### Territory and Clash cells

Every board position can be phoenix territory, dragon territory, or a Clash cell. Territory
belongs to the position: it does not fall with the symbols.

* After a cascade's clusters are paid, every winning cluster marks its cells for its side.
* A cell already marked for the other side becomes a **Clash cell** worth ×2.
* A Clash cell under a later winning cluster (either side) doubles, up to ×1,024.
* A cluster is paid times the **sum** of the Clash cells under it (none: ×1).
* Base game: the territory is cleared at the start of every round.

#### The Duel (free spins)

* 3 or more scatters start the Duel with 10 free spins; 3 or more scatters during the Duel add 5.
* The number of scatters at the trigger sets the tier, which is the territory the Duel starts on:

| scatters  | tier    | the Duel starts on |
|-----------|---------|--------------------|
| 3         | Duel    | an empty territory |
| 4         | Blaze   | 5 Clash cells at ×4 on random cells |
| 5 or more | Eclipse | the territory already split: reels 1–3 phoenix, reels 5–7 dragon, and the middle reel a front line of 7 Clash cells at ×4, its centre cell at ×8 |

* The territory stays for the whole feature.
* In the Duel a winning cluster's mark also spreads to the cells next to it (side to side and
  top to bottom). A spread mark on the other side's territory makes a Clash cell at ×2; a spread
  mark does not double an existing Clash cell.

#### Bet modes

| mode    | cost | what it does |
|---------|------|--------------|
| base    | 1×   | normal play |
| ante    | 3×   | the Duel about 4.5× as often |
| bonus   | 160× | starts the Duel (3 scatters) |
| blaze   | 250× | starts the Blaze tier (4 scatters) |
| eclipse | 500× | starts the Eclipse tier (5 scatters) |

A bought round's opening board shows exactly its tier's scatters, and plays what the same
number of scatters gives in normal play.

#### Events (beyond the SDK's standard ones)

* `territory` — the whole territory after it changes: `marks` [reel][row] (0 none, 1 phoenix,
  2 dragon, 3 clash) and `clash` values, rows without padding; `reason` is "marked" (after a
  winning cascade) or "start" (the Duel begins). A "start" event is sent for every Duel, right
  after `freeSpinTrigger` and before the first `updateFreeSpin`, and also carries `tier`:
  "duel", "blaze" or "eclipse".
