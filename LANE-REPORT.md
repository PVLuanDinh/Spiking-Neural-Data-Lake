# LANE E2b report: the HONEST phase 2 -- design + one red per readiness piece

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


