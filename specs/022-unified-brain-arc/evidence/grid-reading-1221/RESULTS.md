# Grid reading 1221 -- engine-property reads and the toy read (scripts and their printed output)

Scripts are stored as .txt (kept out of the lint scope); copy to .py to rerun with
`PYTHONPATH=src NORD_ALLOW_GIL=1` from the repo root. Design: `../grid-reading-DESIGN-1221.md`.

## Engine properties (2026-12-21, before any task read; uniformly random frames, not tasks)

`phi_stats.py.txt` (pool `make_reservoir(0)`, 2000 frames of 5 places x 11 symbols drawn by `random.Random(0)`):

    phi: n 256 mean active 46.843 sd 6.043455220318919 min 27.0 max 68.0
    unit rate: mean 0.18298046875 sd 0.08559554471338023 never 0 always 0 >0.9 0 <0.01 0
    chance overlap n*pbar^2 8.57135409765625  sum p_j^2 10.446963  residual n*var(p) 1.87560890234375
    self overlap raw 46.843 per-sample centred 38.1289765625 per-unit centred 36.396037
    k=0 shared places: n=12444 raw   8.62+- 2.86  sample-centred   0.07+- 2.38  unit-centred  -1.81+- 2.29
    k=1 shared places: n=6177 raw  12.43+- 3.43  sample-centred   3.86+- 2.72  unit-centred   1.99+- 2.57
    k=2 shared places: n=1252 raw  17.02+- 4.08  sample-centred   8.47+- 2.98  unit-centred   6.67+- 2.78
    k=3 shared places: n=111 raw  21.99+- 4.69  sample-centred  13.51+- 3.16  unit-centred  11.77+- 2.77
    k=4 shared places: n=6 raw  29.00+- 6.71  sample-centred  20.46+- 4.18  unit-centred  18.65+- 3.40
    [1;u;phi]: top eig 12.081, 2nd 1.012, 3rd 0.952, smallest nonzero 0.0050, top/2nd 11.9, rank 307
    [1;u;phi - mean_j(phi)]: top eig 3.445, 2nd 1.009, 3rd 0.951, smallest nonzero 0.0053, top/2nd 3.4, rank 306
    [1;u;phi - rate]: top eig 1.456, 2nd 1.023, 3rd 0.977, smallest nonzero 0.0052, top/2nd 1.4, rank 307
    phi: top eig 10.648, 2nd 0.919, 3rd 0.860, smallest nonzero 0.0170, top/2nd 11.6, rank 256
    u: top eig 0.457, 2nd 0.118, 3rd 0.116, smallest nonzero 0.0666, top/2nd 3.9, rank 51

`feat_stats.py.txt` (the same frames; pools `make_reservoir(0)` at n = 256 and n = 512):

    n=256: active 46.8+-6.0; raw [1;u;phi] energy shares bias 0.019 frame 0.095 phi 0.886
      unit-source [1;u/|u|;c/|c|]: top eig 1.140 2nd 0.043 3rd 0.042 top/2nd 26.3
      uncentred phi/|phi| common component along 1/sqrt(n): 0.32..0.52 mean 0.43
      k=0 shared places (n=12444): frame block 0.000, centred-phi block 0.002+-0.063
      k=1 shared places (n=6177): frame block 0.200, centred-phi block 0.101+-0.070
      k=2 shared places (n=1252): frame block 0.400, centred-phi block 0.222+-0.073
      k=3 shared places (n=111): frame block 0.600, centred-phi block 0.356+-0.069
      k=4 shared places (n=6): frame block 0.800, centred-phi block 0.542+-0.067
    n=512: active 93.5+-9.5; raw [1;u;phi] energy shares bias 0.010 frame 0.050 phi 0.940
      unit-source [1;u/|u|;c/|c|]: top eig 1.140 2nd 0.040 3rd 0.038 top/2nd 28.3
      uncentred phi/|phi| common component along 1/sqrt(n): 0.35..0.49 mean 0.43
      k=0 shared places (n=12444): frame block 0.000, centred-phi block 0.000+-0.044
      k=1 shared places (n=6177): frame block 0.200, centred-phi block 0.102+-0.050
      k=2 shared places (n=1252): frame block 0.400, centred-phi block 0.221+-0.053
      k=3 shared places (n=111): frame block 0.600, centred-phi block 0.363+-0.052
      k=4 shared places (n=6): frame block 0.800, centred-phi block 0.549+-0.063

The unit-source form's top eigenvalue is the bias line (1) plus the frame's constant-sum direction; the "top/2nd"
ratio of differently scaled forms is not comparable, so the design cites the spread only for the raw form.

## Toy read (2026-12-21, after the design r0 commit 5f3de85e, the reds and the build; read once)

Labelled toy, one pool seed, a report: nothing was chosen from it. `toy_read.py.txt` (protocol: design section 4;
run as `python toy_read.py OLD` with OLD = `git show cc10dd56:src/snn_data_lake/readout/grid_answer.py` saved to a
file). Cells = test cells reproduced of 1800; exact = test grids of 200; demos solved, mean passes and stops are per
task (10).

    == recolour (10 tasks x 20 test grids, 3x3, 5 demos)
      before (cc10dd56) reservoir = phi        cells 0.489  exact   1/200  demos solved 10/10  mean passes   2.6  stops {'solved': 10}
      before (cc10dd56) percept                cells 0.754  exact  18/200  demos solved 10/10  mean passes   1.9  stops {'solved': 10}
      after reservoir [1;u/|u|;c/|c|]          cells 0.605  exact   6/200  demos solved  8/10  mean passes   3.6  stops {'plateau': 2, 'solved': 8}
      after phi                                cells 0.489  exact   1/200  demos solved 10/10  mean passes   2.6  stops {'solved': 10}
      after percept                            cells 0.754  exact  18/200  demos solved 10/10  mean passes   1.9  stops {'solved': 10}
      attribution: raw [1;u;phi]               cells 0.539  exact   4/200  demos solved 10/10  mean passes   2.6  stops {'solved': 10}
      attribution: centred raw-scale [1;u;c]   cells 0.569  exact   3/200  demos solved 10/10  mean passes   1.5  stops {'solved': 10}
      attribution: frame cut [1;0;c/|c|]       cells 0.449  exact   1/200  demos solved  8/10  mean passes   5.6  stops {'plateau': 2, 'solved': 8}
    == identity (10 tasks x 20 test grids, 3x3, 5 demos)
      before (cc10dd56) reservoir = phi        cells 0.489  exact   1/200  demos solved 10/10  mean passes   2.6  stops {'solved': 10}
      before (cc10dd56) percept                cells 0.754  exact  18/200  demos solved 10/10  mean passes   1.9  stops {'solved': 10}
      after reservoir [1;u/|u|;c/|c|]          cells 0.605  exact   6/200  demos solved  8/10  mean passes   3.6  stops {'plateau': 2, 'solved': 8}
      after phi                                cells 0.489  exact   1/200  demos solved 10/10  mean passes   2.6  stops {'solved': 10}
      after percept                            cells 0.754  exact  18/200  demos solved 10/10  mean passes   1.9  stops {'solved': 10}
      attribution: raw [1;u;phi]               cells 0.539  exact   4/200  demos solved 10/10  mean passes   2.6  stops {'solved': 10}
      attribution: centred raw-scale [1;u;c]   cells 0.569  exact   3/200  demos solved 10/10  mean passes   1.5  stops {'solved': 10}
      attribution: frame cut [1;0;c/|c|]       cells 0.449  exact   1/200  demos solved  8/10  mean passes   5.6  stops {'plateau': 2, 'solved': 8}
    == left-neighbour (10 tasks x 20 test grids, 3x3, 5 demos)
      before (cc10dd56) reservoir = phi        cells 0.334  exact   0/200  demos solved 10/10  mean passes   3.3  stops {'solved': 10}
      before (cc10dd56) percept                cells 0.467  exact   0/200  demos solved 10/10  mean passes   3.4  stops {'solved': 10}
      after reservoir [1;u/|u|;c/|c|]          cells 0.394  exact   1/200  demos solved 10/10  mean passes   5.3  stops {'solved': 10}
      after phi                                cells 0.334  exact   0/200  demos solved 10/10  mean passes   3.3  stops {'solved': 10}
      after percept                            cells 0.467  exact   0/200  demos solved 10/10  mean passes   3.4  stops {'solved': 10}
      attribution: raw [1;u;phi]               cells 0.353  exact   0/200  demos solved 10/10  mean passes   3.2  stops {'solved': 10}
      attribution: centred raw-scale [1;u;c]   cells 0.369  exact   0/200  demos solved 10/10  mean passes   2.4  stops {'solved': 10}
      attribution: frame cut [1;0;c/|c|]       cells 0.317  exact   0/200  demos solved 10/10  mean passes   7.5  stops {'solved': 10}

Recolour and identity read the same on every arm: the tasks share their input grids (`random.Random(t)` per task) and
the softmax delta reader is equivariant to relabelling the output colours, so they are one toy, not two.

`plateau_cost.py.txt` (the two recolour tasks the reservoir arm stopped on the plateau, retaught without the stop):

    task 1: stop plateau at pass 5; counts without the stop [29, 34, 44, 44, 44, 45] of 45
    task 6: stop plateau at pass 4; counts without the stop [42, 44, 44, 44, 45] of 45

## Lens fold H1: the matched frame arm (2026-12-21, after the lens folds' build 7fde0b84; read once)

Labelled toy, one pool seed, a report: nothing was chosen from it. `toy_frame.py.txt` (the section 4 protocol on the
folded code, every arm; identity is left out, it reads as recolour). The frame arm [1; u/|u|] is the reservoir arm with
its c/|c| block cut, so reservoir minus frame is the reservoir's own share and reservoir minus phi the frame's.
"Credit" counts test grids one arm answers exactly and the other does not.

    == recolour (10 tasks x 20 test grids, 3x3, 5 demos)
      reservoir  cells 0.605  exact   6/200  demos solved  8/10  mean passes   3.6  stops {'plateau': 2, 'solved': 8}
      frame      cells 0.676  exact   7/200  demos solved  8/10  mean passes   5.4  stops {'plateau': 2, 'solved': 8}
      phi        cells 0.489  exact   1/200  demos solved 10/10  mean passes   2.6  stops {'solved': 10}
      percept    cells 0.754  exact  18/200  demos solved 10/10  mean passes   1.9  stops {'solved': 10}
      credit: reservoir exact and frame not 0/200; frame exact and reservoir not 1/200
    == left-neighbour (10 tasks x 20 test grids, 3x3, 5 demos)
      reservoir  cells 0.394  exact   1/200  demos solved 10/10  mean passes   5.3  stops {'solved': 10}
      frame      cells 0.434  exact   0/200  demos solved  8/10  mean passes   8.6  stops {'plateau': 2, 'solved': 8}
      phi        cells 0.334  exact   0/200  demos solved 10/10  mean passes   3.3  stops {'solved': 10}
      percept    cells 0.467  exact   0/200  demos solved 10/10  mean passes   3.4  stops {'solved': 10}
      credit: reservoir exact and frame not 1/200; frame exact and reservoir not 0/200

The reservoir, phi and percept rows equal the first toy read's: the folds' conflict stop and size rule v3 change
nothing on these tasks (every demo keeps its shape, and a cell's taught colour is a function of its frame).
