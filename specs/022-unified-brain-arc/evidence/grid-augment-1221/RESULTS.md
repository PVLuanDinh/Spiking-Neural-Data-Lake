# Grid augment 1221 -- the toy read (script and its printed output)

The script is stored as .txt (kept out of the lint scope); copy it to .py to rerun it with `PYTHONPATH=src
NORD_ALLOW_GIL=1` from the repo root. Design: `../grid-augment-DESIGN-1221.md` (protocol: section 10; reading:
section 12).

## Toy read (2026-12-21, after the design r0 commit cccbfb49, the reds and the build; read once)

Labelled toy, one pool seed (`make_reservoir(0)`, deep-copied per task), a report: nothing was chosen from it.
`toy_read.py.txt`. Cells = test cells reproduced (of 1800 in Toy A and Toy C, of 400 in Toy B); exact = test grids
reproduced (of 200; of 100 in Toy B); demos solved = tasks whose answer reproduces every demo cell (of 10); views
answered = tasks the views answered (`chosen` "views"); admitted views = summed over the 10 tasks (of 80 in the
product rows; in the "on" rows of at most 70, the 7 other views, taught only where the original does not fit, and
counted where they answer). Rows: off = without the keyword; on = `augment=True`, as built; product = the
attribution row, the product over the admitted views of all 8, always (the original reader among them where it fits;
the original's answer where no view is admitted).

    == Toy A (3x3, 5 demos, 20 tests a task, 10 tasks a rule)
      recolour  reservoir off      cells 0.605  exact   6/200  demos solved  8/10
      recolour  reservoir on       cells 0.599  exact   5/200  demos solved  9/10  views answered  1/10  admitted views   1
      recolour  reservoir product  cells 0.618  exact   5/200  demos solved  9/10  admitted views  65
      recolour  percept   off      cells 0.754  exact  18/200  demos solved 10/10
      recolour  percept   on       cells 0.754  exact  18/200  demos solved 10/10  views answered  0/10  admitted views   0
      recolour  percept   product  cells 0.755  exact  18/200  demos solved 10/10  admitted views  80
      identity  reservoir off      cells 0.605  exact   6/200  demos solved  8/10
      identity  reservoir on       cells 0.599  exact   5/200  demos solved  9/10  views answered  1/10  admitted views   1
      identity  reservoir product  cells 0.618  exact   5/200  demos solved  9/10  admitted views  65
      identity  percept   off      cells 0.754  exact  18/200  demos solved 10/10
      identity  percept   on       cells 0.754  exact  18/200  demos solved 10/10  views answered  0/10  admitted views   0
      identity  percept   product  cells 0.755  exact  18/200  demos solved 10/10  admitted views  80
      left-neighbour reservoir off      cells 0.394  exact   1/200  demos solved 10/10
      left-neighbour reservoir on       cells 0.394  exact   1/200  demos solved 10/10  views answered  0/10  admitted views   0
      left-neighbour reservoir product  cells 0.401  exact   0/200  demos solved 10/10  admitted views  78
      left-neighbour percept   off      cells 0.467  exact   0/200  demos solved 10/10
      left-neighbour percept   on       cells 0.467  exact   0/200  demos solved 10/10  views answered  0/10  admitted views   0
      left-neighbour percept   product  cells 0.467  exact   0/200  demos solved 10/10  admitted views  80
    == Toy B (bottom-right 2x2 crop of 4x4, 4 demos, 10 tests a task, 10 tasks)
      crop      reservoir off      cells 0.113  exact   0/100  demos solved  0/10
      crop      reservoir on       cells 0.343  exact   2/100  demos solved 10/10  views answered 10/10  admitted views  20
      crop      reservoir product  cells 0.343  exact   2/100  demos solved 10/10  admitted views  20
      crop      percept   off      cells 0.120  exact   0/100  demos solved  0/10
      crop      percept   on       cells 0.388  exact   2/100  demos solved 10/10  views answered 10/10  admitted views  19
      crop      percept   product  cells 0.388  exact   2/100  demos solved 10/10  admitted views  19
    == Toy C (shuffle control: rule X's demos, rule Y's tests and truths; reservoir arm, augment on)
      reco>iden reservoir on       cells 0.039  exact   0/200  demos solved  9/10  views answered  1/10  admitted views   1
      reco>left reservoir on       cells 0.096  exact   0/200  demos solved  9/10  views answered  1/10  admitted views   1
      iden>reco reservoir on       cells 0.036  exact   0/200  demos solved  9/10  views answered  1/10  admitted views   1
      iden>left reservoir on       cells 0.257  exact   0/200  demos solved  9/10  views answered  1/10  admitted views   1
      left>reco reservoir on       cells 0.074  exact   0/200  demos solved 10/10  views answered  0/10  admitted views   0
      left>iden reservoir on       cells 0.226  exact   0/200  demos solved 10/10  views answered  0/10  admitted views   0
    (wall 31 s)

The first run printed a field the product rows do not compute ("views answered 0/10" on each product row); the label
was dropped and the script rerun: every number identical.

- Off reproduces grid-reading-1221's "after" rows exactly (reservoir 0.605 / 6 / 8 of 10, percept 0.754 / 18 / 10,
  left neighbour 0.394 / 1 and 0.467 / 0): the keyword off is the build before it. Recolour and identity read the
  same, one toy (grid-reading-1221 RESULTS: shared inputs, a reader equivariant to relabelling the output colours).
- Toy A, on: where the original fits, nothing changes and no view is taught (percept, left neighbour). On the
  reservoir arm the original failed 2 recolour tasks (plateau); one view was admitted on one of them, whose product
  reproduces its demos (demos 8 -> 9 of 10) but reads that task's tests worse (cells 0.605 -> 0.599, exact 6 -> 5).
- Product (attribution): cells +0.013 / +0.001 / +0.007 / 0.000 over off, exact -1 / 0 / -1 / 0; 65 to 80 views
  admitted of 80. On this toy the always-product adds no exact grid (the HRM analysis's reading of inference-time
  augmentation holds here; a toy, it chooses nothing).
- Toy B, the task the identity map cannot read: the views answer every task on both arms (demos 0 -> 10 of 10, the
  admitted views are rot180 and anti_transpose on every task, but anti_transpose not on one percept task: 20 and 19;
  listed per task by a separate check of this wording) and test cells rise 0.113 -> 0.343 (reservoir) and
  0.120 -> 0.388 (percept), but exact grids are 2 of 100: with 4 demos the copy readers fit their demos leaning on
  the position lines (why the reds use 9 demos, design section 12). Product = on here (the original never fits).
- Toy C, the shuffle control: with rule X's demos and rule Y's tests, cells fall to 0.036 to 0.257 and exact to 0
  (matched, reservoir on: recolour 0.599 / 5, identity 0.599 / 5, left neighbour 0.394 / 1), and the views answered
  follow X's demos (1, 1, 0 of 10, as in X's matched rows): the answers follow the demos given. Identity and left
  neighbour agree on column 0 and wherever a cell equals its left neighbour: the residual in iden>left (0.257) and
  left>iden (0.226).
