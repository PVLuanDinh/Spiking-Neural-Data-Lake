# Round 8 candidate: within-burst permutation null + envelope-preserving conditional attribution

`rows/candidate.py` exposes `read(session) -> {"E", "readable", "spatial", "E_full"}`. SYNTHETIC development
only; no function here was run on organoid data. Frozen at sha256 `51f622aea3066b2d2a70fa236136f232c5b8f86bdaecda681e9f27fe3cf09607` (the working-tree file, CRLF line
endings; LF form `a36a1c03f1f9d9b30e2233384740af260d52ff2e85d2f005cdef277909c53d6d`); see the CANDIDATE FREEZE post on OG1-STAGE1.

## What it computes

- **States (A4.1).** A bin's code is the bit set of the spatial groups (median split of x, and of y for G = 4)
  holding at least one spike. Bursts are maximal non-silent stretches. Equal consecutive codes collapse to runs.
  Transitions are consecutive run pairs inside one burst.
- **D.** The block-pooled quasi-independence deviance of the transition table, in bits per transition (round 6).
  `readable` = T >= 10 x occupied off-diagonal cells.
- **E_full** = D - q95(D) under the within-burst run permutation null of round 7 (#4713 D3). It is
  `proto_qi2.perm_measure` unchanged, with the same seeds `og1.null:{subject}:{kk}`. On the x6P dose rows it
  reproduces og1-deb-b probe_gate.dose's per-seed E_full values (e.g. f = 0.25 seed 0: +0.0025, median +0.0036).
- **E (the attribution)** = D - q95(D) under the CONDITIONAL surrogate:
  - Every run keeps its place and its length, so each burst keeps its population-count sequence (active groups
    per bin, in order) and its run lengths.
  - Only the run's group pattern moves. It is exchanged among runs of one stratum: (burst, window of <= 64 bins
    in the burst, population count, rate class). Rate class = floor(2 log2(spikes per bin of the run)).
  - Equal neighbours are repaired:
    1. stratified reshuffles of the offending window, up to 50 tries;
    2. then one sweep of same-stratum swaps that create no new pair.
  - A pair still left is dropped from the transitions and counted in `fallbacks`. On the dev rows this is at
    most about 0.75% of surrogate transitions on a readable row (d, f), and 1.05% on the unreadable x4.
- **spatial** = readable and E_full > 0 and E > 0.

Optional session keys: `w_ms` (default 5), `g` (default 4, must be 2 or 4, else `ValueError` REFUSED), `subject`
(the seed label, default "og1").

## Why it beats the judge's probe_strat (6/10 on the envelope-only asym600 row)

probe_strat shuffled runs stratified by population count alone. Which groups are active at a given population
count depends on the shared rate r(t) whenever groups differ in rate or size: at a low rate, a large group
dominates the singletons. So composition rides the envelope inside a popcount stratum.

The rate class conditions on the spike count. Under a separable no-order law (unit rate lambda_u r(t)), the
units in a bin are one multinomial given the count, so the class is the coarse version of the exact
conditioning. The window keeps a slow change of unit weights (drift, a background / core mixture) out of the
exchange.

Exchanging at RUN level keeps every run length, and keeps T except for the dropped pairs counted in
`fallbacks`. The first design (a bin-level exchange) broke run lengths. A real sequence of few long runs then
faced surrogates of many short runs, and D's T-dependent bias gave false positives. That design was rejected.

On this lane's envelope rows (unequal correlated groups, lognormal weights, 600 s), E_full alone is strongly
positive: median +0.11 to +0.25 on env gamma W5/10/20. The conditional E stays negative, and spatial is <= 1/10.

## Dev table (rows/candidate_dev.out.txt; 10 seeds, N_NULL 200)

| row | must | spatial | med E | med E_full |
|---|---|---|---|---|
| a1 real-shape dev | FAIL | 0/10 | -0.0131 | -0.0136 |
| a2 real-shape held | FAIL | 1/10 | -0.0030 | -0.0010 |
| x6 held, bursts alike | FAIL | 0/10 | -0.0046 | +0.0029 |
| a1-R3 / a2-R3 Poisson | FAIL | 0/10, 0/10 | | |
| env gamma W5 / W10 / W20 | FAIL | 1/10, 0/10, 1/10 | -0.0025 / -0.0039 / -0.0045 | +0.114 / +0.227 / +0.250 |
| env flat W5 | FAIL | 0/10 | -0.0018 | -0.0031 |
| d drift halves | FAIL | 0/10 | -0.0033 | +0.0620 |
| c4, e, f, g, h | FAIL | 0/10 each | | |
| c G2, x4 (unreadable: T = 0 / T about 110) | FAIL | 0/10 each | | |
| twins of a2, x6, env, b4, dose 0.5 | FAIL | 1, 1, 0, 0, 0 /10 | | |
| b4 prop4 planted order | PASS | 10/10 | +1.069 | +1.074 |
| k successor map | PASS | 10/10 | +1.232 | +1.570 |
| i PC2 of a1 | PASS | 10/10 | +0.649 | +1.262 |
| x3 dense ordered | PASS | 10/10 | +1.459 | +1.482 |
| dose x6P f=0.5 / 0.25 | PASS | 10/10, 9/10 | +0.0254 / +0.0042 | +0.0250 / +0.0036 |
| dose x6P f=0.1 (floor) | PASS? | 0/10 | -0.0030 | -0.0034 |
| dose own f=0.5 / 0.25 | PASS | 10/10, **4/10** | +0.0239 / +0.0037 | +0.0217 / -0.0017 |
| dose own f=0.1 (floor) | PASS? | 2/10 | -0.0031 | -0.0039 |
| b G2 (K = 2) | PASS? | 0/10 | 0 | 0 |

- **d** is the window's case. The full null calls the drift ordered (E_full > 0 on 10/10 seeds); the
  conditional E removes it.
- **The x6P dose rows** are og1-deb-b probe_gate.planted_held, restated with its seeds. The battery's dose row
  is x6P, and at f = 0.25 the candidate reads 9/10.
- **"dose own"** is this lane's sibling generator: the same model with other seeds. Its f = 0.25 row is the only
  row off the bar, at 4/10. The gate there is E_full, not the attribution: E > 0 on 8/10 seeds, but E_full > 0
  on only 4/10. The existing permutation null is at its power edge at f = 0.25 (median E_full -0.0017 here,
  +0.0036 on x6P).
- **b G2** is blind by construction. With two codes and no self-transitions, the quasi-independence fit is exact
  and D = 0. This is a limit of the statistic. The dev runner labels it `PASS?`; it is not in the battery.
- **Parity.** On seed 0 of every session-built row, read() and read_states agreed on spatial and readable. The
  states rows (h, i, k) call read_states only.
- **Wall time** per seed was 0-446 s. The max is env flat W5 seed 0 (T about 12 000, 150 units, 600 s), whose
  time includes the parity read(); its other seeds took 128-169 s. Total 1711 s, 12 threads, 3 heavy at a time.

## Checks

`rows/candidate_check.py` (asserting, light) covers:

- a fuzz (60 sessions x 10 draws): `fallbacks` equals the leftover equal neighbours, counted independently of
  `Conditional.bad` (it rejects the earlier per-pair count);
- the surrogate invariants on three fixtures: population-count sequence kept, codes stay in their stratum, no
  repairing swap adds an equal-neighbour pair, and fallbacks <= 2% of runs x draws;
- determinism of `read()`, and `read()` / `read_states` parity;
- the default-keys path, and G = 2 accepted;
- refusals (a G outside G_GRID, a negative spike time);
- silent, single-run-burst and K = 2 sessions;
- a no-order twin read not-spatial through the repair path.

Reviewed by six internal reviewers plus codex, over three rounds. The `fallbacks` counting (at window borders,
and inside the sweep) was fixed, and the G guard was added; both are covered by the checks above.

Not changed, by decision:

- **The full null's `shuffled_no_repeat`** drops transitions when a code dominates a burst. It is the existing
  round 7 null this round keeps, and E_full must match it.
- **IPF cost:** measured median 12-13 iterations and none at the cap (a2 and env flat rows), so it is not a cost
  driver; `Conditional.draw` is.

## Deviations, recorded

- **Extra keys.** `read` also returns `E_full`, and reads the optional `w_ms`, `g` and `subject` keys.
- **Untracked files** (like proto_qi*.py, because tools/p4c_ratchet.py counts new .py files): candidate_dev.py,
  candidate_check.py, and the scratch probes _dose_j.py, _inv.py, _inv2.py and _tol.py, which are leftovers and
  can be deleted. Only candidate.py and these NOTES are committed.
- **Line endings.** The posted sha256 is of the working-tree file at the windows path (CRLF). The LF form is
  given above.
- **Not run:** pytest coverage (tests/ edits are forbidden this round), and the full repo battery (nothing under
  src/ or tests/ changed).
