# Grid io pilot (2026-12-15, cloud, seed 0) -- scripts and their printed output
Scripts are stored as .txt (pilot code, kept out of the lint scope); copy to .py to rerun.

Not pre-registered; one seed; for the interface design only (grid-io-DESIGN-1215.md). Run with the repo's venv,
scratch NORD_HOME and SNDL_LIVE_HOME_GUARD=1. Grids are drawn by `random.Random(0)` (uniform colours 0-9),
3x3, 5 demos, 20 held-out test grids per rule; the toy rules are written in `rule_pilot.py.txt`.

`decode_pilot.py.txt` (1500 random cells, ridge decode of the centre colour, 1000 fit / 500 test):

    proj x ridge acc 0.856
    proj phi ridge acc 0.466
    popcode x ridge acc 1.0
    popcode phi ridge acc 1.0

`rule_pilot.py.txt` (delta reader, 40 passes; features x = frame, phi = reservoir, x+phi = both):

    recolour carried x cell 0.983 exact 0.85
    recolour carried phi cell 0.494 exact 0.0
    recolour reset phi cell 0.672 exact 0.0
    recolour carried x+phi cell 0.683 exact 0.0
    recolour reset x+phi cell 0.733 exact 0.0
    identity carried x cell 0.928 exact 0.5
    identity carried phi cell 0.561 exact 0.0
    identity reset phi cell 0.633 exact 0.0
    identity carried x+phi cell 0.694 exact 0.0
    identity reset x+phi cell 0.689 exact 0.0
    left-neighbour carried x cell 0.544 exact 0.0
    left-neighbour carried phi cell 0.389 exact 0.0
    left-neighbour reset phi cell 0.444 exact 0.0
    left-neighbour carried x+phi cell 0.439 exact 0.0
    left-neighbour reset x+phi cell 0.461 exact 0.0

Status after Luan's 2026-12-15 direction ("Do not train the brain for the benchmark"): the recolour rule is the
ladder's level A1 family, so NO interface value is chosen from `rule_pilot.py.txt`. It is kept as the record of the
reservoir-vs-percept gap only. The carrier reset per cell is grounded on scan-order invariance (design r2, R11).
