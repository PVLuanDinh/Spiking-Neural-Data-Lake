# Design row r0: a percept-grower refit that does not forget (2026-12-11)

Draft, UNCERTIFIED, PR 25. Owner ruling, 2026-12-11 02:15 CST, verbatim: "Readout that forgets by design is not
acceptable". Reviewers A+B ruled that the incumbent DELTA refit's buffer_cap window forgets by design; that ruling is
approved under the owner's standing rule (plan row G5 and the G5 note, 6f13d815). Red:
`tests/test_delta_refit_no_forget.py` (35d8a7a3), a strict xfail. Teach classes 0 and 1, then 80 pairs of classes 2
and 3 with buffer_cap 60. Old classes then score (0.0, 0.0). The same stream with no cap scores (1.0, 0.8).

## 1. What forgets today (all in `growth/neurogenesis_engine.py` and `growth/ng_snn.py` at 59fdf84d)

The refit (`_refit`, :782) rebuilds four things from the buffer only. The buffer is the last `buffer_cap` pairs
(default 1000, oldest dropped at :626-630).

| # | Part | Window-bound how | Effect on an old class |
|---|---|---|---|
| F1 | `beta` solve (`NGSNN._solve_beta`, ng_snn.py:328) | `beta = (SᵀS + diag(gamma))⁻¹ SᵀY` over the window's training rows only | Its column is re-solved with no rows of the class: the red's (0.0, 0.0) |
| F2 | prune (`prune_unearned`, ng_snn.py:340) | A unit is judged on the window's held-out rows | A unit only an old class needs earns nothing in the window and is dropped (red measured 3 -> 2 units) |
| F3 | growth (matching pursuit in `fit`) | Candidates are scored on the window's residual | New units serve recent classes only. This is not forgetting by itself |
| F4 | measurement (`marginal_holdout`, recency-mixed) | The held-out slice is the window's | Accuracy says nothing about old classes |

The online delta step (`OnlineReadout`) between refits uses no window. The refit overwrites what it learned
(`_batch_beta`, :947).

## 2. Lead candidate: accumulated sufficient statistics (A1)

Keep, per grower, the statistics of every pair that has LEFT the buffer: `G = ΣsᵀS` (L x L), `H = ΣsᵀY` (L x m),
`u = Σs` (L), and `n`. They are in float64, built in pair order on CPU. At a refit:

- The training rows are the archive plus the window's training rows: `G_tot = G + S_trᵀS_tr`, `H_tot = H + S_trᵀY_tr`,
  `mu = (u + ΣS_tr) / (n + n_tr)`, `gamma(mu)` as today, then `beta = solve(G_tot + diag(gamma), H_tot)`.
- This equals today's `_solve_beta` over (every evicted pair + the window's training rows) EXACTLY, up to float
  order. The window's held-out rows are never in the archive: a pair enters it only on eviction, and by then it
  is out of every held-out slice.
- A pair enters `G, H, u, n` once, at eviction (:626), with `S` computed under the current `W, b`. Its `x` is then
  dropped from memory, as today; it stays in the lake (the transition sink journals every pair write-ahead).
- Memory is O(L² + L·m) in place of O(N_history), independent of how long the brain lives.

**Growth and prune change the columns (the hard part).**

- **Prune (F2).** Removing unit j deletes row and column j of `G` and row j of `H`, exactly. The prune rule also
  changes: a unit is dropped only if it earns nothing on the window's held-out rows AND removing it does not raise
  the archive's training error. That error is computable exactly from `G, H, n` and the two solves. So a unit an old
  class needs is kept.
- **Growth (new units).** Their cross-terms with archived pairs need `S_new` on evicted `x`. Two ways:
  - **A1-reread.** At each refit that admits units, re-read the evicted pairs from the lake through the existing
    hydration path (`hydrate_transitions`, :274), compute `S_new` and fill the new rows and columns exactly.
    - Cost per growth event: one journal scan plus `N_hist x L_new x T` LIF steps (T = 15, d = 64). At 10⁴
      archived pairs and 10 new units that is 1.5 x 10⁶ neuron-steps, seconds on CPU. At 10⁶ pairs it is 1.5 x 10⁸,
      minutes, inside sleep.
    - Scale line: the cost grows linearly with lifetime pairs and runs once per growth event. Past ~10⁷ pairs it
      needs a bound (a subsample is not exact; a schedule is). This row names the bound and does not build it.
  - **A1-block.** No re-read. New units get statistics only from pairs evicted after their birth, and the
    cross-terms before birth are treated as unknown. The solve uses each block's own rows. This is not exact, so
    it needs a measured gap against A1-reread on the red and the planted-growth red.
- **Growth selection (F3) stays on the window.** New units are proposed from recent error; `beta` and prune read the
  full history. This is disclosed, not changed.

**Width.** `G` is L x L in float64: 8 MB at L = 1,000 and 800 MB at L = 10,000. Today NGSNN derives `l_max <= n_tr`,
the window's training rows, so L stays under about 1,000 per grower and this row keeps that derivation unchanged.
Growing L to millions (the owner's scale goal) needs a block or low-rank `G`. That is named as the next scale row,
not built here.

## 3. Comparator: CI0's scoped refit (B)

`scoped_refit=True` with a `task_scope` token (`_freeze_past_columns`, :950) already keeps past classes' `beta`
columns byte-identical on existing units, at 0 on new units. Against A1:

- It applies only with a scope token. The live percept stream is unscoped, so on the live path it does nothing.
- It does not fix F2: a unit an old class needs can still be pruned, and its frozen column then loses its input.
- New units contribute 0 to old classes, so old classes cannot improve. That is not forgetting, but it is not
  full-history either.

Choose by measurement on the reds below, on the same streams: A1-reread, A1-block, B (with a planted scope token per
class pair), and the incumbent. Count accuracy on old classes, wall time per refit, and bytes held.

## 4. Taken together in this row

- **marginal_holdout's recency rule (F4).** The held-out slice stays the window's, recency-mixed, for the
  growth/stop decisions it serves today. Old-class retention cannot be scored on evicted pairs without their `x`,
  so retention is read by the reds (section 5) and by G-R9 (v) campaigns, not by the refit's own slice.
- **The single-class held-out finding (about 19% of real-tier buffers, as relayed).** This thread has not found the
  record behind it. Please send its source. Whatever it says, this row does not change the slice rule. The finding is
  carried as an open item beside F4, since a single-class slice cannot show an old class lost.
- **R2-c7** (`evidence/r2-typed-replay-hydration.md` 2.10: hydrated buffer and next refit equal the uninterrupted
  twin's, no tolerance). `G, H, u, n` and the eviction cursor become grower state in `growth_state_bytes` and the
  lake (P4b), restored byte-exact. All R2-c7 reds are re-run after the change (owed, not run in the cloud).

## 5. Reds (written before the build; each must fire on a planted fault)

- R-F1: the existing red flips. The capped refit matches the uncapped refit on the same stream, within 0.1 per old
  class (the xfail becomes a pass).
- R-EXACT: with growth off (gate closed) and prune off, `beta` from the statistics equals `_solve_beta` over all
  evicted plus window training rows, to rel 1e-9. Plant: drop one evicted pair from the archive, and the equality fails.
- R-MONO: as pairs past the cap arrive in 5 chunks, old-class accuracy after each refit does not fall by more than 0.1.
- R-GROW: a planted growth event mid-stream (units admitted after 2 x buffer_cap evictions). A1-reread still meets
  R-EXACT, and A1-block records its gap.
- R-PRUNE: a unit only an evicted class uses is not pruned. Plant: the old prune rule drops it.
- R-RESTART: the statistics round-trip through `growth_state_bytes` byte-exact, and R2-c7's restart bar holds with
  them.
- R-OFF: with the flag off (default), the grower is byte-identical to today (the existing grower pins).

## 6. Live

The grower runs live. The build lands DORMANT behind one constructor flag (default off, byte-identical). It switches on
at the next live-brain restart, which the restart record names; that restart is still the owner's own yes. Until
then the window stays, as a disclosed P4b finding. Turning it on starts the archive empty. Pairs evicted before the
switch are reached only through A1-reread's lake re-read at the first growth event, or by a one-time backfill from the
lake at switch-on. Which of the two to use is an open item for reviewers.

## 7. Open items for A+B

1. A1-reread vs A1-block vs B: is measurement on the section 5 reds the right decider, and is any arm excluded first?
2. Prune rule change (F2): is "drop only if it earns nothing on BOTH the window held-out rows and the archive" right,
   or should prune be off whenever the archive is non-empty?
3. Switch-on backfill (section 6): backfill everything at switch-on, or let the archive start empty?
4. The single-class held-out finding: its source, and whether it belongs in this row.
