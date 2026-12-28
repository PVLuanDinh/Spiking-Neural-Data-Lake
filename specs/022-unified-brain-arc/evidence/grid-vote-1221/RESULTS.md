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

## Merge read (2026-12-21, on the merge onto 3be1d7fc with grid-margin; read once, after the merge's reds)

The same protocol and script (`toy_read.py.txt`, its held-only row's demo check moved to the merged definition, the
weighted majority of the candidates' margin verdicts; `_vote_weights` now returns the verdicts too), run on the merged
module: grid-margin's predicate (a lead of ln 9) in select, keep and every count, the deficit plateau, and the vote's
counts and check read through `_shortfalls` (grid-vote-DESIGN-1221.md "Merge onto 3be1d7fc"). The module calls carry no
stamp, so every held candidate here is unstamped and named in `unstamped`; that changes no number. Labelled toy, one
pool seed; a report, nothing was chosen from it.

    == Toy W-A (5x5; A recolour, B identity, C = A on border cells and B inside; 4 demos, 10 tests; 10 sequences)
      A recolour             scored     cells 0.992  exact  84/100  either  92/100  demos solved 10/10  attempt 1 differs   0/100  select hits 0
      A recolour             vote       cells 0.992  exact  84/100  either  84/100  demos solved 10/10  attempt 1 differs   0/100  scored reader's weight mean 1.000 min 1.000
      A recolour             held only  (no held reader met)
      B identity             scored     cells 0.977  exact  67/100  either  74/100  demos solved 10/10  attempt 1 differs   0/100  select hits 0
      B identity             vote       cells 0.977  exact  67/100  either  67/100  demos solved 10/10  attempt 1 differs   0/100  scored reader's weight mean 1.000 min 1.000
      B identity             held only  cells 0.000  exact   0/100  either   0/100  demos solved  0/10  attempt 1 differs 100/100
      C region               scored     cells 0.604  exact   0/100  either   0/100  demos solved  7/10  attempt 1 differs   0/100  select hits 0
      C region               vote       cells 0.604  exact   0/100  either   0/100  demos solved  7/10  attempt 1 differs   0/100  scored reader's weight mean 1.000 min 1.000
      C region               held only  cells 0.636  exact   0/100  either   0/100  demos solved  0/10  attempt 1 differs  99/100
    == Toy W-B (3x3, 5 demos, 20 tests; one family carried t = 0..9 on one held set; read on t = 1..9)
      recolour family        scored     cells 0.993  exact 170/180  either 171/180  demos solved  9/9  attempt 1 differs   0/180  select hits 0
      recolour family        vote       cells 0.993  exact 170/180  either 171/180  demos solved  8/9  attempt 1 differs   0/180  scored reader's weight mean 0.798 min 0.414
      recolour family        held only  cells 0.978  exact 158/180  either 158/180  demos solved  0/9  attempt 1 differs  22/180
      left-neighbour family  scored     cells 0.862  exact  58/180  either  70/180  demos solved  9/9  attempt 1 differs   0/180  select hits 0
      left-neighbour family  vote       cells 0.862  exact  58/180  either  81/180  demos solved  9/9  attempt 1 differs   0/180  scored reader's weight mean 1.000 min 1.000
      left-neighbour family  held only  cells 0.805  exact  47/180  either  62/180  demos solved  0/9  attempt 1 differs 137/180
    (wall 44 s)

Read plainly (toy; it chose nothing):

- The scored rows moved with the margin (readers taught to a lead of ln 9): W-A recolour 0.901 -> 0.992 of cells,
  identity 0.837 -> 0.977, region 0.588 -> 0.604 (demos solved 9/10 -> 7/10 at the margin); W-B recolour 0.931 ->
  0.993, left-neighbour 0.782 -> 0.862. W-B's recolour family has no select hit now (3 before): a held reader of an
  earlier task no longer reproduces a later one's demo cells at the margin, so each task grows its own reader.
- The vote's attempt 1 equals the scored one on every test grid of both toys (0 differs; 1 of 660 before).
- The vote's demo check is stricter than its attempt 1: on W-B recolour it reads 8/9 against the scored 9/9. On task
  9 the own reader (reproducing every demo cell at the margin) held 0.414 of the weight, and on one demo cell the
  candidates reaching the margin held no more than half (vote short 1); the vote's attempt 1 got every demo cell of
  that task right (checked by a probe beside this read, not kept).
- The held-only row (attribution) reproduces no task's demos at the margin on either toy (0/9, 0/10).
