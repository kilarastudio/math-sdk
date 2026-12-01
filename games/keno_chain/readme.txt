Keno Chain (math id keno_chain), math v4

Rules as the math implements them.

Names: the player reads "lucky number", "lucky ball" and "lucky round". The math's code and the
book events call a lucky number "kilau" (the game's first name for it): the fields kilau,
kilauValues, kilauRound and kilauHits below.

Board and draw
- The board has 40 numbers. The player picks numbers and a level before the round.
- Calm, Bold, Wild and Yolo cost 1x the bet, play 4, 6, 8 or 10 picks and draw 10 numbers, one at a
  time, without replacement. They are four risk levels of the same draw: the chance of every
  number of hits is the same in all four, only the pay table and the top win differ. Calm wins in
  most rounds and small; Bold wins less often and wins its cost back more often; Wild wins
  seldom and usually its cost or more; Yolo keeps nearly everything for its top win.
- Chain costs 10x the bet and Chain Max costs 100x the bet. Both play 8 or 10 picks. One play of
  either is five draws of 10 numbers on the same picks: see "Bonus levels" below. (The player
  reads Unbroken Chain and Golden Chain.)
- A drawn number that the player picked is a hit.
- Lucky numbers: before a draw, numbers the player did not pick are marked. Calm, Bold, Wild, Yolo
  and Chain mark 1 number. Chain Max marks 3. Chain and Chain Max mark fresh ones before each of
  their five draws. Every lucky number shows a multiplier on its tile:
  x2, x3, x5 or x10 (chances 10 : 6 : 3 : 1, so x2 in half of the cases and x10 in 1 of 20).
  A marked number that is drawn is a lucky ball.
- Lucky round: in Calm, Bold, Wild and Yolo, 1 round in 5 marks 3 lucky numbers instead of 1. Which
  rounds are lucky rounds is part of the round's outcome, like the draw. Chain and Chain Max have
  no lucky rounds.

Run and extra balls (Calm, Bold, Wild, Yolo)
- A run is hits drawn one after another. A miss ends the run. A lucky ball does not: it leaves
  the run as it is.
- Extra balls: if the run is 1 or more after the last ball of the regular draw (the chain is
  alive), one more ball is drawn. While that ball is a hit or a lucky ball, another follows. The
  first extra ball that misses ends the round. At most 5 extra balls. Extra balls count like
  any other: their hits are hits, they lengthen the run, their lucky balls multiply.
  This is the same in all four levels. It is decided by the round's outcome, not by the player.

Bonus levels (Chain, Chain Max; math v4)
- One play is 5 draws. Each draw takes 10 numbers from the 40, without replacement; every draw
  starts from the full board again. The picks stay the same for all five.
- Every hit adds one link to the chain. Links are never lost: the chain carries from draw to draw.
  Chain starts with 0 links, Chain Max with 6.
- Chain multiplier, by the links: 0-2: x1, 3-5: x2, 6-8: x3, 9-11: x5, 12-14: x10, 15-17: x25,
  18-20: x50, 21 or more: x100 (one step for every 3 links).
- Before each draw fresh lucky numbers are marked among the numbers not picked (Chain 1, Chain
  Max 3), each with a value. A draw's lucky multiplier is the sum of the values of the lucky
  balls that draw takes (x1 with none).
- A draw wins: pay for its number of hits (the mode's table) x the chain multiplier after its
  hits were added x its lucky multiplier.
- The play wins the sum of its five draws, at most the mode's top win.
- No streak multiplier, no lucky rounds, no extra balls. Nothing is chosen during a play.

Win (Calm, Bold, Wild, Yolo)
- Win = pay for the number of hits (table of the chosen level and pick count)
        x streak multiplier x lucky multiplier.
- Streak multiplier: by the highest run reached in the round (the streak level).
  Level 1: x1, 2: x2, 3: x3, 4: x5, 5: x10, 6: x15, 7 or more: x25.
- Lucky multiplier: the values of the lucky balls drawn, added up (x2 and x5 drawn: x7). With no
  lucky ball drawn it is x1.
- A round with no hit pays nothing.
- Top win: every mode has a highest win. A round that would win more is paid that amount.
  (x bet) calm_4 150, calm_6 400, calm_8 750, calm_10 1,000, bold_4 500, bold_6 2,500, bold_8 3,000, bold_10 5,000, wild_4 1,500, wild_6 7,500, wild_8 10,000, wild_10 15,000, yolo_4 2,500, yolo_6 20,000, yolo_8 50,000, yolo_10 50,000, chain_8 50,000, chain_10 50,000, chainmax_8 100,000, chainmax_10 100,000.
  Every mode reaches its top win more often than 1 round in 9 million (the bonus levels: 1 play
  in 177 thousand to 2.0 million).
- The highest win of the game is 100,000x the bet (Chain Max).

Pay tables (x bet, before the multipliers; index = number of hits, from 0)
- calm_4   0, 0.4, 1, 1.4, 2.7
- calm_6   0, 0.4, 0.5, 0.6, 0.9, 1.5, 13
- calm_8   0, 0.2, 0.3, 0.5, 0.6, 0.9, 1.6, 4.5, 32
- calm_10  0, 0, 0.2, 0.3, 0.4, 0.7, 1, 1.6, 2.8, 4, 35
- bold_4   0, 0, 1.2, 2.7, 9.3
- bold_6   0, 0, 0.5, 0.6, 2.4, 8.1, 24
- bold_8   0, 0, 0.3, 0.5, 0.6, 1.1, 4.6, 12, 95
- bold_10  0, 0, 0, 0.3, 0.5, 0.6, 1.3, 3.5, 6.4, 49, 285
- wild_4   0, 0, 0.5, 4.1, 24
- wild_6   0, 0, 0, 1.1, 2.9, 12, 71
- wild_8   0, 0, 0, 0.5, 0.6, 2.3, 8.3, 26.5, 175
- wild_10  0, 0, 0, 0, 0.8, 1, 1.2, 1.4, 7.9, 71, 635
- yolo_4   0, 0, 0.3, 3.1, 44
- yolo_6   0, 0, 0, 0.4, 3.1, 20.5, 190
- yolo_8   0, 0, 0, 0.2, 0.3, 2.9, 9.1, 100, 570
- yolo_10  0, 0, 0, 0, 0.2, 0.4, 1.9, 9.5, 53, 275, 1850
- chain_8   0, 0, 0.3, 0.5, 0.7, 1.9, 10, 165, 2500            (per draw)
- chain_10  0, 0, 0.1, 0.2, 0.4, 0.7, 1.2, 7.5, 130, 1500, 5000  (per draw)
- chainmax_8   0, 0, 0.5, 0.7, 1, 2.7, 13.5, 200, 5000           (per draw)
- chainmax_10  0, 0, 0.2, 0.3, 0.5, 1.1, 2.5, 13, 170, 5000, 5000 (per draw)

Modes: <level>_<picks>, 20 in total: calm, bold, wild and yolo each with 4, 6, 8 and 10 picks,
chain_8, chain_10, chainmax_8, chainmax_10. RTP 96.53% to 96.68% by mode.

Books
- Rounds with the same win form a class: the same number of lucky numbers marked, the same
  number of hits, the same highest run and the same values of the lucky balls drawn. Every class
  of a mode is published the same number of times, each copy with a draw order of that class
  (taken with the chance it really has within the class) and its own numbers, so a mode holds a
  little over 100,000 different rounds. A book's weight is the exact weight of its class: the
  number of real ordered draws that give it, times the share of rounds that mark its number of
  lucky numbers (4 for 1 number, 1 for 3, in the levels with lucky rounds), times the chances of
  the lucky values drawn, divided by a common factor (and scaled down and rounded where the sum
  would pass uint64, which moves a mode's RTP by less than 1 part in 10^12). So the lookup table
  is the exact distribution of the game's wins, with lucky rounds at 1 in 5. No optimizer.
- Event "draw": level, picks, draws (balls of the regular draw), extra (extra balls drawn, 0 to
  5), selected (the book's own selected numbers, ascending), kilau (the book's lucky numbers,
  ascending: 1 or 3), kilauValues (the multiplier each lucky number shows, in the order of
  kilau), kilauRound (true when a level that marks 1 number marks 3 in this round), numbers (the
  numbers drawn, in order: the regular draw, then the extra balls), pattern (1 = hit, 2 = lucky
  ball, 0 = miss, in draw order), hits, streak (highest run), kilauHits, multiplier (the streak
  multiplier), luckyMultiplier, pay (hundredths of the bet, before the multipliers).
- Live play: the player's numbers stand in for the book's. The i-th smallest number in
  "selected" is shown as the player's i-th smallest number, and the i-th smallest of the other
  numbers as the i-th smallest number the player did not choose. Lucky numbers are among the
  other numbers and move with them, each keeping its value. This is a relabelling of the board:
  hits, lucky balls, order and win are unchanged, and the frontend draws nothing at random.
- Replay: the RGS gives the mode and the book only, so a replay shows the book's own
  "selected", "kilau" and "numbers". The draw order, hits, multipliers and win are those of the round.
- Bonus levels: a play's total is a whole number of tenths of the bet, and the chance of every
  total is computed draw by draw (bonus_calculations.py: for every number of links, the chance of
  every total so far). A total met at least once in 100,000 plays gets that many books, each
  with an equal share of its chance; rarer neighbouring totals (within 0.5% of each other) share
  one book that shows the total nearest their mean and carries their chance; the top win has its
  own book. Each book is a play drawn backwards through that computation, so the ways of reaching
  a total appear with their real chances. A mode holds a little over 100,000 plays. Its lookup
  RTP differs from the computed RTP by less than 1 part in a million. No optimizer.
- A bonus book has five "draw" events and "finalWin". Each "draw" has the fields above except
  streak (extra is 0, kilauRound false, multiplier is the chain multiplier after the draw's
  hits), and: round (1 to 5), rounds (5), linksBefore, links (after the draw's hits), win (this
  draw's win) and total (the play's total so far, capped), in hundredths of the bet. selected is
  the same in all five; kilau and kilauValues are the draw's own.
- Event "finalWin": the round's win (a bonus level: the play's total).
