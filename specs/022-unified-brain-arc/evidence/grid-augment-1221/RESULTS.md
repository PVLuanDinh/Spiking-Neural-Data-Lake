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

## Lens folds 2 re-read (2026-12-21, branch grid-e-fold2-1221; after the folds' reds and build; read once)

Same protocol and script, with two additions fixed before the read (lens folds 2, L2; `../grid-augment-DESIGN-1221.md`
section "Lens folds 2"): Toys A and B also read the frame arm [1; u/|u|], the reservoir arm's matched control, and each
toy prints reservoir minus frame per row (cells, exact grids): with views ("on", "product") that difference is the
reservoir's own share. Labelled toy, one pool seed; nothing was chosen from it.

    == Toy A (3x3, 5 demos, 20 tests a task, 10 tasks a rule)
      recolour  reservoir off      cells 0.605  exact   6/200  demos solved  8/10
      recolour  reservoir on       cells 0.599  exact   5/200  demos solved  9/10  views answered  1/10  admitted views   1
      recolour  reservoir product  cells 0.618  exact   5/200  demos solved  9/10  admitted views  65
      recolour  percept   off      cells 0.754  exact  18/200  demos solved 10/10
      recolour  percept   on       cells 0.754  exact  18/200  demos solved 10/10  views answered  0/10  admitted views   0
      recolour  percept   product  cells 0.755  exact  18/200  demos solved 10/10  admitted views  80
      recolour  frame     off      cells 0.676  exact   7/200  demos solved  8/10
      recolour  frame     on       cells 0.676  exact   7/200  demos solved  8/10  views answered  0/10  admitted views   0
      recolour  frame     product  cells 0.678  exact   7/200  demos solved  8/10  admitted views  64
      recolour  reservoir minus frame  off      cells -0.071  exact -1
      recolour  reservoir minus frame  on       cells -0.077  exact -2
      recolour  reservoir minus frame  product  cells -0.060  exact -2
      identity  reservoir off      cells 0.605  exact   6/200  demos solved  8/10
      identity  reservoir on       cells 0.599  exact   5/200  demos solved  9/10  views answered  1/10  admitted views   1
      identity  reservoir product  cells 0.618  exact   5/200  demos solved  9/10  admitted views  65
      identity  percept   off      cells 0.754  exact  18/200  demos solved 10/10
      identity  percept   on       cells 0.754  exact  18/200  demos solved 10/10  views answered  0/10  admitted views   0
      identity  percept   product  cells 0.755  exact  18/200  demos solved 10/10  admitted views  80
      identity  frame     off      cells 0.676  exact   7/200  demos solved  8/10
      identity  frame     on       cells 0.676  exact   7/200  demos solved  8/10  views answered  0/10  admitted views   0
      identity  frame     product  cells 0.678  exact   7/200  demos solved  8/10  admitted views  64
      identity  reservoir minus frame  off      cells -0.071  exact -1
      identity  reservoir minus frame  on       cells -0.077  exact -2
      identity  reservoir minus frame  product  cells -0.060  exact -2
      left-neighbour reservoir off      cells 0.394  exact   1/200  demos solved 10/10
      left-neighbour reservoir on       cells 0.394  exact   1/200  demos solved 10/10  views answered  0/10  admitted views   0
      left-neighbour reservoir product  cells 0.401  exact   0/200  demos solved 10/10  admitted views  78
      left-neighbour percept   off      cells 0.467  exact   0/200  demos solved 10/10
      left-neighbour percept   on       cells 0.467  exact   0/200  demos solved 10/10  views answered  0/10  admitted views   0
      left-neighbour percept   product  cells 0.467  exact   0/200  demos solved 10/10  admitted views  80
      left-neighbour frame     off      cells 0.434  exact   0/200  demos solved  8/10
      left-neighbour frame     on       cells 0.437  exact   0/200  demos solved 10/10  views answered  2/10  admitted views   4
      left-neighbour frame     product  cells 0.447  exact   0/200  demos solved 10/10  admitted views  64
      left-neighbour reservoir minus frame  off      cells -0.040  exact +1
      left-neighbour reservoir minus frame  on       cells -0.043  exact +1
      left-neighbour reservoir minus frame  product  cells -0.046  exact +0
    == Toy B (bottom-right 2x2 crop of 4x4, 4 demos, 10 tests a task, 10 tasks)
      crop      reservoir off      cells 0.113  exact   0/100  demos solved  0/10
      crop      reservoir on       cells 0.343  exact   2/100  demos solved 10/10  views answered 10/10  admitted views  20
      crop      reservoir product  cells 0.343  exact   2/100  demos solved 10/10  admitted views  20
      crop      percept   off      cells 0.120  exact   0/100  demos solved  0/10
      crop      percept   on       cells 0.388  exact   2/100  demos solved 10/10  views answered 10/10  admitted views  19
      crop      percept   product  cells 0.388  exact   2/100  demos solved 10/10  admitted views  19
      crop      frame     off      cells 0.122  exact   0/100  demos solved  0/10
      crop      frame     on       cells 0.305  exact   2/100  demos solved  7/10  views answered  7/10  admitted views  14
      crop      frame     product  cells 0.305  exact   2/100  demos solved  7/10  admitted views  14
      crop      reservoir minus frame  off      cells -0.010  exact +0
      crop      reservoir minus frame  on       cells +0.038  exact +0
      crop      reservoir minus frame  product  cells +0.038  exact +0
    == Toy C (shuffle control: rule X's demos, rule Y's tests and truths; reservoir arm, augment on)
      reco>iden reservoir on       cells 0.039  exact   0/200  demos solved  9/10  views answered  1/10  admitted views   1
      reco>left reservoir on       cells 0.096  exact   0/200  demos solved  9/10  views answered  1/10  admitted views   1
      iden>reco reservoir on       cells 0.036  exact   0/200  demos solved  9/10  views answered  1/10  admitted views   1
      iden>left reservoir on       cells 0.257  exact   0/200  demos solved  9/10  views answered  1/10  admitted views   1
      left>reco reservoir on       cells 0.074  exact   0/200  demos solved 10/10  views answered  0/10  admitted views   0
      left>iden reservoir on       cells 0.226  exact   0/200  demos solved 10/10  views answered  0/10  admitted views   0
    (wall 48 s)

- Every reservoir and percept row, and every Toy C row, equals the first read above. Toy B "off" (the crop's
  original reader) reads 0.113 / 0.120 of test cells again: the crop's demos refute constant's map, so on the merged
  code (21d8ed41) its reader stopped on the conflict untaught and read 0.000 / 0.000 (colour 0 everywhere; checked by a
  separate run of the Toy B "off" rows on that code); lens folds 2 M1 teaches it to the plateau again (stop
  "conflict", plateau at pass 3 to 6), which is how the first read, made before the conflict stop existed, taught
  it.
- The H1 fold (a view answers a test only where its own size rule gives the original's shape) changes nothing on
  these toys: every test has its demos' input shape, where every fitting rule agrees.
- Frame arm (new). Toy A: off 0.676 / 7 exact (recolour) and 0.434 / 0 (left neighbour), as grid-reading-1221's frame
  row; on: no view admitted on the two recolour tasks the frame arm fails, and 2 left-neighbour tasks answered by views
  (demos 8 -> 10 of 10, cells 0.434 -> 0.437, exact 0). Toy B: on 0.305 / 2 exact, views on 7 of 10 tasks (on 3 no
  view's reader reproduces its 4 demos).
- Reservoir minus frame, with views (the reservoir's own share): Toy A -0.077 cells / -2 exact (recolour, on),
  -0.043 / +1 (left neighbour, on); product -0.060 / -2 and -0.046 / 0. Toy B +0.038 / 0 (on and product). Read
  plainly: on this toy the views do not turn the reservoir's deficit against the frame arm (grid-reading lens folds,
  -0.071 / -0.040 without views) into a credit; on the crop the reservoir with views reads 0.038 more test cells than
  the frame arm with views and no more exact grids. One pool seed, toy tasks: a report, it chooses nothing.

