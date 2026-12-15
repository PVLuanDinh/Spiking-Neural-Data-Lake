# ARC A-track levels A0 and A1 -- PRE-REGISTRATION DRAFT r1, 2026-12-15

Status: DRAFT r1, not frozen. Section 6 (lens A/B round-1 folds) GOVERNS where it differs from sections 1-5. No seed claimed, nothing run. Governs A0 and A1 of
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

## 6. r1 folds (lens A design, lens B code-as-built, round 1 on r0; both CONFIRM WITH CHANGES; applied)

**Pin (B-1, HIGH).** The interface is pinned at grid branch head d62db105e (the fold after 7c9e3b03e; it changes
only `tools/arc_score.py`, a test and the design). "Interface sha" = the blob shas of `readout/grid_answer.py` and of
the `Brain.answer_grid_task` hunk, recorded in R3's header; red (f) compares those. R3 runs from a worktree of the
grid branch merged into this branch's runner commit (no merge to main).

**Stateless, checked (A-4, B-2).** A0-A1 are reclassified "stateless" by a dated line in the re-cut design
(section 15 there), replacing "committed" for these two levels. Wording: only the brain's `_grid_percepts` counter
moves (brain.py:5824); reservoir, fingerprint and lake are untouched (grid thread red R7). New red (h): the lake and
the brain's state hash, minus that counter, are byte-identical before and after A1. Labels read "A1 (stateless,
G-a/G-e N/A)". A0-A1 tasks join the cumulative re-solve set by dated line once a kept grid reader lands. Q1: proceed
now.

**Fixtures 2x2-3x3 (A-1, B-4, HIGH).** 1x1 contradicts generator rules 1 and 3, and lets echo or random hit. A0
fixtures use 2x2-3x3; each test output differs from its test input and from the first demo output.

**Controls through the same path (A-2, HIGH).** A0.2 is replaced: echo, constant and random run through the same
runner and scorer as the brain; pass condition = the scorer's counts equal an independent recount from the fixture
JSON. Random's count is reported against its computed chance, with no bar.

**Planted controls, both arms (A-3, B-3, HIGH).** A0.1 becomes two controls, both required (else that arm's A0/A1
results are VOID):
- percept arm: `grid_answer.answer(reader, None, t, answer_shape(demos, t), "percept", {})` with
  `reader.beta[i, map[i]] = 1` for colours i in 0..9 (the cell's own frame lines 0-9). Covers frame, answer, shape
  and scorer; not `teach()`. Exempt from red (d) (it reads the map by construction).
- reservoir arm: a reader taught on the reservoir arm on demos PLUS the test pair, no pass cap, through
  `grid_answer.teach`/`answer` on the same reservoir copy and cache; must answer all 8. Covers `pool.percept`, the
  copy and the cache.

**Sealed scoring (A-5).** The examinee runs in a subprocess and receives stripped JSON (demos and test inputs only);
the scorer runs in its own process with outputs and programs. Red (d) tests across that boundary.

**Pass rule exact (A-6, Q2, Q3).** k = the smallest k with P(X >= k | n = 20, p0) <= 0.05, p0 = the best
non-ceiling baseline's pre-drop rate measured on a 200-task draw from stream `arc.gen.predrop:A1`; k = max(that, 10).
Task stream seed = brain seed. A seed is VOID only on a crash, a refusal by the interface, or a failed planted
control; never on a low score. MAX_PASSES = 40 is C8's per-task compute cap for A0-A1. Level rule stays 3 of 4 seeds;
the pooled 80-task Wilson interval is reported beside. Percept arm gets a pass/fail as a VALIDITY check: if it fails
A1, the reservoir arm's A1 result is "uninformative", not FAIL. Reservoir credit unchanged.

**Determinism (B-5).** R3 calls `torch.set_num_threads(1)`, serialises confidences with `repr`, and adds
`tools/determinism_baseline.json`'s sha and the partition baseline sha to the env key.

**Passes (B-6).** `passes` = 40 whether or not the demos were solved on pass 40 (grid_answer.py:171); R3 reports a
separate demo-solved flag (recomputed by the scorer from the attempts on the demos is not available, so R3 asks the
grid thread for the flag; until then "passes 40" is labelled "cap reached, solved unknown").
