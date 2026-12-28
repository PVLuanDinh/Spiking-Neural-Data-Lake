# Grid margin 1221 -- the toy read (script and its printed output)

Scripts are stored as .txt (kept out of the lint scope); copy to .py to rerun with `PYTHONPATH=src NORD_ALLOW_GIL=1`
from the repo root. Design: `../grid-margin-DESIGN-1221.md` (protocol: section 8; as built: section 10).

## Toy read (2026-12-21, after the design r0 commit 265fff1a, the reds and the build; read once)

**Labelled toy, one pool seed (`make_reservoir(0)`), a report: nothing was chosen from it.** MARGIN, PATIENCE,
MAX_PASSES and the predicate were fixed in the design before this ran (section 6). `toy_read.py.txt`, run as
`python toy_read.py OLD.py` with OLD.py = `git show d5e7d724:src/snn_data_lake/readout/grid_answer.py` saved to a file;
30 s on one thread. Rows: before (d5e7d724: argmax predicate, count plateau), after (as built: margin predicate,
deficit plateau), and two attribution rows on the as-built module: the margin predicate with d5e7d724's count plateau
(the progress signal's own share), and 40 fixed passes (no stop, the grid-io pilot's schedule; demos solved read at
the margin). Cells = test cells right of 1800 (10 tasks x 20 test grids x 9 cells); exact = test grids of 200; demos
solved (under the row's own predicate), mean passes and stops are per task (10). NEAR-SOLVES LOST = tasks stopped on
the plateau that the same predicate, taught on from the same start with no plateau to MAX_PASSES, solves; the pairs
are (plateau stop pass, solve pass).

    MARGIN 2.1972246170043945 SOLVED grid.solved.margin-ln9.v1 PATIENCE 2 MAX_PASSES 40
      recolour       reservoir before (d5e7d724)      cells 1089/1800 exact   6/200 demos solved  8/10 mean passes   3.6 stops {'plateau': 2, 'solved': 8} near-solves lost 2 (plateau stop -> solve pass [(5, 6), (4, 5)])
      recolour       frame     before (d5e7d724)      cells 1217/1800 exact   7/200 demos solved  8/10 mean passes   5.4 stops {'plateau': 2, 'solved': 8} near-solves lost 2 (plateau stop -> solve pass [(7, 9), (5, 8)])
      recolour       percept   before (d5e7d724)      cells 1358/1800 exact  18/200 demos solved 10/10 mean passes   1.9 stops {'solved': 10} near-solves lost 0 (plateau stop -> solve pass [])
      recolour       phi       before (d5e7d724)      cells  881/1800 exact   1/200 demos solved 10/10 mean passes   2.6 stops {'solved': 10} near-solves lost 0 (plateau stop -> solve pass [])
      left-neighbour reservoir before (d5e7d724)      cells  709/1800 exact   1/200 demos solved 10/10 mean passes   5.3 stops {'solved': 10} near-solves lost 0 (plateau stop -> solve pass [])
      left-neighbour frame     before (d5e7d724)      cells  781/1800 exact   0/200 demos solved  8/10 mean passes   8.6 stops {'plateau': 2, 'solved': 8} near-solves lost 2 (plateau stop -> solve pass [(11, 12), (10, 13)])
      left-neighbour percept   before (d5e7d724)      cells  840/1800 exact   0/200 demos solved 10/10 mean passes   3.4 stops {'solved': 10} near-solves lost 0 (plateau stop -> solve pass [])
      left-neighbour phi       before (d5e7d724)      cells  602/1800 exact   0/200 demos solved 10/10 mean passes   3.3 stops {'solved': 10} near-solves lost 0 (plateau stop -> solve pass [])
      recolour       reservoir after (as built)       cells 1427/1800 exact  29/200 demos solved 10/10 mean passes  12.0 stops {'solved': 10} near-solves lost 0 (plateau stop -> solve pass [])
      recolour       frame     after (as built)       cells 1551/1800 exact  53/200 demos solved 10/10 mean passes  19.0 stops {'solved': 10} near-solves lost 0 (plateau stop -> solve pass [])
      recolour       percept   after (as built)       cells 1604/1800 exact  75/200 demos solved 10/10 mean passes   7.5 stops {'solved': 10} near-solves lost 0 (plateau stop -> solve pass [])
      recolour       phi       after (as built)       cells 1085/1800 exact   2/200 demos solved 10/10 mean passes   7.9 stops {'solved': 10} near-solves lost 0 (plateau stop -> solve pass [])
      left-neighbour reservoir after (as built)       cells  869/1800 exact   0/200 demos solved 10/10 mean passes  21.5 stops {'solved': 10} near-solves lost 0 (plateau stop -> solve pass [])
      left-neighbour frame     after (as built)       cells  949/1800 exact   0/200 demos solved  2/10 mean passes  39.5 stops {'cap': 8, 'solved': 2} near-solves lost 0 (plateau stop -> solve pass [])
      left-neighbour percept   after (as built)       cells  972/1800 exact   0/200 demos solved 10/10 mean passes  18.0 stops {'solved': 10} near-solves lost 0 (plateau stop -> solve pass [])
      left-neighbour phi       after (as built)       cells  695/1800 exact   0/200 demos solved 10/10 mean passes  11.8 stops {'solved': 10} near-solves lost 0 (plateau stop -> solve pass [])
      recolour       reservoir attr: margin + count   cells 1424/1800 exact  29/200 demos solved  8/10 mean passes  11.7 stops {'plateau': 2, 'solved': 8} near-solves lost 2 (plateau stop -> solve pass [(13, 15), (12, 13)])
      recolour       frame     attr: margin + count   cells 1317/1800 exact  25/200 demos solved  4/10 mean passes  10.4 stops {'plateau': 6, 'solved': 4} near-solves lost 6 (plateau stop -> solve pass [(17, 21), (3, 16), (3, 23), (3, 20), (3, 21), (3, 17)])
      recolour       percept   attr: margin + count   cells 1603/1800 exact  74/200 demos solved  9/10 mean passes   7.4 stops {'plateau': 1, 'solved': 9} near-solves lost 1 (plateau stop -> solve pass [(8, 9)])
      recolour       phi       attr: margin + count   cells 1085/1800 exact   2/200 demos solved 10/10 mean passes   7.9 stops {'solved': 10} near-solves lost 0 (plateau stop -> solve pass [])
      left-neighbour reservoir attr: margin + count   cells  782/1800 exact   0/200 demos solved  6/10 mean passes  13.9 stops {'plateau': 4, 'solved': 6} near-solves lost 4 (plateau stop -> solve pass [(18, 22), (3, 28), (3, 21), (3, 32)])
      left-neighbour frame     attr: margin + count   cells  698/1800 exact   0/200 demos solved  0/10 mean passes  12.7 stops {'plateau': 10} near-solves lost 2 (plateau stop -> solve pass [(3, 40), (3, 35)])
      left-neighbour percept   attr: margin + count   cells  966/1800 exact   0/200 demos solved  2/10 mean passes  14.8 stops {'plateau': 8, 'solved': 2} near-solves lost 8 (plateau stop -> solve pass [(14, 18), (15, 16), (14, 18), (15, 16), (15, 16), (16, 21), (14, 18), (16, 28)])
      left-neighbour phi       attr: margin + count   cells  695/1800 exact   0/200 demos solved  8/10 mean passes  11.3 stops {'plateau': 2, 'solved': 8} near-solves lost 2 (plateau stop -> solve pass [(11, 13), (12, 15)])
      recolour       reservoir attr: 40 fixed passes  cells 1507/1800 exact  45/200 demos solved 10/10 mean passes  40.0 stops {'solved': 10} near-solves lost 0 (plateau stop -> solve pass [])
      recolour       frame     attr: 40 fixed passes  cells 1604/1800 exact  76/200 demos solved 10/10 mean passes  40.0 stops {'solved': 10} near-solves lost 0 (plateau stop -> solve pass [])
      recolour       percept   attr: 40 fixed passes  cells 1660/1800 exact 105/200 demos solved 10/10 mean passes  40.0 stops {'solved': 10} near-solves lost 0 (plateau stop -> solve pass [])
      recolour       phi       attr: 40 fixed passes  cells 1147/1800 exact   2/200 demos solved 10/10 mean passes  40.0 stops {'solved': 10} near-solves lost 0 (plateau stop -> solve pass [])
      left-neighbour reservoir attr: 40 fixed passes  cells  884/1800 exact   0/200 demos solved 10/10 mean passes  40.0 stops {'solved': 10} near-solves lost 0 (plateau stop -> solve pass [])
      left-neighbour frame     attr: 40 fixed passes  cells  950/1800 exact   0/200 demos solved  2/10 mean passes  40.0 stops {'cap': 8, 'solved': 2} near-solves lost 0 (plateau stop -> solve pass [])
      left-neighbour percept   attr: 40 fixed passes  cells  991/1800 exact   0/200 demos solved 10/10 mean passes  40.0 stops {'solved': 10} near-solves lost 0 (plateau stop -> solve pass [])
      left-neighbour phi       attr: 40 fixed passes  cells  716/1800 exact   0/200 demos solved 10/10 mean passes  40.0 stops {'solved': 10} near-solves lost 0 (plateau stop -> solve pass [])

## What the read says (a description; it chooses nothing)

- Test cells rose on all eight rule x arm cells, before -> after: recolour reservoir 1089 -> 1427, frame 1217 -> 1551,
  percept 1358 -> 1604, phi 881 -> 1085; left-neighbour reservoir 709 -> 869, frame 781 -> 949, percept 840 -> 972,
  phi 602 -> 695. Exact recolour grids: 6 -> 29, 7 -> 53, 18 -> 75, 1 -> 2 (left-neighbour: 1 -> 0 on the
  reservoir arm, 0 on every other row). Every after row is still at or below the 40 fixed passes row (recolour percept 1604 against 1660;
  the left-neighbour frame row equals it to one cell): the margin narrows the gap to the pilot's schedule, it does not
  close it.
- Near-solves lost: before 6 (plateau stops 1 to 3 passes short of the argmax solve), after 0. With the margin
  predicate and the count plateau, 25 of its 33 plateau stops are near-solves, 10 of those at pass 3: under the margin
  the count of reproduced cells starts flat at 0 (no cell is at the margin after one or two passes) and two flat
  passes end the teach before any lead crosses ln 9; the deficit moves from the first pass. The finer signal is what
  makes the margin predicate usable with PATIENCE = 2.
- The deficit plateau stopped no toy task (0 of 80 task x arm runs): every after run ends solved or at the cap, and
  its stops equal the 40 fixed passes row's. Its cost is passes: the mean rose 3.6 -> 12.0 (recolour reservoir) and
  8.6 -> 39.5 (left-neighbour frame, where 8 of 10 tasks reach the cap still short of the margin, D falling; those 8
  also fail the margin under 40 fixed passes). Under the stricter predicate the left-neighbour frame row reads demos
  solved 2/10 where the argmax read 8/10.
