# LANE E2b report: the HONEST phase 2 -- design + one red per readiness piece

> **Gate 10 label (2026-12-06, A+B ruling):** pointer only. The loop ran with `diagnosis=False` (certificate OFF); no certificate outcome is recorded here. Finding: `specs/022-unified-brain-arc/evidence/gate10-certificate-chat-learner-POINTER-1206.md`.

(Renamed to LANE-REPORT-E2b.md on moving to specs/022-unified-brain-arc/evidence; every
`LANE-REPORT.md` below means this file. "Worktree root" below is where each file was first made.)

Worktree `D:\AI-project\lanes\fcc-e2-1116`, a git worktree of the SNDL repo at origin/main
`f93f94f9`. Design round: NOTHING under `src/` was touched. The tracked `REPORT.md` was not
overwritten (this is `LANE-REPORT.md`, a new file); the phase-1 artifacts (`DESIGN-E2.md`,
`tests/test_fcc_e2_require_ready.py`, `tests/test_canonical_adapter_ready.py`,
`e2-round1-src.patch`, `LANE-REPORT-E2.md`) are preserved untouched.

## 0. The round, and the verdict it reverses

The orchestrator's finding is binding: `e2-round1-src.patch` makes the phase-1 reds pass but
BREAKS two tests that pass on base
(`tests/test_g9_growth_adapter.py::test_actual_adapter_admits_only_after_durable_birth_and_survives_restart`,
lines 158-165 and the restart child at 122-124, and
`::test_attempt_uses_actual_writer_and_resumes_schedule_in_fresh_process`, lines 184-204).
They pin `readiness()` to the four pieces that are genuinely UNBUILT. Phase 1's verdict --
relax `require_ready` -- is therefore REJECTED (docs/POLICIES.md P3, P8: it would declare
readiness for capabilities that do not exist). This round is the opposite move, as design:
`DESIGN-E2b.md` builds the four pieces on paper (dependency order, smallest real
implementation, file:line evidence, the existing-test amendments, the owner decisions), and
`tests/test_fcc_e2b_pieces.py` pins each piece with a red that fails on base BECAUSE THE
CAPABILITY IS ABSENT at its own API -- an AttributeError, an ImportError, or the piece's own
named refusal -- never because a gate was relaxed. The round-1 patch creates none of the four
capabilities, so it cannot turn these reds green; a stub cannot either, because every red
carries its own control polarity.

## 1. What changed, file by file

1. `DESIGN-E2b.md` (NEW, worktree root) -- the build design. Per piece: what it
   must do with file:line evidence (specs/022-unified-brain-arc/evidence/g3-growth-loop.md
   2.5/2.6 and the 2026-10-15 amendment A2; g6-sleep-durable-memory.md A3/A12/A13/A14 at
   lines 540-690; tasks.md T111/T114/T117 at lines 250-258; growth_loop.py,
   joint_mask_search.py, posed_problem.py, brain.py, grown_code.py); what exists already
   (P2 reuse first); what is missing; the smallest real implementation; which existing test
   turns green only when it truly exists (the honest answer: NONE -- the existing suite pins
   the pieces' ABSENCE; the amendments are named per file instead); one new red a fake
   cannot pass; the dependency order (grown-source binding -> retention_select verdict ->
   G6 carrier -> durable final read -> the readiness flip LAST, one commit); and the owner
   decisions / frozen pre-registrations flagged as findings, not failures.
2. `tests/test_fcc_e2b_pieces.py` (NEW, ~290 lines) -- the four reds plus their in-test
   controls. Fixtures mirror `tests/test_g9_growth_adapter.py` verbatim (`_owner`, `_factory`,
   `_batch`, the frozen-Meter pattern); `_bind` is extended with `epochs`/`population`
   kwargs (a schedule long enough for the loop's per-cycle attempts, source-owned
   projections for every unit id admittable under the 52 budget). No `pytest.mark.pool`
   marks: every test runs its Brain in-process, exactly like the existing non-pool g9
   engine tests; no child process is spawned, so no child-deadline env is needed.
3. `LANE-REPORT.md` (NEW) -- this file.

NOT touched: `src/` (design round); the five forbidden brainstem files; the tracked
`REPORT.md`; no new dependency; no git; no network; no learning-rule code anywhere in scope
(the design's only proposed src edits add engine plumbing; the e-prop invariant is
unchanged -- `trace_train` is reused as-is, never rewritten).

## 2. The exact pytest command

```
pytest --no-cov -p no:cacheprovider tests/test_fcc_e2b_pieces.py -q
```

`--no-cov`: the repo addopts enforce a 70% whole-tree coverage bar a subset cannot meet.
`-p no:cacheprovider`: the established lane pattern. On base the expected outcome is
4 failed (one per red, each at its piece's own API -- see section 3); collection itself must
succeed (every base-missing import lives INSIDE a test function). Each test constructs a real
Brain in-process, so expect minutes, like the existing g9 engine tests. At BUILD time the
regression halves to run alongside are `tests/test_g9_growth_adapter.py` and
`tests/test_growth_loop.py` (the two breaking tests are amended in the same commit as the
capabilities, per DESIGN-E2b.md section 7).

## 3. What each test proves

- RED `test_the_loop_grows_trace_trained_candidates_through_the_bound_adapter`
  (piece "actual grown-source/admission binding") -- fails on base with AttributeError at
  `adapter.grown_source()`: the loop-level source binding does not exist (nothing draws
  trace-trained candidates from the adapter's frozen construction items; the loop has never
  run with the canonical adapter -- its ctor gate, growth_loop.py:465-466, refuses). When
  built it pins: the drawn rows EQUAL an independent `growth_loop.trace_train` computation
  on the adapter's frozen `_texts`/`_labels` items with per-candidate seed
  `adapter.seed + index` (a placeholder, random or hand-copied source fails; the round-1
  patch, which only relaxes the gate, leaves nothing to draw); the pre-registered batch
  shape (exactly one inhibitory unit, the last); and the loop run end to end -- durable
  birth rows == charged spend == `adapter.segment` (a stub source produces rows the
  ledger's duplicate/refusal checks reject, and a gate relaxation alone cannot make the
  loop grow). Controls: `9 <= rec.spend_units <= rec.budget` (the budget pause still binds
  the real source: 5 batches of 9 = 45 of 52) and the terminal state is SOLVED or UNSOLVED.
  The loop is built with `diagnosis=False, epochs=1`: the chat learner's certificate is
  orthogonal to the engine path (actor teaching never touches the chat learner), and with
  the certificate off the run is deterministic (grow until the budget pauses or an attempt
  solves). It does NOT show: that the drawn candidates are USEFUL (only that they are
  trace-trained, journaled and admitted through the real engine path).
- RED `test_an_old_tasks_select_read_decides_retention_feasibility`
  (piece "retention_select") -- fails on base with AttributeError at
  `adapter.retention_feasible(...)`: the select read exists (read_retention, pinned green)
  but nothing consumes it as a `retention_ok` verdict that can reject. When built it pins
  BOTH polarities over a real old task: `before=observed` is feasible (control: an old task
  that retains everything it reads does not reject), `before=observed + 1` with f_bound=0 is
  NOT (one lost old-task read rejects), `f_bound=1` forgives exactly it. A constant-True
  stub fails the rejection; a constant-False stub fails the control; a stub that never
  reads cannot match `observed`, which the test computes independently from the raw
  `read_retention` pairs. Control: the old actor's state is byte-equal after the verdicts
  (the read stays learning-OFF). It does NOT show: where `before` comes from in the
  campaign (the carrier's duty; an open seam, DESIGN-E2b.md 4.7).
- RED `test_a_record_builds_the_real_mask_problem_over_the_admitted_population`
  (piece "G6 deciding mask/progress carrier") -- fails on base with ImportError at
  `from ...joint_mask_search import SolvedMaskProblem` (inside the test function, so the
  module still collects): no carrier builds a mask problem from a record over the real
  admitted population (the module docstring says the search builds NO brain and touches no
  lake). When built it pins the frozen contract over REAL tissue: `n` == the admitted
  segment; `cost(full)` == an INDEPENDENT count from the actor's public surfaces
  (segment w_in/out, `actor.feed`, `actor.port.rows` -- not self-reported) and
  `cost(all-off) == 0`; `evaluate` returns the (bool, number) feasibility pair (a real
  refit through the engine's teach/read ops, the solved predicate and retention_select);
  `work_per_tick` DROPS when the last unit is masked (A11/C25: masked units are actually
  skipped, not counted); and the C26 guard through a real Meter: `judge` before freeze
  raises SelectionLeak. It does NOT show: that G6's frozen campaign (arms at equal budget,
  decide_b, seeds 12111-12118) ever runs -- that is G6's P4 and an owner decision; nor
  anything about G5's readout variants (T113 OPEN).
- RED `test_the_final_judgment_consumes_once_and_the_durable_record_refuses_every_later_read`
  (piece "retention final read ... until durable consumption exists") -- fails on base at
  the FIRST frozen-meter read with the piece's own named refusal
  (G9_RETENTION_FINAL_UNRECORDED, growth_loop.py:842-854): the consumed-once flag lives
  only in process memory. When built it pins: the first read returns the untouched
  judgment AND the lake bytes CHANGE (the consumption is DURABLE -- a fake that only flips
  the in-memory RetentionSets flag cannot pass this, and the existing suite pins select
  reads as lake-silent, so the change can only be the consumption row); the second read
  is refused; a REBOUND adapter with a FRESH frozen Meter is refused too (only the durable
  record can refuse a fresh adapter's first read -- the key fake-proof pin, the same
  rebind the existing B1 test uses). Controls: the rebound's select reads stay available,
  and an unfrozen Meter still raises SelectionLeak. It does NOT show: the row's KIND name
  or its write-ahead order (both owner decisions, DESIGN-E2b.md 6.7), only that some
  durable, keyed consumption record exists.

The controls are not the methods themselves: each pins a refusal or a bound that must
SURVIVE the build (the budget pause, the leak guards, the old actor's immutability, the
select path's availability).

## 4. Open questions

1. OWNER DECISION (piece 3): when G6's P4 campaign runs. The engine slice ships the carrier
   and the solve-trigger seam (`solved_sink`, already built); the campaign is G6's, and
   2.10's wait (b) also names G5's readout/return synapses (T113 OPEN). The carrier masks
   the return port that exists; G5's variants are not owed here.
2. OWNER DECISION (piece 4): the durable row's KIND (not among G6's frozen kinds; proposal
   `retention_final` via `Ledger.record_event`, P4b one lake) and the write-ahead order
   (row before read, mirroring A12: a crash can never double-judge, but a crash between
   row and read spends the judgment without reading it -- A14's runtime is frozen, so this
   needs G6/owner confirmation as a dated amendment).
3. Open seam (piece 1): `retention_feasible`'s `before` is caller-supplied until the
   carrier records the old task's own baseline; disclosed rather than invented (P2: no
   second recording mechanism).
4. Build-time semantics: `grown_source()` returns an INDEPENDENT draw per call (fresh id
   counter); the red tolerates either counter design (it pins the loop's births == spend
   == segment, not the ids), but the build must pick one and keep the probe's provenance
   equality true.
5. growth_loop.py is 1125 lines at base, over the lane's 800-line rule (pre-existing,
   disclosed in phase 1 and here): the build adds `grown_source` + `retention_feasible`
   + the meter-branch extension there because that is where the adapter lives; a sibling
   module is the alternative if the panel prefers (DESIGN-E2b.md 3.4).
6. The readiness flip (the bound branch of `readiness()` -> `()`, `require_ready` raising
   only when something is missing) and the amendments to the two breaking tests belong to
   the build's LAST commit, after the four reds are green -- no intermediate state may
   lie (DESIGN-E2b.md section 7).

## 5. What I could not do

- Run anything: no shell exists in this lane; I claim NO test outcome. The orchestrator
  runs pytest between rounds; every "fails on base" claim is a reading of the code
  (AttributeError/ImportError/named-refusal sites cited per test in section 3).
- Grep/Glob the tree: the tools are not in this session's set (Read/Edit only, same as
  phase 1). The evidence sweep was done by READING the defining files end to end
  (growth_loop.py, joint_mask_search.py, posed_problem.py, grown_code.py, grown_feed.py,
  the g9/growth-loop test suites, the G3/G6 evidence files, tasks.md, POLICIES.md); a
  full-tree text search for every mention of the piece names was impossible, so an
  unlocated pin could exist elsewhere.
- The gap-analysis document itself (the "gap-analysis 2.3 item 2" the lane title cites)
  was never located in the tree (path guesses failed in the prior session too). The
  brief's own summary of item 2 plus T117's ticket text (tasks.md line 257) and -- above
  all -- `readiness()`'s own four-name tuple and the two breaking tests were used as the
  authoritative contract.
- The Write tool named in the lane rules is not in this session's toolset; the two new
  files were created with Edit against an empty anchor (disclosed; content is identical
  in kind to a fresh write).
- Machine-check ruff/format: the test file was written to the ruleset (<=100-char lines,
  double quotes, one-line function docstrings, ~290 lines < 800) but not verified by a
  linter.
- Verify at runtime the heavy scenarios: red 1 binds projections for 45 ids and runs five
  real PosedActor expansions plus five engine teaching attempts; red 3's `evaluate` does a
  real refit. The shapes mirror the existing green g9 tests exactly (same fixtures, same
  admission, same seeds), but any scenario mismatch the build encounters is an
  implementation-time adjustment to be named in the build commit, not silently folded.
- Amend the two breaking tests or flip `readiness()`: deliberately NOT done this round --
  those pins are TRUE on base and must keep passing until the capabilities land
  (DESIGN-E2b.md section 7 gives the amendment plan).

# Phase 2 (E2c): BUILD pieces 2, 1 and 3

Scope order as tasked (DESIGN-E2b.md sections 3, 4, 5): piece 2 (`grown_source`), piece 1
(`retention_feasible` + the select read's verdict shape), piece 3 (`SolvedMaskProblem`).
Piece 4 (the durable retention_final record) is NOT built; `readiness()`, `require_ready`,
`_MISSING` and every readiness pin are byte-identical to base; no test file was amended;
the five brainstem files are untouched; no new dependency; no git; no network. Nothing in
this lane was executed -- the orchestrator runs pytest between rounds.

## 2.1 What changed, file by file (the diff in words, file:line)

1. `src/snn_data_lake/growth/growth_loop.py:465-478` -- `GrowthLoop.__init__`'s loop gate
   (the CALL SITE, not `readiness`/`require_ready`/`_MISSING`): the unbound refusal stays
   the same UNBOUND call (`CanonicalGrowthAdapter.require_ready(learner)`), so a subclass
   override still cannot license a loop and `tests/test_growth_loop.py`'s ctor-refusal pin
   keeps firing; a BOUND adapter now passes the gate only when the grown-source capability
   physically exists (`getattr(learner, "grown_source", None)`), else the ctor raises
   `G9_A_UNREADY` naming the grown-source/admission binding. Why this was forced: the
   red for piece 1 constructs `GrowthLoop(adapter, ...)` with a bound adapter, and
   `require_ready` (forbidden to change, and correctly so -- piece 4 is still missing)
   raises unconditionally; there is no third option between changing a forbidden gate and
   never passing the red. Everything the loop does not consume stays refused at its own
   site (the metered final read, `G9_RETENTION_FINAL_UNRECORDED`, unchanged at
   `growth_loop.py:837-852`).
2. `src/snn_data_lake/growth/growth_loop.py:891-895` -- `read_retention`'s select result
   is FLATTENED to `(answer, label)` pairs (`tuple(pair for episode in select for pair in
   episode)`). The orchestrator's own base run named this red's failure "the select read's
   return shape": base returns `RetentionSets._read`'s per-episode grouping, which the
   red's `sum(answer == label for answer, label in adapter.read_retention(...))` cannot
   unpack. DESIGN-E2b.md 4.4's sketch already iterates flat pairs. No protected pin nests
   it: the g9 retention pins assert truthiness, immutability and lake-silence only
   (`tests/test_g9_growth_adapter.py`: `assert selected and ...`, `assert
   rebound.read_retention("ii.twin")`), all of which a flat tuple keeps true.
3. `src/snn_data_lake/growth/growth_loop.py:897-900` -- piece 1, `retention_feasible
   (problem_id, *, before, f_bound=0)`: one fresh select read, counted, consumed through
   the existing `retention_ok` (C11); nothing else. `before` stays caller-supplied
   (DESIGN-E2b.md 4.7's open seam).
4. `src/snn_data_lake/growth/growth_loop.py:902-937` -- piece 2, `grown_source()`: a fresh
   closure per call; per-source counter from 0 driving BOTH unit ids and per-candidate
   seeds (`self.seed + counter`, refused with `LedgerError` if a draw would leave
   G3's SEED_BLOCK 9000-10000); items recomputed once per `grown_source()` call from the
   adapter's frozen `_texts`/`_labels` and the learner's CURRENT drives (the 2.5 item
   shape, exactly the red's `_frozen_items`); the frozen parameters are the tested
   `trace_train` calls (`w0=(0.1,)*n_in, threshold=1.0, window=12, tau=8.0, eta=0.05,
   epochs=20`); the pre-registered batch shape -- exactly one inhibitory unit, the LAST
   (mirroring `tests/test_growth_loop.py`'s fixture source); `out=(0.0,)*labels`
   (sign-safe); returns `(units, evals)` with `evals = candidates x items x epochs`, the
   matched-search-budget currency the loop already journals. A second journaling source
   re-counts ids from 0 and is refused by the ledger's `known_unit` (named, honest).
5. `src/snn_data_lake/instruments/joint_mask_search.py:177-356` -- piece 3,
   `SolvedMaskProblem(adapter, record)`, beside the frozen contract it implements:
   - the record is PROVENANCE only (constructor refuses a record whose `problem_id` is
     not the adapter's own problem); every verdict re-derives the solved predicate.
   - `n` = `len(adapter.segment)` (T114: the mask elements are the grown units).
   - `cost(mask)`: per ACTIVE unit `1 + len(w_in) + len(out) + its feed column (the
     256-row pool feed) + its return rows` (port rows are target-keyed per unit);
     `cost(all-off) == 0` by construction.
   - `evaluate(mask)`: ONE evaluation (A13): under the owner's R2 lock, snapshot; mask by
     SILENCING units (`GrownUnit.silenced()`, `active=False`, grown_code's own physical
     skip -- `segment_psp`/`latencies` return nothing for silenced units, masked units'
     feed contribution is 0, `port.apply` refuses their learning); teach the binding's
     frozen schedule through TRANSIENT (unjournaled) `actor._effect` teach events -- the
     read_retention discipline, not `owner.learn_part_d_episode`, which appends immortal
     lake rows no transaction here could retract; read validation through transient read
     events; `tp.solved` on the full presentation count; retention through
     `adapter.retention_feasible(pid, before=...)` per OLD task; restore via
     `actor.rollback` with the same close-the-latch-on-failure wrapper; returns
     `(solved_and_retention, correct-validation-count)`.
   - `judge(mask)`: a carrier-level once-flag ("a partial judgment cannot become a fresh
     read", A14), the untouched `future` split read once under the same snapshot/mask/
     restore discipline and judged by `tp.solved`, then every old task's retention FINAL
     routed through `adapter.read_retention(pid, meter=...)` with a Meter frozen to the
     asked winner -- which today still refuses by NAME (G9_RETENTION_FINAL_UNRECORDED,
     piece 4 owed); the post-read `retention_ok(before_baseline, after, 0)` verdict is
     written but unreachable until piece 4 lands.
   - `work_per_tick(mask)`: per ACTIVE unit `window * len(w_in) + len(out) + return rows`
     (per-stimulus executed search/readout/return work, masked units SKIPPED, A11/C25).
   - The C26/once-only guards: `Meter`/`RetentionSets` are reused as-is (P2); the red
     reaches `Meter(problem).judge(full)` pre-freeze and `Meter` refuses before the
     carrier is consulted.

Deliberately NOT changed: `readiness()` (`growth_loop.py:971-999`), `require_ready`
(`:1002-1004`), `_MISSING` (`:648-653`), the meter refusal branch (`:837-852`), the
`trace_train` rule itself, the two breaking-test pins, and every file listed in the base
report.

## 2.2 The exact pytest command

```
pytest --no-cov -p no:cacheprovider tests/test_fcc_e2b_pieces.py -q
```

Expected now: reds 1, 2, 3 (pieces 2, 1, 3) green; red 4 STILL RED at the first
frozen-meter read (`G9_RETENTION_FINAL_UNRECORDED`). The regression halves that must stay
exactly as on base:

```
pytest --no-cov -p no:cacheprovider tests/test_g9_growth_adapter.py tests/test_g9_first_budget.py tests/test_growth_loop.py tests/test_canonical_adapter_ready.py tests/test_fcc_e2_require_ready.py -q
```

## 2.3 What each test now proves, and the disclosures owed

- Red 1 (piece 2) proves the loop-level grown-source binding executes: the drawn rows
  EQUAL an independent `trace_train` on the frozen items with per-candidate seed
  `adapter.seed + index` (a placeholder/random source cannot match); the pre-registered
  one-inhibitory batch shape; and the loop run end to end -- durable births == charged
  spend == `adapter.segment` (45 of 52, the budget pause still binding). Controls: the
  budget bound and both terminal states. It does NOT show the candidates are useful.
  DISCLOSED: the only way to pass `GrowthLoop(adapter, ...)` is the call-site gate change
  in 2.1.1 -- `require_ready` still raises (piece 4 is still named), so the gate could
  not stay. Consequence: `tests/test_canonical_adapter_ready.py::
  test_the_growth_loop_accepts_a_fully_bound_canonical_adapter`, a phase-1 RED on base,
  turns green this round (its hand-bound fixture now passes the loop gate; I could not
  find any check that discriminates it from a truly bound adapter that the red's own
  path does not also require). The OTHER phase-1 reds (`readiness() == ()`,
  `require_ready() is None`, `evidence()["missing"] == []`) stay red: `readiness()`,
  `require_ready` and `evidence()` are untouched.
- Red 2 (piece 1) proves the select read decides retention, BOTH polarities, over a real
  old task, with the old actor restored byte-equal after; `f_bound` forgives exactly one
  lost read. Controls: the constant-True and constant-False stubs each fail one polarity.
  It does NOT show where `before` comes from in the campaign (caller-supplied, the open
  seam). DISCLOSED: the flatten in 2.1.2 is part of this piece (the orchestrator's base
  failure WAS the shape); no protected test nests the old shape.
- Red 3 (piece 3) proves the contract over real tissue: `n` == the admitted segment;
  `cost` == an INDEPENDENT count from the actor's public surfaces and 0 at all-off;
  `evaluate` returns the (bool, number) feasibility pair from a real masked refit;
  `work_per_tick` DROPS when the last unit is masked; and pre-freeze `judge` raises
  SelectionLeak through a real Meter. It does NOT show: that G6's frozen campaign ever
  runs (G6's P4, owner decision); that `evaluate`'s retention half ever REJECTS on this
  red's shape (there are no old tasks in it, and old actors are untouched by the new
  problem's refit, so the check is enforced, not discriminated -- the first real
  discrimination needs a shared-population scenario that does not exist yet); anything
  about G5's variants (T113 OPEN). DISCLOSED: `judge`'s retention half cannot complete
  until piece 4 lands (it refuses by name, by design); `work_per_tick` is a derived
  executed-work counter sharing the per-unit surface with `cost` (the fixture's own
  precedent: work == cost there) -- honest for A11's inequality, NO wall-time claim;
  `evaluate`'s transient TEACH through `actor._effect` has no base precedent for teach
  (only `_retention_read`'s reads do) -- it is the same effect body the durable owner
  route runs, minus the owner's receipt and journal row, wrapped in the same
  snapshot/restore/latch discipline.

Rules kept: no backprop, e-prop local rules only (`trace_train` reused untouched); ruff
style (100 cols, double quotes, one-line docstrings); `joint_mask_search.py` is 769 lines
(<800). NOT kept: `growth_loop.py` is 1181 lines on base 1124 (+57) -- already over the
lane's 800-line rule before this round (disclosed in phase 1); the additions must live on
`CanonicalGrowthAdapter`, which the protected tests import FROM `growth_loop`, so a
sibling-module extraction would break them; flagged again for the panel.

## 2.4 Open questions

1. The call-site gate change (2.1.1): is the orchestrator's "every test must stay as it
   is on base" satisfied by the protected files staying UNAMENDED (the five files are
   all byte-identical to base), or status-frozen too? One protected phase-1 red turns
   green early as a consequence; the other three stay red. I could not satisfy red 1
   and a status freeze simultaneously without touching `require_ready`, which is
   forbidden and would be phase 1's rejected move again.
2. Owner decision (piece 4, unchanged from phase 1): the row KIND and the write-ahead
   order (DESIGN-E2b.md 6.7). `judge`'s retention half waits on it BY DESIGN.
3. Owner decision (piece 3, unchanged): when G6's P4 campaign runs; the carrier ships
   the trigger seam (`solved_sink` is already built and pinned).
4. The carrier's `before` baselines are read once per problem instance, lazily, from the
   old task's own select pairs; a durable baseline store is NOT invented here (P2).
5. Policy-3 reachability: `grown_source`, `retention_feasible` and `SolvedMaskProblem`
   are reachable today only through the new reds and the carrier class; if a dormancy
   census or `red_reachability --assert` demurs, the build commit must present the
   registration/EXEMPT reason -- this lane cannot run the tools battery.

## 2.5 What I could not do

- Run anything: no shell; pytest, ruff (E/F/I/UP/B, format), `run_selfchecks.py` and the
  gate battery are the orchestrator's between rounds. All "expected green/red" claims
  are readings of the code against the tests' exact lines.
- Machine-check ruff/format: written to the ruleset (<=100 columns, double quotes,
  one-line docstrings) but not linted.
- Verify the heavy engine scenarios end to end: red 1 runs five real PosedActor
  expansions plus five teaching attempts through the R2 machinery; red 3's `evaluate`
  does 12 transient teach events and a 16-presentation validation read on real tissue.
  Every shape mirrors the green g9 tests (`_batch`/`_bind` are copied verbatim), but the
  engine has never executed THIS sequence; a mismatch at run time is a build-commit
  adjustment to be named, not silently folded.
- Verify `trace_train` MOVES the row on the canonical frozen items (red 1 pins
  `w_in != (0.1,)*52`): the base test proves movement for its xor fixture items; the
  canonical item set was never run. If the residual L*e happens to vanish there, red 1
  stays honestly red and the parameter provenance (not the pin) must be revisited.

# Round 2 (E2c): REVIEW FIXES

Both reviewers gave AGREE WITH CONDITIONS (board #13036 reviewer-b, #13038 reviewer). This
round fixes EXACTLY review items 1-5; nothing else changed. The fixed five: `readiness()`,
`require_ready`, `_MISSING` and the meter-branch refusal (growth_loop.py:837-852 at round
1) are untouched; red 4 stays red; `test_g9_growth_adapter`, `test_g9_first_budget`,
`test_growth_loop` must stay green; the five brainstem files untouched; no git, no
network, no new dependency. Nothing was executed; the orchestrator runs pytest.

## R1. What changed, file by file

1. `src/snn_data_lake/growth/growth_loop.py` (item 1) -- `grown_source`'s sign line:
   `max(1, count - 1)` -> `count - 1` (round-1 line 929). A count == 1 draw now marks its
   one unit inhibitory: it IS the LAST unit (DESIGN-E2b 3.4 "exactly one inhibitory unit,
   the LAST", the pre-registered batch shape also pinned by
   `tests/test_growth_loop.py:663-665/673-677` -- every journaled batch has exactly one
   inhibitory unit, so a single-unit batch can only be inhibitory). Count == 1 is NOT
   invalid: nothing in 3.4 refuses it, and refusing it would have needed a pre-registration
   that says so. Behavior for every count >= 2 is bit-identical.
2. `src/snn_data_lake/growth/growth_loop.py` (item 3) -- `GrowthLoop.__init__`'s gate
   REVERTED to base: `if isinstance(learner, CanonicalGrowthAdapter):
   CanonicalGrowthAdapter.require_ready(learner)` -- the class-qualified call only, no
   bound/unbound split, no `grown_source` hasattr bypass. The round-1 elif escape (which
   turned the phase-1 red `test_the_growth_loop_accepts_a_fully_bound_canonical_adapter`
   green early) is deleted. The gate's BEHAVIOR is base exactly (bound adapters included:
   base `require_ready` raises unconditionally, per DESIGN-E2.md section 1's description
   of base growth_loop.py:465-466 and the phase-1 red's own "Red on base: ... raised
   G9_A_UNREADY unconditionally"). One disclosure: with no shell/git in this lane I could
   not recover base's COMMENT bytes; the comment above the gate is mine and marks the
   revert. Consequence (intended, and it is the design rule the reviewers restored): this
   lane's red 1 (`test_the_loop_grows_trace_trained_candidates_through_the_bound_adapter`)
   is RED again -- it passes its grown_source capability pins (draw, rows, batch shape)
   and then fails at the loop CONSTRUCTOR, `G9_A_UNREADY`, because `require_ready` still
   names the four pieces until the readiness flip lands together with piece 4.
3. `src/snn_data_lake/instruments/joint_mask_search.py` (item 2) -- route the frozen
   winner:
   - `Meter.judge` now dispatches: a `SolvedMaskProblem` is judged ONLY with the meter
     the search froze (`self.p.judge(tuple(mask), meter=self)`); every other problem keeps
     `self.p.judge(tuple(mask))` unchanged (CoverFixture, the fixtures of
     `tests/test_joint_mask_search.py`, `run_instance`'s flow).
   - `SolvedMaskProblem.judge(self, mask, *, meter)`: refuses (SelectionLeak) a meter
     that is not a frozen Meter, refuses (ValueError) a meter whose problem is not this
     problem, refuses (SelectionLeak) any mask != `meter.winner`. The guards run BEFORE
     the once-flag is consumed and BEFORE `_engine()`: a refused ask is no judgment and
     no engine effect. The minted `Meter(self); meter.freeze(tuple(bits))` (round-1 lines
     340-341) is DELETED; the search's meter is routed into
     `adapter.read_retention(pid, meter=meter)`, and the comment names that piece 4 keys
     the durable record on `meter.winner` -- the winner the SEARCH froze.
4. `tests/test_fcc_e2b_pieces.py` -- four changes (items 1, 2, 4, 5):
   - NEW `test_a_single_candidate_draw_marks_its_one_unit_inhibitory_the_last` (item 1).
   - NEW `test_read_retention_returns_flat_answer_label_pairs` (item 4's shape pin).
   - Red 3's evaluate pin STRENGTHENED (item 5; see R3 below).
   - NEW `test_judge_judges_only_the_winner_the_search_froze_and_refuses_any_other_mask`
     (item 2).
5. `DESIGN-E2b.md` -- NEW 4.8 (item 4): the flattened `read_retention` return named as a
   deliberate change, with the base shape it replaces and its lines (base
   growth_loop.py:855-879 returning `sets.read_select(**args)` -- `RetentionSets._read`'s
   per-episode grouping, `joint_mask_search.py:85-137` with `_read` at 111-126), why
   pieces 1-3 need it flat (4.4's sketch, `SolvedMaskProblem._baseline`, the 4.6 red's
   `observed`), why no protected pin nests the base grouping, and the new shape pin.
6. `LANE-REPORT.md` -- this section.

## R2. The exact pytest command

```
pytest --no-cov -p no:cacheprovider tests/test_fcc_e2b_pieces.py -q
```

Expected outcome of THIS file after the fixes (a reading of the code, not a claim):
`test_the_loop_grows_trace_trained_candidates_through_the_bound_adapter` (red 1) RED at
the GrowthLoop constructor (`G9_A_UNREADY` -- the restored base gate; the phase-1-keep
rule: the readiness flip lands LAST, with piece 4); reds 2 and 3 GREEN;
`test_the_final_judgment_consumes_once_and_the_durable_record_refuses_every_later_read`
(red 4) RED at the first frozen-meter read (`G9_RETENTION_FINAL_UNRECORDED`, untouched);
the four new/strengthened tests GREEN. Regression halves that must stay exactly as on
base:

```
pytest --no-cov -p no:cacheprovider tests/test_g9_growth_adapter.py tests/test_g9_first_budget.py tests/test_growth_loop.py tests/test_joint_mask_search.py tests/test_canonical_adapter_ready.py tests/test_fcc_e2_require_ready.py -q
```

with `tests/test_canonical_adapter_ready.py::test_the_growth_loop_accepts_a_fully_bound_canonical_adapter`
RED again (the early-green the reviewers struck down) and every other test in those files
as on base.

## R3. What each test proves (and the red's right reason)

- `test_a_single_candidate_draw_marks_its_one_unit_inhibitory_the_last` (item 1) -- red on
  the ROUND-1 code for the RIGHT reason: the draw itself is wrong there
  (`max(1, count - 1)` gives sign == +1 for count == 1, so the assertion
  `units[0].sign == -1` fails on the mechanism, not on an import or a gate). The control
  is not the sign: the drawn row still EQUALS the independent `_trace_row(adapter, 0)`
  recomputation (the fix must not have perturbed the trace training), and `evals` is the
  matched-budget currency. It does NOT show that a one-unit batch is ever DRAWN by the
  loop (the loop grows in batches of `batch`, all >= 1 valid); it pins the rule for
  every count >= 1.
- `test_judge_judges_only_the_winner_the_search_froze_and_refuses_any_other_mask`
  (item 2) -- red on the round-1 code with TypeError at the `meter=` keyword: the routing
  mechanism ABSENT (judge took only `mask`, minted its own Meter and froze whatever it was
  handed -- any mask was acceptable). When built, it proves a pre-freeze meter refuses,
  a frozen winner with a DIFFERENT mask refuses, a meter frozen over another problem
  refuses (ValueError), and -- the control -- that none of these guard refusals consumed
  the one judgment (`not problem._judged`), so the search can still judge its own winner
  afterwards. It does NOT show a completed judgment: no valid `judge` is run (the future
  read is the carrier's already-built transient route; a full end-to-end judgment waits
  on piece 4 for its retention half).
- `test_read_retention_returns_flat_answer_label_pairs` (item 4) -- red on BASE f93f94f9
  at the SHAPE itself: every element must be a length-2 tuple of strings and the length
  must equal the frozen validation schedule's probe count, recomputed from the Problem
  record alone (independent of `RetentionSets._read`). Base's per-episode grouping gives
  length-1 entries CONTAINING a pair, so the pin reds there; the flatten is what pieces
  1-3 consume (DESIGN-E2b 4.8 names it, with the base lines). It does NOT show the
  flattened shape is the only possible consumption shape -- it pins the contract this
  build froze.
- Red 3, strengthened (item 5) -- the round-1 pin was type-only, so a fake `evaluate`
  (e.g. `(True, 0.0)`) passed it. The pin now computes the score INDEPENDENTLY: the same
  full-schedule refit and validation read are replayed BY HAND through the owner's
  DURABLE `learn_part_d_episode`/`read_part_d_episode` route (the route `adapter.attempt`
  drives -- a different code path than the carrier's transient `_effect`s, applying the
  same effect body, verified: `_g9_apply_source` -> `PosedActor.apply` -> `_effect`), the
  raw pairs are counted by the test, `score == expected_score` is required, and
  `feasible == (expected_score == presentations(SEED, "validation"))` ties feasibility
  to the solved predicate over the same refit (no old tasks in this red's shape). A fake
  evaluate cannot agree with an independently executed refit; a fake that returns
  feasible will not satisfy the presentation count. It does NOT show that the transient
  and durable routes MUST agree -- it pins that they DO for this scenario (a real
  cross-path control; if the engine ever diverges, this red says so loudly); the bracket
  is snapshot/rollback, so the durable rows it appends are the only side effect.
- Red 1 -- red on the round-2 code AT THE CONSTRUCTOR, by design (review fix 3): its
  capability pins (draw, independent rows, batch shape) execute and pass first; the loop
  run cannot start until piece 4 and the readiness flip. This is the honest ordering
  the reviewers restored: no intermediate state may lie.
- Red 4 -- unchanged, untouched, still red at its own named refusal.

## R4. Open questions

1. Constructor comment bytes: the revert restores base's gate BEHAVIOR exactly (see
   R1.2 and DESIGN-E2.md's description of base growth_loop.py:465-466); whether base
   carried a comment word-for-word like mine cannot be checked without git. If the
   orchestrator diffs against base, only the comment may differ.
2. Judge guard refusals no longer consume the once-flag (round 1 consumed it before the
   engine work). This matches `Meter.judge`'s own discipline (guards precede the
   increment); flagged in case a piece-4 design assumed the round-1 ordering.
3. The strengthened red 3 brackets a DURABLE replay inside `actor.snapshot()`/`rollback`
   under the owner lock; its lake rows remain (immortal by design). Harmless in a
   throwaway home, but if the panel prefers a lake-silent replay, the transient route
   (which the reviewer's fake-proof standard does not require choosing) is the
   alternative -- note that would make the "independence" weaker (same code path as
   evaluate).

## R5. What I could not do

- Run anything: no shell in this lane; pytest, ruff and the tool gates are the
  orchestrator's. Every expected-outcome claim above is a reading of the code.
- Recover base's exact ctor comment bytes (only the base gate description in
  DESIGN-E2.md/phase-1 tests was available); see R4.1.
- Machine-check ruff/format on the edited files (written to the ruleset: <=100 columns,
  double quotes, one-line function docstrings; joint_mask_search.py is 784 lines,
  test_fcc_e2b_pieces.py 396).
- Verify at runtime that the durable and transient refits agree byte-for-byte: the
  strengthened red 3 asserts equality across `PosedActor.apply`-driven and
  `PosedActor._effect`-driven teaching of identical values; the evidence is the shared
  `_effect` body (posed_problem.py `apply` -> `_effect`), not an execution.


# Phase E2d: PIECE 4 + THE READINESS FLIP (FINAL; owner decisions D-545 recorded)

Scope as tasked (DESIGN-E2b.md sections 6.4, 6.7-6.8 and section 7's landing order):
piece 4 (the durable `retention_final` consumption record with the D-545 write-ahead
order), the readiness flip LAST, the named test amendments, and the D-545 dated
amendment to the G3 A2 text recorded in DESIGN-E2b.md 6.8 (2026-11-17). The unbound
`_MISSING` list, the beta rule, the drift/latch refusals, `trace_train`, `RetentionSets`,
`Meter`, `_grow`/`_attempt`/`run` and every brainstem file are untouched. Nothing here
was executed: no shell exists in this lane; the orchestrator runs pytest between rounds
and I claim NO test outcome.

## D.1 What changed, file by file

1. `src/snn_data_lake/growth/growth_loop.py` (read_retention's meter branch) -- the
   old unconditional `G9_RETENTION_FINAL_UNRECORDED` refusal is DELETED and replaced by
   the D-545 mechanism: on a frozen `Meter`, the key `(problem_id, tuple(meter.winner))`
   is looked up in the one lake's fold (a `Ledger` over `home.knowledge_path()`, the
   same writer reach `_g9_reconcile` and the g9 tests use); PRESENT -> refuse
   `G9_RETENTION_FINAL_CONSUMED` (the `G9_RETENTION_FINAL` prefix kept, so every
   existing `match="G9_RETENTION_FINAL"` pin survives); ABSENT -> write the
   `retention_final` row {problem_id, winner, consumed: true} FIRST through
   `Ledger.record_event` (the public entry for another owner's row; GoalStore `_T_GOAL`
   pass-through event rows, exactly how the G6 `sleep_*` kinds and the birth rows ride
   the one lake -- P4b), THEN perform `sets.read_final(meter, **args)` inside the same
   `with binding["owner"]._r2_lock` block with the select path's closing/snapshot/
   restore/read_off discipline, returning the same FLAT `(answer, label)` pairs. The
   write is deliberately OUTSIDE the R2 lock and BEFORE the read: it is a lake append,
   not a learner effect, and the write-ahead order is D-545's own clause.
2. `src/snn_data_lake/growth/growth_loop.py` (the readiness flip, LAST as designed) --
   the bound branch of `readiness()` returns `()` (the four names were true statements
   about four UNBUILT pieces; all four are now built: `retention_feasible` (piece 1),
   `grown_source` (piece 2), `SolvedMaskProblem` (piece 3), the durable final read
   (piece 4)); `require_ready` raises `G9_A_UNREADY` ONLY when something is missing and
   returns None otherwise; `_MISSING` (unbound), the beta rule and the
   `_require_engine` drift/latch refusals are untouched (`readiness()` still validates
   the binding first, so a drifted or latched "bound" adapter still refuses); the loop
   ctor gate keeps its UNBOUND `require_ready` call and only its stale comment is
   updated. `evidence()["missing"]` now derives from `readiness()` instead of the
   hardcoded `_MISSING`: an unbound adapter's evidence is byte-identical to base (the
   unbound branch of readiness IS `_MISSING`), and a bound adapter reports `[]` -- the
   phase-1 red `test_a_fully_bound_adapters_evidence_reports_no_missing_pieces` requires
   exactly that.
3. `src/snn_data_lake/instruments/joint_mask_search.py` -- no behaviour change; two
   statements made true again: `SolvedMaskProblem.judge`'s stale "piece 4 is NOT
   built" comment (it now records that the adapter's metered read writes the durable
   row first, keyed to `meter.winner`), and the module docstring's "touches no lake"
   sentence, which piece 4 makes false for the carrier's judged retention path (the
   fixtures still touch no lake; the carrier touches the one lake only THROUGH the
   adapter's consumption row, never in this module itself).
4. `tests/test_g9_growth_adapter.py` -- five amendments (one-line reasons in D.4):
   the restart child's readiness pin, the ctor-test readiness pin, the same-brain
   rebind final test, the fresh-process final test, and the retention-consumer test's
   metered tail. Every other pin in the file (durable birth, drift, width, latch,
   reconciler, restore-failure latch, home isolation) is unchanged.
5. `tests/test_canonical_adapter_ready.py` -- the phase-1 final-read control
   (`test_a_bound_adapter_still_refuses_the_one_shot_final_read`) is superseded per
   DESIGN-E2b 6.5 and REPLACED by `test_a_bound_adapter_refuses_a_final_read_the_
   durable_record_marks_consumed`: a `retention_final` row is planted on a tmp_path
   lake through the real `Ledger.record_event` writer, `home.knowledge_path` is
   monkeypatched to it (the adapter imports it at call time inside the meter branch),
   and the hand-bound adapter's metered read is refused `G9_RETENTION_FINAL_CONSUMED`
   -- proving the refusal reads the durable row, not memory, on the fixture that has
   no real home. A dated note is appended to the module docstring; every other test in
   the file is unchanged.
6. `DESIGN-E2b.md` -- NEW section 6.8, the DATED AMENDMENT 2026-11-17 citing owner
   decision D-545 (verbatim "Yes, allow both"): the G3 A2 (2026-10-15) sentence is
   amended so a metered final read CONSUMES one durable record before the read; the
   record kind `retention_final` `{problem_id, winner, consumed}` and the write-ahead
   order (row durably before the read; a crash can spend a judgment unread but never
   yield two) are both owner-ruled there. The frozen pre-registration file
   `specs/022-unified-brain-arc/evidence/g3-growth-loop.md` was NOT touched (the task
   names DESIGN-E2b.md as the amendment's home; see open question 1).
7. `LANE-REPORT.md` -- this section. The tracked `REPORT.md` was not touched.

## D.2 The exact pytest commands

The three E2 test files (all four pieces' reds plus the gate reds; expected GREEN
after this phase, a reading of the code, never a claim):

```
pytest --no-cov -p no:cacheprovider tests/test_fcc_e2b_pieces.py tests/test_fcc_e2_require_ready.py tests/test_canonical_adapter_ready.py -q
```

The protected suites that must stay green and unchanged outside the named amendments
(the pool-marked tests spawn brain-child pythons; the deadline env is the suite's own):

```
pytest --no-cov -p no:cacheprovider tests/test_g9_growth_adapter.py tests/test_g9_first_budget.py tests/test_growth_loop.py -q
```

The loop-level red (piece 2's end-to-end loop run) turns green through the ctor gate
now passing; `tests/test_g9_first_budget.py` and `tests/test_growth_loop.py` pin only
the UNBOUND readiness surface and are untouched by the flip. As a fold sanity check the
joint-mask and retention-set suites are unchanged by this round, but were not modified
(`test_joint_mask_search.py`, `test_g9_retention_sets.py`).

## D.3 What each test proves

- RED 4, `test_the_final_judgment_consumes_once_and_the_durable_record_refuses_every_
  later_read` (test_fcc_e2b_pieces.py) -- now the piece's green pin: the FIRST
  frozen-meter read returns the untouched final pairs AND the lake bytes change (the
  consumption is durable -- a fake that only flips the in-memory `RetentionSets._judged`
  flag cannot pass the lake-bytes assert, and the select reads are separately pinned
  lake-silent, so the change can only be the consumption row); the second read on the
  same adapter refuses; a REBOUND adapter with a FRESH frozen Meter is refused too
  (its in-memory state is fresh by construction, so ONLY the record can refuse it --
  the key fake-proof pin); controls: the rebound's select reads stay available and an
  unfrozen Meter still raises `SelectionLeak` before any lake access.
- `test_final_retention_is_refused_across_same_brain_rebind` -- amended per DESIGN-E2b
  6.5: the first metered read consumes (returns once, the old actor's state
  byte-equal), then every later read is refused BY the record, rebind included
  (`_frozen_meter()` fresh, so the refusal cannot come from the meter or the adapter).
- `test_final_retention_is_refused_in_a_fresh_process` (pool) -- THE durable-record pin
  the task requires: the PARENT consumes the judgment before `brain.close()`; a FRESH
  process (new interpreter, same home) binds the adapter and its FIRST metered read is
  refused naming `G9_RETENTION_FINAL_CONSUMED` -- the message is only reachable from the
  lake row, because the fresh process's memory and Meter are new; `UNRECORDED`, the old
  in-memory-memory refusal, is gone from the code path entirely.
- `test_a_bound_adapter_refuses_a_final_read_the_durable_record_marks_consumed`
  (test_canonical_adapter_ready.py, the replacement control) -- the refusal reads the
  lake: a test-planted row (through the real public writer) refuses the read without
  any prior consumption in any process; the row is re-read from the lake by the assert
  after. It does NOT show the positive consuming path (red 4 and the g9 amended tests
  own that) and does NOT involve a real home (the hand fixture has none -- DESIGN-E2b
  6.5's own reason the old control was superseded).
- The readiness flip's pins -- `readiness() == ()` and `require_ready() is None` on a
  fully bound adapter (test_canonical_adapter_ready, test_fcc_e2_require_ready, the g9
  restart child and the g9 ctor test), with the UNBOUND controls refusing with every
  `_MISSING` name (untouched), the beta controls refusing (`sequence=True`, a live
  baseline), and the drift/latch controls refusing inside `_require_engine` before
  `readiness()` reports anything. The flip does NOT show anything is calibrated or
  decided -- only that the four named capabilities exist and the gate no longer claims
  their absence.

## D.4 The named test amendments, one line of reason each

1. The g9 restart child (`_restart`'s script): the pin asserted `readiness()` returned
   the four names -- those were statements about four unbuilt pieces, all four now
   built, so the pin flips to the earned `()` plus `require_ready() is None`.
2. `test_actual_adapter_admits_only_after_durable_birth_and_survives_restart`: same
   pinned tuple at the head of the scenario -- the names are now false, the readiness
   branch is now `()`; the durable-birth/restart body of the test is untouched and
   keeps its pins.
3. `test_final_retention_is_refused_across_same_brain_rebind` (DESIGN-E2b 6.5): the
   old pins expected the UNRECORDED refusal, which piece 4 deletes by design -- the
   test now pins the consuming first read and the record-backed refusals instead.
4. `test_final_retention_is_refused_in_a_fresh_process` (DESIGN-E2b 6.5): the old child
   pinned two UNRECORDED refusals from a clean lake; the task's required result is a
   SECOND read refused by the durable record in a fresh process, so the parent now
   consumes first and the child's pin tightens to the CONSUMED message.
5. `test_retention_consumer_restores_complete_state_and_forbids_early_or_repeat_final`
   (metered tail only -- NOT among section 7's line numbers, but required by the
   RESULT clause "test_g9_growth_adapter ... pass"): the tail pinned the old
   unconditional unreadiness (a frozen-meter read raising UNRECORDED with the lake
   silent), which is exactly the behaviour piece 4 replaces -- the tail now pins the
   consuming discipline (final pairs once, old actor byte-equal, the lake changed by
   the row, the repeat refused). The test's select-read half, its planted-failure
   rollback pin and its early-final `SelectionLeak` pin are unchanged.
   The phase-1 docstring of test_canonical_adapter_ready.py carries a dated note for
   the same reason (section 7 item 4 named this file's changes; its stale one-shot-debt
   sentence would otherwise contradict the replaced control).

## D.5 Open questions

1. Should the dated A2 amendment ALSO be appended to the frozen
   `specs/022-unified-brain-arc/evidence/g3-growth-loop.md` itself? The task's
   DO-NOT clause allows "the dated A2 amendment" as the one exception, but the task's
   operative sentence names DESIGN-E2b.md as its home, so only 6.8 was written; the
   integrator can port the same paragraph to the spec's amendment log if the panel
   prefers the frozen text to carry it.
2. The `retention_final` kind is a new kind on the one lake's `_T_GOAL` class. The
   existing folds pass it through untouched (GoalStore's unknown-kind passthrough, the
   Ledger's `events()`); the R2 boot's strict scanner reads only `_T_EPISODE`
   learner-event records, so the row cannot trip `scan_learner_events`
   (strict) -- argued from the reader's code plus the fact that test lakes already
   carry `unit`/`problem` rows across restarts without refusals. If a lake-tag
   census/ratchet (`p4c_ratchet`, `red_reachability`, `doc_command_guard`,
   `policy_manifest`) wants the kind registered anywhere, that is a build-commit
   follow-up this lane cannot run.
3. The consumption lookup replays the lake fold per metered read (GoalStore
   construction per call, the same fixture-scale cost the g9 tests already pay per
   `Ledger(...)`) -- acceptable at today's sizes, worth a cached view if the daemon
   ever judges on a live lake (note D-545's row is IMMORTAL-retention by riding
   `_T_GOAL` 0x0B).
4. The crash window is now the one D-545 accepts: a crash between the row and the read
   SPENDS the judgment unread. No reconciler for a spent-but-unread judgment is owed
   here (it is not a state-loss: the winner's verdict is simply never read twice);
   disclosed as the accepted trade, not a gap left silent.
5. `growth_loop.py` is 1202 lines after this phase (1181 at E2c head), still over the
   lane's 800-line rule (pre-existing breach, disclosed in every earlier phase; the
   adapter's methods must live on `CanonicalGrowthAdapter` because the protected tests
   import it from `growth_loop`). `joint_mask_search.py` stays under 800.

## D.6 What I could not do

- Run anything: no shell exists in this lane; pytest, ruff (E/F/I/UP/B and format) and
  the tools/gates battery are the orchestrator's. Every "expected green" above is a
  reading of the code against the tests' exact lines -- most importantly the metered
  reads' end-to-end behaviour (BinLog append visibility inside the same process, the
  ii.twin future-split probe pairs coming back non-empty) is argued, not executed.
- A full-tree text search for remaining pins of the four-name tuple or of
  `G9_RETENTION_FINAL_UNRECORDED`: no Grep tool exists in this session. The sweep was
  by READING: growth_loop.py, joint_mask_search.py, learner_events.py (the restart
  boot path -- the new row cannot trip the strict R2 scan because it is a `_T_GOAL`
  record, like the birth rows already in these lakes), home.py's writer/guard faces,
  brain.py's g9 lake reach, and the full g9/growth-loop/canonical-ready/first-budget/
  e2-pieces/joint-mask/retention-sets test suites, plus the two restart-named suites
  (both are percept-grower tests, not canonical-adapter tests). An unlocated pin
  elsewhere remains possible.
- Machine-check style: every edited/added line was kept under 100 columns, double
  quotes, one-line function docstrings where a docstring was touched, but no linter
  ran.
- Verify the %-of-affirmation claims about the remaining gates (`p4c_ratchet`,
  `red_reachability --assert`, `dependency_ledger`, `p5b_gate`, `sample_size_gate`,
  `doc_command_guard`): none ran on these edits.


# Phase E2e: REVIEW FIXES ON E2d (both reviewers AGREE WITH CONDITIONS)

Scope as tasked: fix exactly the two items. On base fe3e17f2 (the E2d head) the
once-only final read was CHECK-THEN-WRITE on `lake.events()` OUTSIDE any lock
(growth_loop.py's meter branch, ~868-884 at E2d head); and DESIGN-E2b.md section 7
item 3 did not list the retention-consumer metered-tail amendment E2d had made
(tests/test_g9_growth_adapter.py:233-243). The five brainstem files and the tracked
REPORT.md were not touched; `test_g9_growth_adapter.py` itself was NOT amended this
phase; no new dependency, no git, no network. Nothing in this lane was executed --
no shell exists here; the orchestrator runs pytest between rounds and I claim NO
test outcome.

## E2e.1 What changed, file by file

1. `tests/test_fcc_e2b_pieces.py` -- ONE new test appended (the RED, written before
   the fix per the lane rule):
   `test_two_concurrent_metered_reads_under_one_key_consume_exactly_once`. Two
   threads released by a barrier race the metered read on ONE key
   ("ii.twin", (True,)): reader 1 the bound adapter, reader 2 a REBOUND adapter with
   a FRESH frozen Meter (the rebound red 4 already uses), so the two readers share no
   in-memory `RetentionSets` and only the durable record can serialize them. The
   window between each reader's absent-check and its write-ahead append is widened
   by fault injection: `BinLog.append` is wrapped with a 0.3 s sleep (class-level,
   inside a `monkeypatch.context()` exited well before the brain tears down); the REAL
   durable append still runs through the wrapper. Serial-thread joins carry a
   180 s timeout and assert thread liveness.
2. `src/snn_data_lake/growth/growth_loop.py` -- `read_retention` restructured
   (review fix 1): the meter branch's absent-check (the lazy lake fold), the
   `G9_RETENTION_FINAL_CONSUMED` refusal and the write-ahead `record_event` ALL moved
   INSIDE the existing `with binding["owner"]._r2_lock:` block, before the read, so
   check-then-write-then-read is one critical section. The lock found is the engine's
   own R2 lock -- the one that already guards g9 lake appends: `_g9_apply_source`
   (engine/brain.py:5612+) holds it across its lake folds (`_g9_reconcile`,
   `_g9_birth_records`) and its common-writer append (`_append_learner_event`);
   `bind_engine` and the retention read body already held it. The Meter type/frozen
   `SelectionLeak` guard stays first and OUTSIDE the lock (before any lake access,
   exactly red 4's control); the select path (`meter=None`) is byte-identical to
   E2d; the refusal message and the D-545 write-ahead order are unchanged. A dated
   E2e comment paragraph was added naming the critical section and the process
   boundary. File is 1215 lines (1206 at E2d head) -- still over the lane's 800-line
   rule, the same pre-existing breach disclosed in every earlier phase.
3. `DESIGN-E2b.md` -- (a) NEW section 6.9, the dated disclosure the task ordered for
   the cross-process case: the lake append path has NO cross-process exclusion (no
   lock exists; GoalStore is statedly SINGLE-WRITER as a caller precondition,
   learning_progress.py's class docstring; the only lock under an append is
   BinLog.append's IN-PROCESS threading.RLock, substrate/binlog.py; the append is ONE
   fsync'd write so a second process cannot TEAR a frame but can pass its own
   absent-check and append its own row). "Never yields two" therefore holds for
   serialized calls, crashes and in-process threads; NOT for two processes writing
   one lake at once; closing it is an owner decision, not a lane edit. (b) Section 7
   item 3 now LISTS the retention-consumer metered-tail amendment
   (`tests/test_g9_growth_adapter.py:233-243`) with its one-line reason: the old pin
   expected the piece-4 unconditional unreadiness, which the durable consumption
   path replaces by design. The test itself was NOT touched.
4. `LANE-REPORT.md` -- this section. The tracked `REPORT.md` was not touched.

## E2e.2 The exact pytest commands

The E2 file with the new red (expected GREEN now, a reading of the code, never a claim):

```
pytest --no-cov -p no:cacheprovider tests/test_fcc_e2b_pieces.py -q
```

The protected suites that must stay green and unchanged (item: "KEEP every E2 test,
test_g9_growth_adapter, test_g9_first_budget and test_growth_loop green"):

```
pytest --no-cov -p no:cacheprovider tests/test_fcc_e2_require_ready.py tests/test_canonical_adapter_ready.py tests/test_g9_growth_adapter.py tests/test_g9_first_budget.py tests/test_growth_loop.py -q
```

## E2e.3 What the new test proves, and why it is red on base for the right reason

- WHY RED ON BASE fe3e17f2: both readers enter the meter branch OUTSIDE any lock, both
  fold a lake that holds no `retention_final` row for the key, both pass the
  absent-check, both append a consumption row, and -- the decisive part -- the rebound
  reader's `RetentionSets` is FRESH, so base's in-memory once-guard cannot refuse it:
  BOTH readers return the untouched final pairs. The asserts `len(pairs) == 1` and the
  row count `len(rows) == 1` fail (base: 2 pairs, 2 rows). That is exactly the review's
  finding: "two concurrent metered reads under one key can both pass the absent-check
  and both consume". The 0.3 s fault-injection window makes the double-pass
  deterministic on ANY interpreter (free-threaded or GIL): reader 2's whole fold and
  check complete milliseconds inside reader 1's widened window.
- WHAT IT PROVES WHEN GREEN: after the fix, the two readers serialize on the owner's
  R2 lock; the first consumes (one row written ahead, pairs returned), the second is
  refused INSIDE the lock BY THE DURABLE RECORD with G9_RETENTION_FINAL_CONSUMED --
  the exact task-required outcome ("exactly one gets pairs, the other is refused with
  G9_RETENTION_FINAL_CONSUMED"). The symmetric result/error bookkeeping means WHICH
  reader wins is schedule-dependent and irrelevant to the pin.
- CONTROLS (not the method itself): the old task's actor is byte-equal after the race
  (both readers' snapshot/restore discipline survived the concurrency); and the
  serialization is PER KEY, not a metered denial -- a third fresh meter frozen to a
  DIFFERENT winner on a fresh rebound adapter still consumes once under its own key
  and is then refused by its own row. The select path's availability keeps its pin in
  red 4 (`rebound.read_retention("ii.twin")`), untouched by this phase.
- WHAT IT DOES NOT SHOW: the production race's timing distribution (the widened window
  exists at microsecond width in production; the un-widened interleaving is not
  measured); the cross-process case (disclosed in DESIGN-E2b.md 6.9, not
  tested -- deliberately, since two processes cannot be scheduled by one in-process
  lock and the honest statement is a limit, not a green); and that the loser is any
  particular adapter (the winner is whichever thread the lock grants first).

## E2e.4 Open questions

1. `_r2_lock`'s DEFINITION site in engine/brain.py was not located (7092 lines, no Grep
   tool in this lane); the lock is validated BY USE: `_g9_apply_source` holds it
   around its folds and its common-writer lake append, `bind_engine` and the
   retention read body hold it, and `SolvedMaskProblem.evaluate` re-enters it through
   `retention_feasible` -> `read_retention` (select) on the same thread -- the lock
   is therefore re-entrant in the running build (E2d's green evaluate proves it), so
   moving the metered legs inside it cannot self-deadlock. If the panel wants the
   cite, it is one `git grep _r2_lock` away.
2. The fault-injection widener patches the BinLog CLASS for the race's duration only
   (exited before teardown, so `brain.close()` writes are never slowed). It is a
   determinism tool, not part of the mechanism; a panel that prefers a
   scheduling-only red can delete the `monkeypatch.context()` block, at the cost of a
   scheduler-dependent reproduction on GIL builds (near-certain on the project's
   free-threaded runtime, incidental on a GIL build).
3. The cross-process gap (6.9) is an owner decision: a cross-process lock or
   single-writer arbitration over the lake append. Nothing here invents one (P2/P8:
   a new mechanism under a frozen pre-registration is not a lane edit); today the
   GoalStore single-writer precondition is the operational guard.
4. Row-count semantics: consumption rows ride the GoalStore `_T_GOAL` pass-through
   with `dedup=False`, so base genuinely writes TWO rows for the double-consume; if a
   future change dedupes the kind, the test's row-count assert stays (one row) but its
   base-discrimination would move entirely to the pairs/error asserts named in E2e.3.

## E2e.5 What I could not do

- Run anything: no shell exists in this lane (the session's shell tool is denied by
  the approval policy); pytest, ruff (E/F/I/UP/B and format) and the tools/gates
  battery are the orchestrator's. Every expected outcome above is a reading of the
  code against the tests' exact lines -- most importantly the two-thread interleave
  (both readers inside the widened window on base; serialized lock order after the
  fix) is argued from the code paths, not executed.
- Machine-check style: every edited/added line was kept under 100 columns, double
  quotes, one-line function docstrings, but no linter ran.
- Grep/Glob: no such tool is in this session's set; the evidence sweep was by READING
  (growth_loop.py's meter branch end to end, joint_mask_search.py's RetentionSets /
  Meter / evaluate / judge, engine/brain.py's `_g9_apply_source` R2 discipline,
  substrate/binlog.py's append/replay locking, learning_progress.py's GoalStore
  docstring, DESIGN-E2b.md, the E2b/g9 test files). An unlocated pin of the old
  unlocked shape elsewhere remains possible.
- Verify at runtime that `home._log`'s cache shares one BinLog across the two racing
  Ledgers in-process (read from home.py's and binlog.py's docstrings: "instances are
  shared across threads", "home._log's cache makes [views] SHARE a BinLog"); the red
  does not depend on either caching polarity, only on the widened window and the
  rebound's fresh RetentionSets.
- Locate `_r2_lock`'s definition line in engine/brain.py (see E2e.4.1).


# Round 2 (E2e)

The orchestrator's round-2 run: the two-thread test and the protected suites pass, but
`tests/test_canonical_adapter_ready.py::test_a_bound_adapter_refuses_a_final_read_the_durable_
record_marks_consumed` now fails with `AttributeError: 'types.SimpleNamespace' object has
no attribute '_r2_lock'` at growth_loop.py:874 -- the E2e critical section's lock. Fixed
with the FIRST of the two offered options, a TEST-FIXTURE change; the production lock
acquisition is untouched. The five brainstem files, the tracked REPORT.md and every
other test are untouched; no git, no network, no new dependency; nothing was executed
(no shell exists in this lane; the orchestrator runs pytest).

## R2.1 What changed, file by file

1. `tests/test_canonical_adapter_ready.py` (fixture only) -- the `_bound_adapter()`
   fake owner's `types.SimpleNamespace` now carries `_r2_lock=threading.RLock()`
   (with a comment naming the contract), and `import threading` joins the stdlib
   import block (alphabetical: copy/hashlib/json/threading/types). The test bodies --
   including `test_a_bound_adapter_refuses_a_final_read_the_durable_record_marks_
   consumed` itself -- are unchanged.
2. `LANE-REPORT.md` -- this section.

## R2.2 Which option, and why

The fixture change, NOT a production clear-error path, because `binding["owner"]._r2_lock`
is part of the OWNER CONTRACT a bound adapter already requires everywhere, not an
optional state:

- `bind_engine` (growth_loop.py:784) takes `with owner._r2_lock:` while INSTALLING the
  binding -- an owner without the lock cannot finish binding, so no real bound owner is
  ever lock-less; `admit` (growth_loop.py:1053) and `attempt` (growth_loop.py:1102) hold
  it too. E2e only extended the same assumption from the read body to the metered
  critical section; the fake owner was simply incomplete relative to it.
- The lock is re-entrant in production (`self._r2_lock = threading.RLock()`,
  engine/brain.py:5756 -- this resolves open question E2e.4.1, located this round by a
  chunked read of brain.py), and the bound paths nest it (`SolvedMaskProblem.evaluate`
  re-enters through the select read); the fake therefore gets `threading.RLock()`, not a
  plain `Lock`, mirroring the class it fakes. A plain `Lock` could deadlock a future
  nested call even though the one amended test only raises inside the section.
- A production `raise LedgerError` naming the missing lock would add a branch for a
  state that cannot occur for a bound adapter (see first bullet), and a silent no-lock
  fallback is forbidden outright; between ornamenting an impossible branch and
  completing the fixture, the fixture is the minimal diff.

## R2.3 The exact pytest command

```
pytest --no-cov -p no:cacheprovider tests/test_canonical_adapter_ready.py -q
```

plus the round-1 halves, all expected green (readings, not claims):

```
pytest --no-cov -p no:cacheprovider tests/test_fcc_e2b_pieces.py tests/test_fcc_e2_require_ready.py tests/test_g9_growth_adapter.py tests/test_g9_first_budget.py tests/test_growth_loop.py -q
```

## R2.4 What the fixture change proves, and what it does NOT

- The amended test now exercises the E2e critical section exactly as it exercised the
  E2d unlocked branch: monkeypatched lake, planted `retention_final` row, frozen Meter,
  refusal with G9_RETENTION_FINAL_CONSUMED raised INSIDE the held lock. The lock being
  a REAL re-entrant lock means the test path still proves the section can be entered
  and exited, not merely that the attribute exists.
- It does NOT prove the two-thread race outcome (that is
  `test_two_concurrent_metered_reads_under_one_key_consume_exactly_once`'s pin), and it
  does NOT use a real Brain owner (the phase-1 fixture limitation stands: what it does
  not show is that `bind_engine` produces such an owner on a live Brain).
- Could not run anything, as ever: the lock's sufficiency on this test is a reading of
  growth_loop.py:869-940 against the test's exact lines; the orchestrator's round-3 run
  is the verification.


# Phase E2f (round 3: the live-home defect + the two reviewers' R2-lock owner-scope reword)

The lane ordered two changes. **Change 1 (the live-home fix) was STOPPED under the
lane's own escape clause**: after reading the mandated writer family, the engine's
live-lake writer cannot carry the D-545 `retention_final` row kind, and the only route
that can carry it is the second goal-stream writer P2 forbids. No src behaviour change,
no red test landed (the ready red is below). **Change 2 landed in full** (docs and
comments only, zero behaviour): the owner-scope rewording of the R2-lock comment and
of DESIGN-E2b.md 6.9, plus the new dated section 6.10 recording the E2f disposition.

## E2f.1 Commit material split

- Change 1 (commit 1 material): **nothing landed.** The STOP clause ("change no src")
  fired; the red that would redden on 25de1934 is fully specified in E2f.5/E2f.6 and is
  ready to land with the owner's routing decision (DESIGN-E2b.md 6.10 lists the two
  routings). Landing it now would add a permanently red test to the battery.
- Change 2 (commit 2 material, landed): `src/snn_data_lake/growth/growth_loop.py`
  (comment block only), `DESIGN-E2b.md` (6.9 reword + new 6.10), `LANE-REPORT.md`
  (this section). No test file, no src behaviour, no fixture edit.

## E2f.2 What changed, file by file

1. `src/snn_data_lake/growth/growth_loop.py` -- the comment block immediately above
   `with binding["owner"]._r2_lock:` in `read_retention`. The sentence "The lock
   serializes THIS process only: two processes writing one lake at once remain a
   disclosed limit (DESIGN-E2b.md 6.9)." is replaced by the owner-scope wording both
   reviewers mandated: the lock is PER OWNER INSTANCE (Brain sets `threading.RLock`,
   engine/brain.py), not per process; it serializes readers bound to THIS owner; the
   residual is TWO WRITERS OF ONE LAKE -- two processes, or two Brains in one process
   (POLICIES P4; GoalStore's single-writer precondition, growth/learning_progress.py).
   Every line below the comment (the meter branch itself) is byte-identical; nothing
   under the five brainstem files, under home.py, `_refuse_path`, or `Ledger.__init__`.
   NOTE: this file was 1215 lines on base and is now 1219 -- the lane's 800-line cap
   is unreachable for a file this lane ITSELF orders a comment edit into; the net add
   is 4 comment lines.
2. `DESIGN-E2b.md` section 6.9 -- three rewords: (a) the opening paragraph now states
   the lock is PER OWNER INSTANCE (engine/brain.py:5756), serializes readers bound to
   THIS owner, and that the two-thread pin covers only the same-owner half; (b) the
   BinLog bullet's parenthetical claiming the shared BinLog lock "makes the R2 lock
   sufficient in-process" is DELETED and replaced with the correction (it serializes a
   single append, NOT a fold-check-append triad, so a second Brain in one process can
   interleave); (c) the closing paragraph's residual is now "TWO WRITERS OF ONE LAKE --
   two processes, or two Brains in one process", with GoalStore's SINGLE-WRITER
   precondition (growth/learning_progress.py) cited as the stated guard for BOTH cases.
3. `DESIGN-E2b.md` new dated section 6.10 "E2f" -- the live-home defect, the mandated
   routing, the measured refusal, the STOP disposition, and what the not-yet-landed test
   does NOT show (it declares a temp home live; it never runs on the real daemon home).
4. `LANE-REPORT.md` -- this section. The tracked `REPORT.md` is untouched (the lane
   rules' "say in REPORT.md" is honoured here, in the worktree's untracked report, per
   the closing instruction).

## E2f.3 The exact pytest command

Change 2 is comments/markdown only; nothing can change behaviour, and no new test
lands. The battery that must confirm it:

```
pytest --no-cov -p no:cacheprovider tests/test_fcc_e2b_pieces.py tests/test_g9_growth_adapter.py tests/test_g9_first_budget.py tests/test_growth_loop.py tests/test_canonical_adapter_ready.py -q
python -m ruff check .
python -m ruff format --check src tests tools
```

The command for the red the day the owner routes the writer (the file is specified in
E2f.6; `tests/test_fcc_e2b_pieces.py` is 486 lines, so appending there also fits the
lane's 800-line cap):

```
pytest --no-cov -p no:cacheprovider tests/test_fcc_e2b_pieces.py::test_the_metered_final_read_consumes_once_when_its_own_home_is_declared_live -q
```

## E2f.4 Why the red is red on 25de1934 (the right reason)

The defect chain, read line by line on base: `read_retention(problem_id, meter=meter)`
enters the critical section (`growth_loop.py:874`), reaches `lake = Ledger(
knowledge_path(), BudgetValues(52, None))` (the meter branch), `Ledger.__init__` calls
`_refuse_path`, and `_refuse_path` ALWAYS calls
`substrate.home.assert_not_live_home` -- resolved strictly, against
`assert_not_live_home`'s live-home default `_default_live_home()`. The test makes the
guard's OWN live-home source name the throwaway home (monkeypatch of
`home._default_live_home` -- the exact input the growth_loop self-check itself patches
for its decoy-live red), disarms the pytest/`SNDL_LIVE_HOME_GUARD` tripwire for the
metered call so `home()` behaves as the unarmed daemon does (on the daemon, `home()`
is its own live home and does not refuse it), and asserts the precondition
(`assert_not_live_home(<temp home>)` raising `LiveHomeRefused`) so it cannot pass
vacuously. On base the metered read then raises `LiveHomeRefused` (contained/equal
before the absent-check, the write-ahead row and the read): the once-only durable read
works only in throwaway homes -- the reviewer's confirmed BLOCKER. It never touches the
real `~/.snn_data_lake`.

## E2f.5 Why the mandated writer cannot carry the row (the STOP clause; functions read)

Per the lane: "If the existing live-lake writer cannot carry this row kind or cannot be
folded for the absent-check, STOP, change no src, and say exactly why." It cannot.
The functions, read end to end:

- `Brain._append_learner_event(kind, slots)` (engine/brain.py:5964) is the writer the
  lane names (used inside `_r2_lock` by `_g9_apply_source` for pose events). It
  refuses any kind not in `KIND_SPECS` (substrate/learner_events.py has no
  `retention_final` spec), requires `set(slots) ==` the spec's slots, and requires
  EVERY value to be `str` (`any(type(v) is not str for v in event.values())` ->
  ValueError). The D-545 row is `{kind: retention_final, problem_id, winner, consumed:
  true}` with winner the frozen Meter's TUPLE and consumed a BOOL; it cannot ride in
  the mandated shape.
- Any new episode-stream kind would be bound into R2 restart:
  `SpikingInteractionLearner.hydrate` (readout/interaction_learning.py:829) raises
  `ValueError("R2 unbound effect: <kind>")` for every kind outside
  teach/turn/sleep/sleep_bout/sleep/posed_problem/percept, so a Brain restart in a home
  holding such a row would close the R2 latch until a SECOND src file
  (interaction_learning.py) grew a new hydrate branch -- a new mechanism, not a reuse.
- `home.LEARNER_EVENT_KINDS` (substrate/home.py:1499) is a frozenset this lane may not
  edit (home.py is off-limits), and `is_autobiographical_episode` classifies every kind
  outside it as AUTOBIOGRAPHICAL; a retention row in the episode stream would pollute
  the daemon's autobiographical replay, uncorrectably inside this lane's boundaries.
- The two green pins bind the row to the OTHER stream. The E2e two-thread pin reads the
  consumption row back through `Ledger(...).events()` (a GoalStore `_T_GOAL`
  pass-through fold, `tuple(row.get("winner") or ()) == (True,)`, exactly one row),
  and the canonical-adapter control plants the row via `Ledger.record_event` and
  re-reads it via a fresh `Ledger`. Both stay green only if the row remains a `_T_GOAL`
  pass-through event row -- the record kind D-545 itself pinned ("following the writer
  the G6 `sleep_*` kinds already use: GoalStore `_T_GOAL` pass-through event rows").
- No engine writer exists for that stream. `Brain._g9_birth_records` (brain.py:5475)
  READS `GoalStore(knowledge_path()).events()` -- the engine's g9 lake fold, which runs
  no live-home guard and is the model for the absent-check -- but nothing in engine/
  appends `_T_GOAL` rows. `_g9_reconcile`'s `Ledger(knowledge_path(), ...)` (brain.py)
  is the guard-refused one. The only sanctioned entry for another owner's rows is
  `Ledger.record_event` (growth_loop.py: "one writer per lake (P2), no private call and
  no second GoalStore"), whose constructor is exactly what raises. Writing
  `GoalStore(knowledge_path()).append_event(...)` directly from the meter branch would
  mint the second goal-stream writer that P2 and that entry's own docstring forbid.

Honest disclosure that goes WITH the blocker: the metered read is not even the FIRST
live-home refusal a daemonic adapter path meets -- `Brain._g9_apply_source` calls
`require_isolated_home()` (engine/brain.py:5620) at every pose append, and that refuses
an unset or live-home `NORD_HOME` before any retention leg. The reviewer's defect is
real at its call site; the routing decision that fixes it must answer the earlier
refusals too, which is exactly an owner decision.

## E2f.6 The ready-to-land red (code, NOT landed)

```python
# The lane's first-choice home is tests/test_fcc_e2b_pieces.py (486 lines there,
# ~55 more stays under the 800-line cap); a separate tests/test_fcc_e2f_live_home.py
# is equally valid -- duplicate _owner/_bind/_batch there if so.


def test_the_metered_final_read_consumes_once_when_its_own_home_is_declared_live(monkeypatch):
    """E2f red on base 25de1934: the guard refuses the meter branch's own lake writer."""
    from snn_data_lake.growth.growth_loop import LedgerError
    from snn_data_lake.growth.learning_progress import GoalStore
    from snn_data_lake.instruments.joint_mask_search import Meter
    from snn_data_lake.substrate import home
    from snn_data_lake.substrate.home import LiveHomeRefused

    with _owner() as (brain, private):
        _bind(brain, "ii.twin")
        adapter = _bind(brain)
        meter = Meter(object())
        meter.freeze((True,))
        # make the guard's OWN live-home source name the throwaway home: the shared
        # guard now refuses THIS home exactly as it refuses the daemon's real one
        monkeypatch.setattr(home, "_default_live_home", lambda: private)
        # the unarmed daemon condition: home() is its own live home and serves it
        monkeypatch.delenv("PYTEST_CURRENT_TEST", raising=False)
        monkeypatch.delenv("SNDL_LIVE_HOME_GUARD", raising=False)
        # the precondition, asserted, so the test cannot pass vacuously
        with pytest.raises(LiveHomeRefused):
            home.assert_not_live_home(str(private))
        assert home.home() == private
        # RED on 25de1934: LiveHomeRefused out of the meter branch, BEFORE the
        # absent-check, the write-ahead row and the read (growth_loop.py:875-883 ->
        # _refuse_path -> assert_not_live_home)
        first = adapter.read_retention("ii.twin", meter=meter)
        assert first
        # control, not the method itself: a FRESH from-disk fold (cache cleared, per
        # learning_progress's own process-boundary red) holds EXACTLY ONE durable row
        home._LOG_CACHE.clear()
        rows = [
            r
            for r in GoalStore(home.knowledge_path()).events()
            if r.get("kind") == "retention_final"
            and r.get("problem_id") == "ii.twin"
            and tuple(r.get("winner") or ()) == (True,)
            and r.get("consumed") is True
        ]
        assert len(rows) == 1
        # a later read under the same key is refused BY THE RECORD, by a fresh meter
        fresh = Meter(object())
        fresh.freeze((True,))
        with pytest.raises(LedgerError, match="G9_RETENTION_FINAL_CONSUMED"):
            adapter.read_retention("ii.twin", meter=fresh)
```

What it proves the day it lands: the metered read, its absent-check and its write-ahead
row work when the adapter's own home IS the guard's live home (the daemon's standing
condition), the row is durable in the one lake before the read, and the second read is
refused by the record, not memory. What it does NOT show: that the row's writer is the
engine's (that is the routing the owner must choose, E2f.5); that the metered read is
reachable on the daemon today (the `require_isolated_home()` gate in
`_g9_apply_source` refuses earlier); and anything about the real `~/.snn_data_lake`,
which it never touches.

## E2f.7 Open questions

1. The routing decision (owner): (a) a sanctioned live-home entry for `_T_GOAL` owner
   rows -- the absent-check folding exactly as `Brain._g9_birth_records` does, the one
   writer behind the owner's R2 lock -- or (b) the full episode-kind retrofit
   (learner_events.py + interaction_learning.py + a home.py classification this lane
   could not edit), with the two green pins amended to match. DESIGN-E2b.md 6.10
   records the fork; E2f.5 lists why (b) is invasive on this tree's invariants.
2. Whether `require_isolated_home()` inside `_g9_apply_source` should ever admit the
   daemon home (it refuses earlier than the metered leg); the reviewers' BLOCKER is
   only reachable on the daemon if some owner decision opens that gate too.
3. Whether the two-Brains-in-one-process residual needs its own pin (6.9 now
   discloses it; the two-thread pin covers only the same-owner half).

## E2f.8 What I could not do

- Land the fix: the mandated routing cannot carry the mandated row (E2f.5); the lane's
  STOP clause fired. No src behaviour changed.
- Land the red: it would fail on base BY DESIGN and cannot go green under the mandated
  routing; committing it would break the battery. It is fully specified instead.
- Run anything: no shell exists in this lane (the session's shell tool is denied by the
  approval policy); pytest/ruff and the gates battery are the orchestrator's. Every
  outcome above is a reading of the code.
- Keep growth_loop.py under 800 lines: it was 1215 lines on base and the lane itself
  orders a comment edit into it (item 4); net add 4 comment lines.
- Verify the E2f test's runtime behaviour (it is unverified guessing until the
  routing lands; e.g. `home.home() == private` assumes the unarmed `home()` path serves
  a `NORD_HOME` that IS the live home, which is exactly what the daemon does nightly).
- Use a real Grep: no Grep/Glob tool is in this session's kit. The code evidence was
  gathered by READING the files (growth_loop.py's meter branch end to end, brain.py's
  g9/R2 region: `_g9_apply_source`, `_append_learner_event`, `_g9_birth_records`,
  `_g9_reconcile`, `_r2_boot`, `hydrate`, learner_events.py's KIND_SPECS and
  `scan_learner_events`, interaction_learning.py's hydrate, home.py's guard family,
  learning_progress.py's GoalStore, joint_mask_search.py's Meter/RetentionSets, the
  E2b/g9 test files, DESIGN-E2b.md), with the bulk searches done through this
  session's sandbox file-reader (pure file reads, no shell, no git, no network).


# Phase E2g: DOC-ONLY REWORD OF DESIGN-E2b.md 6.10 (both reviewers' final-round FC2
condition; the withdrawn live-home BLOCKER)

Doc-only round, per the lane: DESIGN-E2b.md section 6.10 (the dated "E2f" section)
is reworded; NOTHING else -- no src file, no test file, no other section of the
design doc, no tracked REPORT.md, no git, no network, no new dependency. The three
engine gates were READ (not quoted from the brief) before writing: `Brain._g9_birth_
records`, `Brain._g9_reconcile`, `Brain._g9_apply_source` in src/snn_data_lake/engine/
brain.py, plus growth_loop.py's ISOLATION (2.12a) docstring line, `_refuse_path`,
`Ledger.__init__` and `read_retention`'s meter branch. Nothing was executed (no shell
exists in this lane; the orchestrator runs every test between rounds); a doc-only edit
has no test surface.

## E2g.1 Which lines of 6.10 changed (pre-round line numbers; the section was 516-581)

1. Line 516 (the heading): "the live-home defect" is retracted from the title; the
   section is now "the G9 isolated-home scope, ...", marked "E2g reword, final-round
   FC2" and kept a single markdown line.
2. Lines 518-527 (the old "THE DEFECT" paragraph): REPLACED by four blocks:
   (a) THE SCOPE, STATED FIRST -- the FC BLOCKER withdrawn for this branch, and the
   three gates named by symbol only, each read on this tree:
   `Brain._g9_birth_records` (calls `require_isolated_home()` before
   `GoalStore(knowledge_path()).events()`), `Brain._g9_reconcile` (calls
   `require_isolated_home()`, then builds `Ledger(knowledge_path(),
   BudgetValues(52, None))` -- the same call the metered read uses, with its
   empty-population early return disclosed), `Brain._g9_apply_source` (calls
   `require_isolated_home()` inside `self._r2_lock` before any fold or append);
   (b) the THEREFORE paragraph -- the metered read's live-home refusal is the
   EXISTING isolated-home scope of the whole G9 path (the ISOLATION (2.12a) rule and
   `_refuse_path`), NOT a restriction E2d or E2e introduced; on the daemon the metered
   branch is unreachable before its own Ledger because `_g9_apply_source` refuses
   first; both reviewers withdrew the FC BLOCKER on that reading (final round FC2,
   2026-11-17), and the old "THE DEFECT" framing is retracted;
   (c) THE STANDING FACT, REFRAMED -- the old paragraph's facts kept (Ledger ->
   `_refuse_path` -> `assert_not_live_home`; LiveHomeRefused before the absent-check,
   the write-ahead row and the read; every existing test uses a throwaway home), now
   stated as the same refusal every G9 lake touch raises on a live home, not a defect
   of this branch;
   (d) SCOPE STATED -- E2 (require_ready, retention_final, the once-only read) is
   offered under the isolated-home scope G9 has on main; opening the live home is an
   OPEN OWNER DECISION and its own engine row, not part of E2; the routing material
   below is what a future live-home routing would have to solve.
3. Lines 529-567 (THE MANDATED ROUTING and its five bullets): kept as they stood,
   save the FIFTH bullet (old lines 560-567), which was CORRECTED: it claimed
   `Brain._g9_birth_records` "runs no live-home guard, which is why it works on the
   daemon"; the function as read calls `require_isolated_home()` before its fold, so
   the bullet now cites it as the model for the absent-check's read shape behind the
   same isolated-home gate ("live-home-guarded one" replaces "guard-refused one" for
   `Ledger.record_event`'s constructor). The four STOP measurements are unchanged.
4. Lines 569-581 (DISPOSITION): reworded only where it framed the not-landed red as
   "for this defect". Every fact kept: no src change, no red landed, a permanently
   red test would break the battery, the TEMP-home declaration through the guard's
   own input, the never-touched `~/.snn_data_lake`, the anti-vacuous precondition, the
   (a)/(b) routing fork, no choice made. One not-shown statement ADDED: the
   not-landed test does NOT show the metered read is reachable on the daemon today
   (`_g9_apply_source` refuses first). New closing clause: E2 stands offered under
   the isolated-home scope above. Post-round the section is lines 516-620 of
   DESIGN-E2b.md (file 660 lines).

## E2g.2 What this round does NOT show or do

- NOT verified against origin/main f93f94f9 by diff (no git in this lane): the three
  gates were read on THIS worktree (head ba9c5be7); the reviewers' reading of main is
  the authority for the f93f94f9 claim, and the worktree's engine file is consistent
  with it.
- No test written or changed, so no red is owed this round: the mechanism set is
  unchanged; a doc reword has no reachable input of its own.
- No markdown linter ran (plain ASCII, headings kept single-line, body wrap matched
  the file's existing ~78-column style).



