# G6 (e) prereg DRAFT r0: REM v2 vs v1, replay on (2026-12-21, for reviewers A+B; NOT frozen, nothing read)

Route: reviewer A's verdict item 2 on docs/handoff/G6-REM-RELAX-ROW-1221.md, folded with reviewer B's
task-C red. The `rem_v2` stage and its reds already exist (PR 116 c4f4cc260), opt-in only; this read decides
whether v2 becomes an adoption candidate. Nothing below is run until A+B confirm this text.

## Question

Does relaxing every cascaded row in REM (v2) recover a pushed-down older memory more often than v1 (argmax
row only) in a REAL sleep bout (NREM replay deposits on), without costing the newest learning?

## Fixture and seeds

- G2's fixture v1, `aii_confirm.e5_codes` (A taught, then conflicting B for 41 epochs; B_priv held-out),
  pinned by its blob at G2's frozen head (the sha goes here at freeze). Extended with a third task C,
  disjoint codes, taught LAST (B's red); C's held-out read is C_priv.
- Seeds: 50640-50647 (8 dev seeds, PC board SEEDS.md line 191, claimed 2026-12-21, nothing run). NOT 50600-50615 (G2's
  sealed calibration), NOT 8100-8129 (G2), NOT 8000-8003 (exposed by A's reproduction).
- One bout plan per arm, the registered budget: 7 x (nrem 64 / rem 64) presentations, same `rng_seed` per
  seed for both arms; the arms differ ONLY in the stage name `rem` vs `rem_v2`.

## Arms and reads

- PRIMARY (deposits on, the informative arm per B): v1 vs v2, each from a deep copy of the same taught brain.
- BESIDE (deposits off, report-only): the same pair with replay deposits off; expected to show loss under
  both rules (A's v1 8000 read), so it decides nothing.
- Reads after the bout, learning off: A, B_priv, C_priv (accuracy on their held-out codes), per seed.
- Recorded per arm: per-row relax counts (`StageReport.relaxed`), presentations, deposits, wall time, and
  the per-presentation cost line (v2 relax steps = n_rows per REM presentation, v1 = 1).

## Adoption rule (written before any read)

v2 becomes an adoption candidate only if ALL hold on the primary arm:
1. A: v2 > v1 on more seeds than v2 < v1 (ties count for neither).
2. B_priv: on no seed is v2 below v1 by more than G2's calibrated delta (the delta from G2's E5' calibration
   once published; until then this rule cannot be applied and the read waits).
3. C_priv (newest learning): same bound as B_priv.
Otherwise v2 stays opt-in, recorded as "not adopted", and no second attempt on these seeds. A v2 that lowers
C_priv beyond the delta while winning on A is a trade that goes to Luan, not settled here.

## If adopted (then, not now)

Versioning is already built (staged-bout.v2, v1 plans redo exact). Still owed then: the red where an older
build refuses a v2 bout (built: one-way-door red), the per-presentation cost line in the census, and both
reviewers' confirmation before any default change. v2 on the live brain goes on Luan's restart list.
