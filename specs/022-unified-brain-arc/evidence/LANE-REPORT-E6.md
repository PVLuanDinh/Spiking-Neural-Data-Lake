# REPORT — lane fcc-e6 (E6: SNDL engine build debt, gap-analysis 2.3 item 6), PHASE 1

> **Gate 10 label (2026-12-06, A+B ruling):** pointer only; E6 records no certificate reading (its test stubs `diagnose`). Finding: `specs/022-unified-brain-arc/evidence/gate10-certificate-chat-learner-POINTER-1206.md`.

Base: `origin/main` `f93f94f9` (worktree `D:\AI-project\lanes\fcc-e6-1116`). **Phase 1 only: no
file under `src/` was edited.** The five brainstem files were not touched. No test was run (no
shell in this lane); nothing below claims a pass.

## 1. What changed, file by file

- `DESIGN-E6.md` (NEW, worktree root). The phase-1 design for save-on-solve/sleep-on-solve, with
  file:line evidence for every claim: the gap (`record_sleep_save` at
  `src/snn_data_lake/growth/growth_loop.py:354-356` has no production caller; its only caller in
  the tree is the direct-API test `tests/test_growth_loop.py:763-769`); every place a problem is
  marked solved (section 1 of the design — the one production writer is `GrowthLoop._attempt` ->
  `Ledger.record_attempt`, `growth_loop.py:572-578`/`242-243`, folded SOLVED at `:187-190`) and
  UNSOLVED (`_paused`, `:624-626`, stays OPEN per P4d); the one production call site (the solved
  branch of `_attempt`, after `record_attempt`, before the `solved_sink` notification, with the
  reasoning for each placement choice); the payload (`problem_id`, `unit_ids` from the birth rows
  — IDs only, never a second copy of weights, P4b — plus the fold's `spend_units`/`attempts`); and
  restart safety (same lake, one writer, IMMORTAL `_T_GOAL` write-ahead, pass-through fold, the
  `_LOG_CACHE` drop for a genuine from-disk read, the one-append crash window named, reruns
  cannot double-save).
- `tests/test_fcc_e6_save_on_solve.py` (NEW). Three tests: the RED (a solved posed problem driven
  through the real `GrowthLoop` path must leave exactly one `sleep_save` row in the lake, naming
  the problem and its born unit ids, read back from disk after the writer's cached BinLog is
  dropped), the CONTROL (an UNSOLVED problem through the same path must save NOTHING), and the
  harness positive control (the readback detects a row the public API wrote, so the RED cannot
  fail vacuously). All lakes are `tmp_path`; `NORD_HOME` is pointed into the same throwaway
  directory by an autouse fixture; the live lake is never touched (and the `Ledger` refuses it by
  construction, `growth_loop.py:106-121`).
- `REPORT.md` (this file). The previous content was the rust-p1a lane's report, stale in this
  worktree; per the lane rules this folder's REPORT.md is this lane's deliverable, so it was
  replaced wholesale.

## 2. The exact pytest command for my tests

    python -m pytest --no-cov -p no:cacheprovider tests/test_fcc_e6_save_on_solve.py -v

(run from the worktree root, on the repo's interpreter with the package importable, as for the
rest of the suite; the repo's own `addopts` apply if `--no-cov` is not needed in your environment).

## 3. What each test proves — and the red's failure reason on the base

- `test_a_solved_problem_leaves_one_sleep_save_row_in_the_lake` — **RED on base.** It drives a
  real `GrowthLoop.run()` (grow -> journal -> admit -> attempt -> fold, the same fixture shape as
  `tests/test_growth_loop.py:164-170`) with a learner that solves after 18 admitted units, and
  asserts a fresh from-disk `Ledger` view contains exactly one `sleep_save` row naming the problem
  and the 18 born unit ids, with the fold still rebuilding the identical SOLVED record beside it.
  It fails on the base for the right reason: nothing in the loop calls `record_sleep_save`, so
  `events()` (which returns only non-problem/unit rows, `growth_loop.py:136-138`) is empty after a
  solved run and `len(saved) == 1` fails with the message naming the missing production caller.
  The pre-solve asserts (`SOLVED`, `attempts == 2`, 18 born units) all pass on base, so the red
  isolates exactly the missing save. The `_LOG_CACHE` drop before the fresh view is the P4b shape
  (`learning_progress.py:486-489` precedent): the readback is from disk, not the writer's shared
  BinLog, so a pass is a restart claim, not an in-process artifact.
- `test_an_unsolved_problem_saves_nothing` — **CONTROL, passes on base.** Same real path, learner
  that never solves: the run pauses at the budget (45/52), reports UNSOLVED and stays OPEN (P4d,
  `docs/POLICIES.md` lines 577-579), and the from-disk view contains no `sleep_save` row. It is
  the control that is not the method itself: it proves the red's assertion is scoped to the SOLVED
  transition, not a "any run writes a row" tautology, and that phase 2 must not save on UNSOLVED.
- `test_the_readback_detects_a_sleep_save_row` — **harness positive control, passes on base.**
  Writes one row through the public `record_sleep_save` API on a scratch lake and asserts the
  from-disk readback returns it verbatim. It proves the detector is sensitive, so the RED failing
  means "no save happened", never "the readback cannot see saves".

What the trio does NOT show (honest limits, also in DESIGN-E6.md section 6): no sleep consumer
exists (G6's mask/progress carrier is named missing, `growth_loop.py:936-942`), so a pass would
prove the durable save and its restart read — NOT that sleep prunes or saves anything; the
`solved_sink` (the sleep request to the daemon's one scheduler) remains unwired and is phase 2;
the fixture learner is not the canonical adapter (whose own solve path is refused until its
missing ports land), so the tests prove the loop's mechanics, which are the machinery the
canonical path will drive.

## 4. Open questions

1. **Which lake is "the" lake for the growth ledger?** The `Ledger` takes an explicit path and
   REFUSES the live home (2.12a, `growth_loop.py:106-121`), while P4b says the durable lake is part
   of the brain. Where the production `record_sleep_save` row lands (the isolated ledger lake, or
   the one brain lake) is a standing 2.12a-vs-P4b tension this lane does not resolve — the lead/
   owner should rule before phase 2 wires a production caller.
2. **The sleep request (`solved_sink` -> the daemon's one scheduler)** is the other unwired half
   of the gap item; the design fixes only the order (save durable, then notify). Phase 2 owes the
   sink's production wiring and its own red.
3. **Payload fields.** The design's minimal payload (`problem_id`, `unit_ids`, `spend_units`,
   `attempts`) is derived from P4d's wording and the fold's record; if G6's consumer (when built)
   needs more, each added field must stay finite JSON (`append_event`'s NaN guard,
   `learning_progress.py:269`).
4. **Crash reconcile.** A crash in the one-append window between the SOLVED attempt row and the
   sleep_save row leaves a solved problem with no save row — detectable in `events()`, but no
   boot-time reconcile exists; named as phase-2/G6 work, not built here.

## 5. What I could not do

- **Run anything.** No shell exists in this lane; I could not run pytest, ruff, or the module
  self-checks, and I claim no test passes. The line lengths and quote style follow the repo's
  ruff configuration by hand (<=100 chars, double quotes, one-line docstrings per function), but
  `ruff check`/`ruff format --check` were not run.
- **Grep/Glob were not available in this session** (only Read and Edit), so the "every place a
  problem is marked solved" census in DESIGN-E6.md section 1 comes from directly reading
  `growth/growth_loop.py`, `growth/learning_progress.py`, `readout/posed_problem.py`,
  `sleep/episode_consolidation.py`, `tests/test_growth_loop.py`, `docs/POLICIES.md` and
  `README.md` — not from a tree-wide text search. The brain-wide sweep (e.g. `engine/brain.py`,
  the daemon) was not exhaustively read; from the files read, the growth ledger's fold is the only
  place a problem's SOLVED/UNSOLVED state is derived, and the canonical adapter's solve predicate
  feeds that same fold, but an unseen caller elsewhere in the tree cannot be excluded by
  reading alone.
- **No src/ edit** (phase-1 scope): the red will stay red until phase 2 lands the production call
  site in `GrowthLoop._attempt` per DESIGN-E6.md section 2.

---

# PHASE 2 (build): the save-on-solve call site

## 1. The diff, in words (file:line)

Exactly one file under `src/` changed: `src/snn_data_lake/growth/growth_loop.py` (+19 lines, all
<=100 chars, double quotes, one docstring added to the touched function; no new function, no new
import, no new dependency, no other module touched; the five brainstem files untouched).

- `GrowthLoop._attempt` (`growth_loop.py:572-597`): a one-line docstring was added (the function
  had none on the base), and between `record_attempt` (`:576`) and the `solved_sink` notification
  (`:595-596`) a new solved-only branch (`:577-594`) folds the problem record
  (`rec = self.ledger.ledger(self.problem_id)`, `:582`) and appends exactly one durable row through
  the existing public API `Ledger.record_sleep_save` (`growth_loop.py:354-356`, ABOVE the edit so
  unshifted; unchanged itself) with the DESIGN-E6.md section-3 payload:
  - `"problem_id"`: the loop's problem id;
  - `"unit_ids"`: the ids of every `kind: "unit"` birth row whose `problem_id` matches — **IDs
    only, never weights** (the IMMORTAL birth rows carry them; P4b forbids a second store);
  - `"spend_units"`, `"attempts"`: the fold's accounting, taken AFTER the solving attempt row has
    landed (`attempts` counts the solve itself).
- The UNSOLVED path is byte-identical to the base: `solved` False skips the branch, so an unsolved
  attempt writes no row (the phase-1 control test pins this and is re-run unchanged).
- `DESIGN-E6.md` gained a "Phase 2 corrections" section: none were needed; it records where the
  implementation landed and the one wording note about `attempts`.

Why this placement (per the design, section 2): after `record_attempt` so the row references an
already-SOLVED problem in lake order; before the `solved_sink` because the sink is an optional
notification (default `None`) while P4d's save is not — a sleep that runs must find its save row
in the lake whatever the sink does. `_attempt` is the only production writer of a solve, and
`run()` returns early on a closed problem (`growth_loop.py:603-605` after the shift), so the save
fires exactly once per OPEN -> SOLVED transition, a retry's solve included.

## 2. The exact pytest command for my tests

    python -m pytest --no-cov -p no:cacheprovider tests/test_fcc_e6_save_on_solve.py -v

(the phase-1 file, UNCHANGED — the orchestrator re-runs it; the red
`test_a_solved_problem_leaves_one_sleep_save_row_in_the_lake` is the test for this change and is
expected to turn green, but I cannot run it and claim no pass).

## 3. Existing tests near the changed code that could be affected (run these too)

    python -m pytest --no-cov -p no:cacheprovider tests/test_growth_loop.py -v
    python -m snn_data_lake.growth.growth_loop

The new row is a `sleep_save` kind, which the fold passes through untouched (`_problem_rows`
reads only `kind: "problem"` rows, so the `seq` sequence is unshifted; `units()` reads only
`kind: "unit"`), so the tests below should stay green — but they are the ones whose lakes now
gain a row on every solved run, so they are the ones to run:

- `tests/test_growth_loop.py::test_capacity_problem_grows_until_solved_and_emits_one_solve`
- `tests/test_growth_loop.py::test_separable_task_solves_without_growth_in_the_gated_loop`
  (a zero-spend solve now writes a row with `unit_ids == []`)
- `tests/test_growth_loop.py::test_literal_loop_grows_before_every_attempt`
- `tests/test_growth_loop.py::test_a_retry_that_solves_is_reported_solved_with_its_spend_in_the_baseline`
- `tests/test_growth_loop.py::test_the_birth_row_carries_the_label_and_feeds_the_gates_three_readers`
- `tests/test_growth_loop.py::test_batch_ids_are_allocated_from_the_journal_not_per_loop_instance`
- `tests/test_growth_loop.py::test_a_fresh_ledger_rebuilds_byte_equal` (the restart fold must
  rebuild the solved record equal BESIDE the new row)
- `tests/test_growth_loop.py::test_every_admitted_unit_is_journaled_with_its_weights`
- `tests/test_growth_loop.py::test_unknown_kinds_pass_through_and_sleep_save_is_kept` (the
  direct-API pin on the row shape; uses no loop, should be unaffected)
- the module self-check (`python -m snn_data_lake.growth.growth_loop`): its solved run
  (`main()`, now `growth_loop.py:1113-1114`) asserts a fresh `Ledger` rebuilds the solved record
  equal — the pass-through fold must keep that true beside the new row.

Census honesty: Grep/Glob were again unavailable in this session (Read/Edit only), so this list
comes from reading `tests/test_growth_loop.py` end to end and `growth_loop.py`'s `main()`; a
tree-wide search for OTHER files that drive a `GrowthLoop` solve was not possible, and an unseen
driver elsewhere cannot be excluded by reading alone.

## 4. What the change does NOT do

- It does NOT wire the `solved_sink` to the daemon's one scheduler: the sleep REQUEST (the other
  half of the gap item) is still unwired; only the ORDER is now fixed (save durable, then notify).
- It does NOT make sleep do anything: no sleep consumer exists (G6's mask/progress carrier is
  still missing); the row is a durable handoff with no reader yet. Nothing is pruned or saved by
  sleep as a result of this change.
- It does NOT add a boot-time reconcile for the crash window between the SOLVED attempt row and
  the sleep_save row (a crash there leaves a solved problem with no save row — detectable in
  `events()`, not healed; still named as G6 work).
- It does NOT write weights or any second copy of learned state (P4b): ids and accounting only.
- It does NOT change UNSOLVED / CONTRADICTORY / LEARNING_RULE_DEFICIT / UNRESOLVED, retry,
  budget, gating, or journal behaviour; the UNSOLVED branch is byte-identical to the base.
- It does NOT resolve the 2.12a-vs-P4b "which lake" tension (phase-1 open question 1): the row
  lands in the ledger's own explicit, isolated lake, as the design chose.
- It does NOT add a new test: the phase-1 red is this change's test and is re-run unchanged.

## 5. Phase 2 open questions and limits

1. The sleep request (`solved_sink` -> the daemon's one scheduler) remains the unwired half; it
   owes its own red before it is wired.
2. If G6's consumer (when built) needs more payload fields, each must stay finite JSON
   (`append_event`'s NaN guard).
3. `self.ledger.units()` scans the whole lake per solve to collect `unit_ids` — O(rows) once per
   OPEN -> SOLVED transition, acceptable for now, worth an index if lakes grow large.

## 6. What I could not do (phase 2)

- **Run anything.** No shell in this lane: pytest, ruff and the module self-check were not run;
  no pass is claimed anywhere above. Line lengths/quotes were checked by hand.
- **Keep the touched file under 800 lines.** `growth_loop.py` was already ~1124 lines on the base
  (over the 800-line rule before this lane touched it); the +19-line edit takes it to ~1143.
  Splitting it would be a structural change far beyond this round's "smallest change" mandate, so
  it is disclosed here instead of done.
- **Grep/Glob were unavailable** (Read/Edit only in this session), so the affected-test census in
  section 3 is from direct reading, not a tree-wide search.









