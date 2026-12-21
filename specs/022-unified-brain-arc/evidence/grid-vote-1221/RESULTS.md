# Grid vote 1221 -- the toy read (script and its printed output)

The script is stored as .txt (kept out of the lint scope); copy it to .py to rerun it with `PYTHONPATH=src
NORD_ALLOW_GIL=1` from the repo root. Design: `../grid-vote-DESIGN-1221.md` (protocol: section 7; reading: section 8).

## Toy read (2026-12-21, after the design r0 commit 9c4c604a, the reds and the build; read once)

Labelled toy, one pool seed (`make_reservoir(0)`, deep-copied per call), reservoir arm, carry on, `vote=True`; a
report: nothing was chosen from it. `toy_read.py.txt`. Rows: scored = the answer as built; vote = the vote block as
built; held only = attribution, the same weights and vote over the bound held readers the task met, without its own
reader (none on a sequence's first task). Cells = test cells right (attempt 1); exact = test grids right with attempt
1; either = with attempt 1 or 2; demos solved = tasks whose answer (scored), vote or held-only vote reproduces every
demo cell; attempt 1 differs = test grids where the row's attempt 1 is not the scored attempt 1; the scored reader's
weight = its weight in the vote (the own reader, or the selected held reader on a select hit).

    == Toy W-A (5x5; A recolour, B identity, C = A on border cells and B inside; 4 demos, 10 tests; 10 sequences)
      A recolour             scored     cells 0.901  exact   8/100  either  11/100  demos solved 10/10  attempt 1 differs   0/100  select hits 0
      A recolour             vote       cells 0.901  exact   8/100  either   8/100  demos solved 10/10  attempt 1 differs   0/100  scored reader's weight mean 1.000 min 1.000
      A recolour             held only  (no held reader met)
      B identity             scored     cells 0.837  exact   9/100  either  10/100  demos solved 10/10  attempt 1 differs   0/100  select hits 0
      B identity             vote       cells 0.837  exact   9/100  either   9/100  demos solved 10/10  attempt 1 differs   0/100  scored reader's weight mean 1.000 min 1.000
      B identity             held only  cells 0.011  exact   0/100  either   0/100  demos solved  0/10  attempt 1 differs 100/100
      C region               scored     cells 0.588  exact   0/100  either   0/100  demos solved  9/10  attempt 1 differs   0/100  select hits 0
      C region               vote       cells 0.588  exact   0/100  either   0/100  demos solved  9/10  attempt 1 differs   0/100  scored reader's weight mean 1.000 min 1.000
      C region               held only  cells 0.575  exact   0/100  either   0/100  demos solved  0/10  attempt 1 differs 100/100
    == Toy W-B (3x3, 5 demos, 20 tests; one family carried t = 0..9 on one held set; read on t = 1..9)
      recolour family        scored     cells 0.931  exact 118/180  either 129/180  demos solved  8/9  attempt 1 differs   0/180  select hits 3
      recolour family        vote       cells 0.932  exact 119/180  either 125/180  demos solved  8/9  attempt 1 differs   1/180  scored reader's weight mean 0.728 min 0.346
      recolour family        held only  cells 0.863  exact  92/180  either 100/180  demos solved  3/9  attempt 1 differs  88/180
      left-neighbour family  scored     cells 0.782  exact  29/180  either  42/180  demos solved  9/9  attempt 1 differs   0/180  select hits 0
      left-neighbour family  vote       cells 0.782  exact  29/180  either  51/180  demos solved  9/9  attempt 1 differs   0/180  scored reader's weight mean 0.948 min 0.840
      left-neighbour family  held only  cells 0.744  exact  27/180  either  44/180  demos solved  0/9  attempt 1 differs 157/180
    (wall 29 s)

Read plainly (toy tasks, one pool seed; it chose nothing):

- Toy W-A. Every held reader a task met missed tens of its demo cells, so the task's own reader held all the weight
  (1.000 to three places) and the vote's attempt 1 was the scored attempt 1 on all 300 test grids. The region task C
  was not composed: its held readers alone (A's and B's) reproduce no C task's demos, and their vote is A's colours
  (A is right on the 16 border cells of 25, B on the 9 inside), 0.575 of cells and no exact grid; the own reader taught
  on C's demos reads 0.588 and no exact grid. Weights per candidate cannot put A on the border and B inside (design
  section 6, item 2).
- Toy W-B. Within a carried family, held readers nearly fit later tasks (three select hits in the recolour family) and
  carry weight: the scored reader's weight fell to 0.346 at least once. The vote changed attempt 1 on 1 test grid of
  180 (recolour; that grid became exact: 119 against 118) and on none in the left-neighbour family. Its attempt 2 (the
  most contested cell to its runner-up, design 3.4) gave 4 fewer grids with either attempt on recolour and 9 more on
  left-neighbour than the scored attempt 2.
