# G6 (e) row draft: which rows REM relaxes (2026-12-21, for reviewers A+B)

Finding (G2 E5 dev probe, /mnt/project-files/g2/e5-dev-probe-1221/E5-DEV-PROBE-1221.md, reviewers A+B):
the staged bout's `rem` relaxes only the argmax row of each recombination, so a row pushed down by
conflicting teaching is never relaxed, and its consolidated old memory cannot re-emerge through sleep.

## Checked on the code (owner of the runner: this thread, G6 part (e))

- REAL in the runner: `engine/staged_sleep_bout.py::_run_bout`, rem branch: `li = ixn._argmax_label(...)`
  then `stack.relax(li, 1)`; no other row is ever relaxed. The new `noise` / `noise_uniform` stages inherit it.
- NOT on the live tick: no Brain path calls the runner automatically. Its callers are `Brain._r2_run_bout`
  (persistent bouts, invoked by instruments), R3's F5 campaign (`sleep_plasticity_ab`), `replay_hydration`,
  and the E5 probe (`learner_bout`). `Brain._sleep_tick` does not call `relax`. So the gap is in every staged
  bout's REM, not in today's nightly tick; it would become live the moment a scheduler runs staged bouts.
- CORRECTED 2026-12-21 (reviewer A's reproduction): the earlier line here quoted the probe table G2 has
  withdrawn ("B_priv equal to the argmax runner on every seed"); it was stale. A's own read, exposed seeds
  8000-8003 on fixture v0 plus 8000 on v1, 7 bouts / 448 REM presentations, A and B_priv after the night
  (v1 off | v2 off | v1 on | v2 on; "on" = replay deposits on):
  v0 8000: 0,.5 | 1,.25 | 1,.5 | 1,0; v0 8001: 0,.75 | .75,.5 | 1,.25 | 1,.25; v0 8002: 1,.5 | 1,.5 |
  .75,.75 | .75,.25; v0 8003: 0,.5 | 1,.5 | 1,.75 | .75,.5; v1 8000: 0,0 | .3125,0 | 0,1 | 0,.6875.
  With replay off v2 brings A back but B_priv is LOWER on 8000 and 8001. With replay on v2 never brings A
  back where v1 did not, is lower on A once (8003), and lowers B_priv in 4 of 5 cases. What decides A is
  NREM replay (the 64-entry ring still holding A's teaching on v0, not on v1), not REM.

## Reviewer verdicts (2026-12-21)

- A: finding CONFIRMED (REM's rest never reaches a pushed-down row); v2 DECLINED as an adoption candidate.
  Bring-back route: the preregistered replay-on comparison in docs/handoff/G6-REM-V2-PREREG-DRAFT-1221.md.
- B: CONFIRM WITH CHANGES (folds built at c4f4cc260), then YES to A's ruling.
- JOINT (A+B agree): `rem_v2` stays opt-in, never a default, and adoption only through the replay-on prereg
  (r1). Fence built: static red that nothing in src names it but the runner (and the prereg driver, once
  built); LIFECYCLE: if not adopted, `NEW_PLANS_REFUSED` refuses new rem_v2 plans while held plans still decode
  and redo. FLAG for B: B's wording was "a dated line removes it"; A's refuse-new-but-keep-decode form is used
  because removing the decoder would strand a lake that already holds a v2 bout (redo would refuse a restart).

## Proposed row

- **Rule:** each REM / drive presentation relaxes EVERY row that has a cascade, one diffusion step each
  (parameter-free; reads no label; the forward argmax is still computed and reported, never used to pick
  the relaxed row). Recommendation over the alternatives below.
- **Versioning (needed, not optional):** R2 redoes persisted bouts by re-running the plan. A pending
  `staged-bout.v1` bout redone under a new rule would mismatch its digests and refuse a restart. So the rule
  is a new profile `staged-bout.v2`; v1 plans keep the argmax rule forever (redo-exact), new bouts write v2.
  F5's post-data records stay v1 and are not re-read.
- **Compute disclosed:** relax steps per presentation become n_rows (today 1). Presentations are unchanged,
  so C19 (staged vs flat equal presentations) is unaffected; relax steps are reported per stage and per row
  in the participation census.

## Reds

1. After A then conflicting B teaching, a rem-only v2 bout relaxes A's row at least once (v1: zero; the
   probe measured 0 of 643).
2. On the E5 fixture, deposits OFF, 448 rem presentations: v2's A score >= v1's on every dev seed and
   B_priv >= v1's on every dev seed (the probe's numbers as the expectation, read on fresh dev seeds).
3. A v1 plan redoes exactly under the new code (crash before checkpoint, fresh process); a v2 plan likewise.
4. Row choice reads no label: the guard refuses a labelled drive item before any relax (existing red kept).
5. Per-row relax counts in the census equal presentations x 1 for every cascaded row.

## Alternatives weighed

- Winner + runner-up (the competing pair): fixes the two-task case, but with three or more conflicting
  tasks the oldest can still sit at rank 3 forever. Loses to "every row" on P4b.
- Rows within a fixed fraction of the winner's drive: needs a new constant tuned on data (P8 risk).
- Relax rows round-robin, one step per presentation (equal compute to today): every row eventually relaxes,
  but n_rows times slower; the registered budget would no longer reach the old row on a large readout.

## Built (2026-12-21, reviewer B's folds; opt-in, NOT a default until reviewers A+B both confirm)

- `engine/staged_sleep_bout.py`: stage `rem_v2` (V2_STAGES); `plan_profile` writes `staged-bout.v2` iff a
  v2 stage is present and refuses v2 mixed with the drive stages (those stay pinned to v1). `decode_bout`
  accepts both profiles; the canonical re-encode refuses a v2 plan relabelled v1. `rem_v2` takes rem's
  recombination path (needs >= 2 replayed) and relaxes every row one step per presentation;
  `StageReport.relaxed` = {row: steps}, written for v2 stages only, so v1 records stay byte-identical.
- Reds (tests/test_staged_sleep_bout.py, tests/test_r2_sleep_bout.py): v1 payload byte-identical literal and
  no `relaxed` key in v1 records; v2 profile + v2/drive mix refused + forged-v1 refused; per-row counts =
  presentations for every row (red 5); scheduled rest: two v2 runs with different codes leave equal weights,
  while v1 with the same codes does not; a labelled v2 item is refused before any relax (red 4, zero relax
  calls); one-way door: a v1-only decoder refuses drive and v2 plans; v2 crash-before-checkpoint redo exact in
  a fresh process (red 3, pool).
- C19 meaning shift: equal presentations no longer mean equal relax work under v2; relax steps are now
  reported per row. Cost at scale: n_rows relax steps per presentation (a batched relax equivalence check is
  owed, LOW, before any large readout uses v2).
- NOT built, needs board seeds: red 2 (E5 fixture, deposits off, v2 >= v1 on A and B_priv) and B's medium red
  (third task C taught last must not drop under v2, deposits on and off). If v2 lowers C, that trade goes to
  Luan. Reviewer A's G2 read (via the coordinator, 06:58Z): on G2's E5 fixture v0, seeds 8000-8003, deposits
  off, resting every row 448 steps is bit-identical to the runner relaxing every row once per presentation,
  so G2's E5' read already is a v2 night; on fixture v1 seed 8000 with the original stack the rest leaves
  A 0.3125 / B_priv 0.0 vs the current runner's 0.0 / 0.0 (pending G2's calibration).
