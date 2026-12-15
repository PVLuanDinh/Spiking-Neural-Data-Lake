# ARC A-track levels A0 and A1 -- PRE-REGISTRATION DRAFT r0, 2026-12-15

Status: DRAFT r0, not frozen. No seed claimed, nothing run. Governs A0 and A1 of
`engine-test-ladder-ARC-RECUT-DESIGN-1215.md` (sections 2, 8-14). Ruling: Luan 2026-12-15 21:33:40Z ("ARC as target,
keep engine gates"). Interface pinned: grid thread `claude/project-thread-ajo5rg` 7c9e3b03e (draft PR 108,
`readout/grid_answer.py`, `Brain.answer_grid_task`); re-pinned by dated line if a fold moves it. Generator:
`arc-task-generator-DESIGN-1215.md` r2 (863b524d6), module not built yet.

## 1. What the interface does as built (facts the reads depend on)

- `Brain.answer_grid_task(demos, tests, arm)` teaches a FRESH `GridReader` on the task's demos (stop at the first pass
  that reproduces every demo output, else `MAX_PASSES` = 40), answers each test with learning off, two attempts.
  It runs on a deep COPY of the brain's reservoir and writes nothing to the lake.
- Consequence: nothing is retained between tasks. Each task is a separate few-shot read. So, in v1:
  - G-a (re-solve cold after the level) and G-e (restart re-solve) are NOT APPLICABLE: there is no kept state to lose.
    Reported as "not applicable: no retention as built (grid thread: solved grid readers owed, P4b)". They become
    live, by dated line, when a kept grid reader lands.
  - Teach tasks have no effect and are not used at A0-A1. Re-cut section 13/14 and generator section 10's leakage rule
    still run (trivially met: the only grids learned before a read are that task's own demos).
  - A0-A1 are "committed" in name only; the sitting brain is not changed by them.
- Arms: `reservoir` (the engine claim: reader on the reservoir's response) and `percept` (control: reader on the
  64-wide frame). BOTH are reported at every level; the reservoir is credited only where the reservoir arm passes.

## 2. A0 (plumbing)

- Tasks: 8 hand-checked fixture tasks, A1 family (injective colour map, 1x1-3x3, 3 demos, 1 test), committed as JSON
  under `evidence/arc-a0-fixtures/` with a file sha before any read; each satisfies generator rules 1-3 (checked by
  hand and by the generator's checker once built).
- Pass = all of:
  1. Planted positive control: a `GridReader` on the percept arm with weights set by hand from the task's true map
     (cell-colour lines to the mapped colour) answers all 8 exactly on attempt 1. Else the read does not count.
  2. Echo, constant (first demo output) and random-from-palette (2 attempts, seeded per task) score 0 of 8.
  3. Determinism: each arm, same brain seed, run twice in fresh processes -> byte-identical attempts and confidences.
  4. Gate L0 passed on the same sitting (else `GATE_UNMET:L0`).
- No accuracy bar on the brain's own arms at A0; their exact counts are reported.

## 3. A1 (one global colour map, held-out test grid)

- Tasks: n = 20 per brain seed from the generator's scored stream `arc.gen.scored:A1:{seed}`, 2x2-3x3, 3 demos,
  1 test; rules 1-6 of the generator design (r2) apply.
- Brain seeds: 4, from a board block claimed after both lenses confirm this draft; reserve 4, used only on VOID.
- Score: pass@2 exact (pass@1 beside). Per seed and arm, pass = exact on >= k of 20, where k = the larger of the
  one-sided binomial (alpha 0.05) bound against the best NON-ceiling baseline's pre-drop rate and the floor 10.
  Lens finding carried: at A1 the non-ceiling baselines score near 0, so k = 10 comes from the floor. The demo
  colour map ceiling (100% by construction) and the full-DSL `arc_solver` ceiling (`time_budget=None`) are printed
  beside k.
- Level pass for an arm: pass on >= 3 of 4 seeds. Gates: L0 and L1 on the same sitting (`GATE_UNMET` otherwise).
- Reported beside: cells right vs echo's cells right, output size right, passes used, per-task exact table.
- Pre-data expectation (grid thread dev, toy recolour: reservoir 0/20 exact, percept 17/20): the reservoir arm FAILS
  A1 and the percept arm passes. A1 passed only by the percept arm credits the grid reader, not the reservoir.

## 4. Runner and reds (this thread builds, after the generator)

- R3 `instruments/arc_alevel_run.py`: scratch home (`NORD_HOME` scratch, `SNDL_LIVE_HOME_GUARD=1`), calls
  `Brain.answer_grid_task` at the pinned sha; the scorer holds test outputs and programs (G-c); fsynced JSON lines
  with header (git head, interface sha, generator sha, fixture sha, env key).
- Reds: (a) planted control fails if one fixture's map is corrupted; (b) an echo stub scores 0 on A0; (c) a
  non-deterministic stub fails A0.3; (d) the examinee path cannot import the generator or read test outputs;
  (e) a record missing the arm label is refused; (f) an interface sha other than the pinned one is refused; (g) a FAIL
  is never replaced by a reserve seed.

## 5. Questions for the lenses

- Q1. Is marking G-a/G-e "not applicable" right, or should A0-A1 wait for a kept grid reader?
- Q2. Is 3 of 4 seeds the right level rule, given each seed is 20 tasks?
- Q3. Should A1 report the percept arm as a control only (no pass/fail), since it is not the engine claim?
