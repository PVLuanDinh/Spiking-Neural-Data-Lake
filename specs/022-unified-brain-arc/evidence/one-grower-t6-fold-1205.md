# One-grower T6 (fold GrowthLoop under the Grower): staging note and first step (2026-12-05)

Status: UNCERTIFIED build note on draft PR 23, for reviewers A and B. Design: docs/handoff/ONE-GROWER-DESIGN-1016.md
section 2 and the T6 row (PR 21).

## 1. What T6 asks, and why it is staged here

T6: `TaughtProblem` = the taught adapter under `Grower`; `tests/test_growth_loop.py` reds ported; A/B "identical
ledger rows on the scripted runs, percept fingerprint vs T5 unchanged"; then `GrowthLoop` and
`NeurogenesisSelfImprove` are deleted, and `Ledger` moves into `grower.py`.

Three facts stop the whole row from landing in one cloud commit:
- The deletion's A/B includes the percept fingerprint, which is pinned to the owner's machine (P2: no deletion
  before its A/B).
- `growth/growth_loop.py` (1,352 lines) is PR 18's file and is imported by 17 files; `NeurogenesisSelfImprove`
  by 34, among them CI1's frozen grower path. PR 35 and PR 36 are stacked on this branch and use `GrowthLoop`
  through `run_arm`. Moving the code now conflicts with every one of them.
- No live root constructs a `GrowthLoop` today (only `instruments/growth_campaign.py`); the dormancy table's
  row retires at the first live-root loop.

## 2. Staging proposed (reviewers to rule)

- **T6a (built here, additive):** the Grower owns taught problems. `Grower.pose(loop)` registers a taught
  problem's grow-attempt loop; `Grower.run(problem_id)` runs it. Refusals: a loop whose ledger is not the
  grower's own ledger object (one grower, one ledger; a grower with no ledger holds no taught problem), an id
  already held (so "percept" cannot be re-posed), and `run` on "percept" or an unposed id.
- **T6b (owed, not built):** move `Ledger` and the loop body into `grower.py` as `TaughtProblem`, port
  `tests/test_growth_loop.py` onto it, re-run the scripted A/B and the percept fingerprint on the owner's
  machine, then delete `GrowthLoop` / `NeurogenesisSelfImprove`. Needs: the stacked threads told first, PR 18's
  holder agreeing to the file move, and the fingerprint run.

T6a adds no flag and no mode: a loop run through the grower is the same object running the same code.

## 3. Check run for T6a

`tests/test_one_grower_t6_pose.py`: the three scripted runs of `growth_loop.main` (pause at 45/52, attempt cap,
solve at 18) run bare on one throwaway lake and through `Grower.pose` / `run` on another: same states, and
`Ledger.rows()` equal row for row. The refusals above each have a red.

## 4. What this does NOT establish

- Not T6: nothing is merged or deleted, and no `tests/test_growth_loop.py` red is ported.
- No live caller poses a taught problem; `Grower.pose` has a test caller only. Whether it needs a dated
  no-consumer row in the dormancy table until G9's engine poses through it is a question for the reviewers
  (the dormancy gate is green as built, since `grower.py` is reachable).
- The percept fingerprint is not touched by this step and was not run.

## 5. Questions for reviewers A and B

1. Is the T6a / T6b split acceptable, or must T6 land whole?
2. One ledger by object identity: right check, or should it be by store?
3. Should G3's `run_arm` pose its loop through a Grower now (it has no percept engine), or only at T6b?

## 6. Reviewers' ruling and folds (2026-12-05 09:30Z relay)

Reviewers A and B CONFIRMED T6a at 2880e43c. Q1: the T6a / T6b split is acceptable. Q2: ledger identity by
object, as built; the red now also uses a second ledger OBJECT over the grower's own store. Q3: `run_arm`
poses through a Grower only at T6b, with a red that the rows are byte-identical on a dev seed; results on the
bare loop stand as measurements of the head they ran on.

1. **Closed gate (A), built.** `Grower.run` refuses (AdmissionRefused, nothing written) while the engine's
   `growth_refused` is set or its growth gate reads closed on the current trajectory. Red:
   `test_run_refuses_while_growth_is_refused_or_the_growth_gate_is_closed`. Disclosure: this is one more read
   of the gate, at pose-run time, outside the once-per-refit read; the gate is a pure function of the
   trajectory as built.
2. **Admission guards (A), NOT established.** A taught loop run through the grower still admits by its own
   code (`make_admission` + its ledger rows), not through the grower's percept guards (the five T2/T3 guards,
   the label gate's percept path). T6b routes them.
3. **Dormancy / P2 (A+B), dated item 2026-12-05.** `Grower.pose` and `Grower.run` have a TEST CALLER ONLY.
   They expire at T6b or the first real caller, whichever is first; if T6b is abandoned they are deleted. The
   dormancy table is keyed by module and `grower.py` is live, so it has no slot for a function-level row: this
   paragraph and the BATTERY-OWED line are the record. Until T6b there are TWO ways to run a taught loop (bare
   `GrowthLoop.run`, and through the grower): a dated P2 item, closed by T6b's deletion of the bare path.
4. **Restart (A), owed with T6b.** The posed registry lives in memory. After a restart a taught problem with
   open ledger rows is not held by the grower until it is posed again; the re-pose rule (who re-poses, from
   which ledger rows, and what happens to a loop found open) is not designed here.
5. **The brain's refusal with no posed owner.** `Brain` refuses a learner admission or effect whose problem
   no posed actor owns (`engine/brain.py` `_need(pid in actors, "admission before actual posed owner
   binding")` and `"effect before actual posed owner binding"`, the G9 context path). No row of the one-grower
   design names the step that removes it. Reading recorded here: T6b at the earliest, because only there does
   the grower's registry replace `_g9_actors` as the owner binding; it needs its own line in T6b's scope and
   also depends on the posed-door retirement the join design (PR 31) is waiting on. Until then "waits for
   T6" (PR 40) means "waits for T6b's owner-binding line", not for T6a.

## 7. T6b design lines (2026-12-05 ~10:45Z, for reviewers A and B, written before the build)

**What T6b binds.** The Grower becomes the ONE place in `src` that constructs a taught grow-attempt loop.
- `Grower.pose_taught(owner, problem, *, factory, teach_schedule, projections, unit_arm, k, admission, ...)`:
  refuses unless `owner.grower is self`; calls `CanonicalGrowthAdapter.for_brain` (the existing door that binds
  the REAL owner actor into `Brain._g9_actors` through `bind_part_d_reader`), builds the loop over the grower's
  own ledger (`engine.unit_ledger`) with `adapter.grown_source(ledger)`, registers it, returns it. This is the
  owner-binding line: the brain's refusals ("admission/effect before actual posed owner binding",
  `sync_actor_context` "live context lacks its real owner actor") are NOT loosened; the grower is the caller
  that makes them pass, and a red shows a learner event refused before the pose and accepted after it.
- `Grower.pose_arm(learner, problem_id, source, *, unit_arm, k, ...)` for a learner that is not the brain's
  (G3's `ArmLearner`), on `Grower.over_ledger(ledger)`: a grower with a ledger and no percept engine (its
  `observe`/`tick` refuse). `run_arm` and `c10_pair` go through it. Red: on a dev seed the ledger rows are
  byte-identical to a bare `GrowthLoop` built in the test.
- A static red: no `GrowthLoop(` construction in `src` outside `growth/grower.py`. This closes T6a's dated P2
  item for `src` ("two ways to run a taught loop") and gives `Grower.pose`/`run` their real callers.

**growth.batch_size, single live site.** Both pose methods take `unit_arm` (COL / SINGLE / BATCH9) and `k` and
compute `batch = column_batch.batch_size(unit_arm, k)` in one private helper in `grower.py`; no caller passes a
batch number any more (`run_arm(batch=9)` becomes `unit_arm="BATCH9"`, k = 8, the same 9). No default arm:
which unit arm is live is G3 P4a's unread result, so the caller names it and the name is kept on the posed
entry. The dormancy table's `column_batch` row says it retires at the first live-root loop passing
`column_source/batch_size`; this build passes `batch_size` only, so the row is re-worded, not retired.

**Budget values.** The brain's ledger view carries `values=None` (percept writes births only). A taught
problem needs them: `pose_taught` sets `BudgetValues(first=taught_problems.FIRST_BUDGET (52), beta=None)` on
the grower's ledger if unset, in `grower.py`. Both are the frozen values as they stand (beta None = the second
positive-spend problem is refused until G3's dated dev amendment). `engine/brain.py` is not edited.

**Restart / re-pose rule.** The posed registry stays in memory. After a restart the Brain restores
`_g9_actors` from the lake; the grower holds a taught problem again only when its caller calls `pose_taught`
again with the SAME factory (the adapter already refuses a differing one: G9_ENGINE_CONFIG_DRIFT). The loop
resumes from the ledger rows (spend, attempts, unsettled batch). Nothing re-poses by itself; `run` on an
unposed id refuses. Reds on a throwaway home: same-factory re-pose continues the ledger; a differing factory
is refused; `run` before the re-pose is refused.

**Files touched.** `growth/grower.py` (the methods), `instruments/growth_campaign.py` (two construction
sites), `gates/dormancy_gate.py` (one row's wording), one new test file, this record, BATTERY-OWED-PR23.md.
NOT touched: `growth/growth_loop.py`, `engine/brain.py`, `readout/posed_problem.py`, the five brainstem files.

**Frozen plans and pins.** No frozen plan value changes. `grower.py` changes, so any pin over its source goes
stale and the percept fingerprint must be re-read on the owner's machine (percept code paths are not edited;
`Grower.__init__` gains nothing the percept path reads). G3 rows already measured on the bare loop stand as
measurements of the head they ran on (A+B, section 6).

**Stays owed after this build (named T6c here).** (1) Moving `Ledger` and the loop body into `grower.py` as
`TaughtProblem`, porting `tests/test_growth_loop.py`, deleting `GrowthLoop` / `NeurogenesisSelfImprove`: needs
the fingerprint A/B on the owner's machine, PR 18's holder, and the stacked threads told. (2) Section 6 item
2: taught admissions still go through `make_admission` and their own ledger rows, not the grower's five
percept guards or the label gate's percept path; routing them is a behaviour change that needs its own design
lines. (3) Tests still construct bare loops until the port. (4) Any run on the live home, the first live
restart on this build and the legacy migration: the owner's own yes.

**Not known.** Whether G10's driver (PR 40/44) can supply `factory`, `teach_schedule` and `projections` for
every TRAIN problem it teaches; whether the join caller (PR 31) needs more from the pose than the bound actor.

## 8. T6b as built (2026-12-05 ~11:15Z), with the reviewers' conditions folded

Reviewers A and B confirmed the section 7 shape with conditions (10:28Z relay; A did not re-read
`grower.py`). G10's answer (10:30Z): it supplies the problem and its teach schedule and passes G3's factory
and projections per problem, fixed before data; its batch size is the k at pose.

**Budget scoping on the shared ledger (A's challenge).** Percept IS a problem id on the brain's ledger, but
(1) its rows go through the standing branch of `Ledger.new_teaching`, which returns before any read of
`values`, and births/spend never read them; (2) a taught problem's budget is drawn from `baseline()`, the
median spend of SOLVED problems, and a standing problem is never SOLVED. So with first=52, beta unset, the
first TAUGHT problem draws 52 on a ledger that already holds percept births; the second positive-spend
taught problem is refused until G3's dev amendment sets beta (the finding passed to G10). Red
`test_percept_rows_do_not_read_the_values_and_percept_is_not_the_first_problem`: a percept dev run (seed
9000, already exposed, fixture only) plus standing rows writes the same rows with the values unset and set,
and a taught problem opened after them draws 52.

**Built** (`growth/grower.py`; tests `tests/test_one_grower_t6b.py`, 11 pass in the cloud):
- `unit_batch(unit_arm, k)`: the one read of `column_batch.batch_size` in `src` (static red). No default arm.
- `Grower.over_ledger(ledger)`: the SAME class with no percept engine; `observe`/`tick` refuse.
- `Grower.pose_arm(...)`: the one `GrowthLoop(` construction in `src` outside the definition's own file
  (static red; `growth_loop.py`'s bare self-check is exempt by file). The first pose writes ONE ledger row,
  kind `taught_pose` (unit_arm, k, batch, values in force); the entry is kept on `Grower.posed`. A later pose
  naming another arm, k or values is refused. Every admission first re-reads the grower's growth state
  (`_require_open`: `growth_refused`, closed gate), as does `run` (condition (b)(1)).
- `Grower.pose_taught(owner, problem, ...)`: refuses another brain's grower, the LIVE home (keyed on the
  ledger's lake path, like the percept slot; condition (b)(2)), and a ledger already holding other budget
  values; sets `taught_values()` (frozen constants, no argument; static red that only the ledger's two
  constructors and this pose write `values`); binds through `CanonicalGrowthAdapter.for_brain`.
- `Grower.unposed_unsettled()`: taught problems not held whose ledger has an unsettled batch, with age in
  ledger rows since the last birth row.
- `run_arm` and `c10_pair` take `unit_arm="BATCH9"`, `unit_k=K_PRIMARY` in place of `batch=9` (G3's
  registered layout, the same 9) and go through `Grower.over_ledger(ledger).pose_arm`. Their ledgers gain the
  one `taught_pose` row; every other row is byte-identical to a bare loop's on dev seed 9000 (red; the seed
  is already exposed and nothing is read from it).
- Reds on a real Brain in a throwaway home: before the pose no actor owns the problem, after it the real
  actor is bound and the loop's births are the grower's ledger rows and the actor's units; after an admission
  the diagnosis row reads "frozen + grown segment licence" (carried acceptance red); a restart leaves the
  problem unposed (`run` refused), a differing arm or factory is refused, the same re-pose resumes at the
  ledger's spend with still one pose row.

**Differences from section 7 and from the conditions, stated.**
1. The dormancy table's `column_batch` row is RETIRED, not kept: `grower.py` (a live module) now imports
   `column_batch`, and the gate's Policy 3 refuses a stale exempt entry for a reachable module. The dated item
   lives here instead, as T6a's did: `pose_arm` / `pose_taught` / `unit_batch` have instrument and test
   callers only, no live caller poses a taught problem, `column_source` is passed by no one; expiry
   2026-12-31. Reviewers asked for the row to stay; this needs their read.
2. `unposed_unsettled()` is NOT yet called by the Brain's state report: that is an edit to `engine/brain.py`
   (PR 18's file, not touched here). Owed.
3. Age is counted in ledger rows, not time: birth rows carry no clock on a ledger-only grower.
4. The "learner event refused before the pose, accepted after" red is shown as: no actor before the pose,
   the bound actor's units equal the admitted units after the run. A direct read of `sync_actor_context`
   refusing was not planted.

**Dated owed rows (expire 2026-12-31).**
- G10 consequence (condition (b)(3)): taught-path units are counted by the taught ledger rows only, and the
  candidate evaluations of a taught source are not yet under the grower's counting guard; G10 must not read a
  units-admitted or evaluations number across percept and taught paths as one count until T6c's routing.
- T6c: taught admissions through the grower's five percept guards and the label gate's percept path; the
  code move and deletions; the Brain's state report line; PR 40's fork red and tick counter re-run on this
  binding before any pilot (G10 thread).

**Not established.** The percept fingerprint was not run (owner's machine). No full battery. Nothing ran on
the live home. Whether a `taught_pose` row before a legacy migration disturbs the migration's lake-order
check was not tested (the pose refuses the live home, where the migration would run).

## 9. Reviewers' read of the build and folds (2026-12-05 10:49Z relay)

A and B CONFIRMED T6b as built at 0d05894e (A read `pose_taught`, `unposed_unsettled`, `run` and the guard
lines; B read `pose_arm`, `pose_taught`, `unposed_unsettled`; neither read section 8 or the tests). The four
differences of section 8 are accepted. Folds:

1. **Live-home refusal in the one constructor (B).** `_refuse_live_home` is now called by `pose_arm` (and
   by `pose_taught` and `accept_values`): no entry point builds a taught loop or writes a `taught_pose` row
   on the live lake. Red: the brain's own grower handed to `pose_arm` directly is refused.
2. **The day beta is set (B).** Path stated and built: `Grower.accept_values(dated)` writes ONE
   `taught_values_change` row (from, to, the amendment's dated note); on the brain's grower the ledger takes
   the frozen constants as they then stand. A re-pose compares against the pose row's arm and k and the
   values in force after the last change row; the comparison is never dropped. Reds: a re-pose under new
   values is refused before the row and accepted after; the OLD values are refused after it; an empty note
   and a change to nothing are refused. Nothing calls it today; it has a test caller only (dated item,
   expiry 2026-12-31, used first by G3's dev amendment).
3. **Percept restore and watermark (A).** Red
   `test_percept_restore_and_its_watermark_ignore_taught_pose_rows`: with `taught_pose` rows before and after
   the blob's watermark, the restore from the lagging blob and from the current one, the pending set, the
   sleep number and `fold_percept_journal` equal the run without them (dev seed 9000, fixture only).
4. **Order (B).** `pose_taught` sets the ledger's values after the owner binding and restores the previous
   ones if `pose_arm` then refuses. Red: a refused binding leaves `values` unset.
5. **Records.** The `column_batch` no-live-caller item is copied into BATTERY-OWED-PR23.md. Percept births
   are ledger rows too, so they INFLATE `rows_since_birth`: it is an order-of-magnitude age, not a clock;
   when the Brain's state report is wired (owed, PR 18's file) a sleep count or wall time goes beside it.
   Any pinned digest over a G3 arm ledger is re-pinned by a dated note before data (the ledgers gain the
   `taught_pose` row).
6. **G10, in plain words.** With beta unset, at most the FIRST spending taught problem on a home can grow.
   T6b alone does not unblock growth in G10 sittings: a generation that teaches several TRAIN problems on
   one carried home grows on the first growing problem only, until G3's dated dev amendment sets beta.

**Restart.** With fold 1 nothing on this build can write a `taught_pose` row on the live lake, so the build
adds no new row type there yet. The first live restart on this build is still the owner's (the grower file
changed; percept fingerprint re-read on the owner's machine). When T6c lifts the live-home refusal, the
first live pose writes a new row type on the real lake: that is the owner's own yes and must be named so in
the T6c record.

## 10. T6c design lines (2026-12-05 ~11:55Z, for reviewers A and B; nothing built)

T6c closes one-grower T6. Three pieces, in this order, each its own commit; C needs the owner's machine.

**A. Taught admissions under the grower's guards (behaviour change; cloud-buildable).**
Today a taught batch is admitted by `GrowthLoop._grow`: `make_admission` (labels + G7's gate, ticket),
birth rows written before the install, `learner.admit`, then the spend row. The percept path's guards are
written for a refit model (`admit_percept`: ticket spent first, guard 1 a scratch pruned fit, write-ahead
journal, guard 2 the installed rows against the journal, install). They do not map one to one:
- ticket first, write-ahead rows, label gate with `known_unit` from the ledger: the taught path already does
  these in its own code. T6c makes the grower own the call: `GrowthLoop._grow`'s admission body moves behind
  one `Grower.admit_taught(loop, units)` so there is one admission function per kind and both are in
  `grower.py`. Red: rows byte-identical to T6b on the scripted runs and dev seed 9000.
- guard 2 for taught units (NEW check): after `learner.admit`, the learner's own segment (unit id, w_in,
  threshold, window, sign) must equal the batch's birth rows, else the batch is refused and growth closes.
  At a re-pose after a restart the same check runs over the whole segment against the ledger (today an
  unsettled count is the only read). Reds: a planted changed row, a planted missing unit, a planted extra.
- the evaluation count: the taught source's candidate evaluations are recorded on the spend row already;
  T6c adds them to the grower's one count so G10 can read percept and taught growth as one number (closes
  the dated G10 row of section 8). Needs G10's read of what "one count" must contain.
- NOT mapped, asked of the reviewers: guard 1 (a scratch pruned fit) has no taught analogue that I can
  state; the percept retention hook at commit (prune every candidate that breaks retention) has none either,
  and the taught path's retention is G3's C11, which is not built.

**B. The Brain's side (PR 18's file, needs its holder).** `Brain`'s state report calls
`grower.unposed_unsettled()` and adds a sleep count or wall time beside the row age. Lifting
`_refuse_live_home` is NOT part of T6c's code: it is one line removed by its own commit after the owner's
yes, because the first live pose writes a new row type (`taught_pose`) on the real lake.

**C. The code move and the deletions (owner's machine for the A/B).** `Ledger` and the loop body move into
`grower.py` as `TaughtProblem`; `tests/test_growth_loop.py` is ported; `GrowthLoop` and the bare path in
tests are deleted; `NeurogenesisSelfImprove` is deleted only if CI1's frozen grower path no longer imports
it (it does today, so this half likely stays owed past T6c and is said so). Needs: the percept fingerprint
vs T5 on the owner's machine, PR 18's holder agreeing to the move of `growth_loop.py` content, stacked PRs
35/36/40/44 told one day ahead, P2's "no deletion before its A/B".

**Frozen plans and pins.** A changes no frozen value; it adds a refusal. C moves pinned source files (G2's
VOID-on-landing pins, G5 D1's bound sources if they bind `growth_loop.py`): each holder re-takes its binding.

**Questions.** (1) Is the new taught guard 2 wanted as stated, and is its restart form (whole segment vs
ledger) a guard change needing the owner? (2) May piece A land before C? (3) Is "NeurogenesisSelfImprove
stays while CI1's frozen path imports it" acceptable as a dated item?

## 11. What G3's dev amendment that sets beta needs (for the coordinator; nothing started)

- **What beta is.** The budget of the 2nd and later spending problems: beta x the median POSITIVE spend of
  SOLVED problems. The plan fixes the mechanism and says only "[PROJECTION; fixed on dev seeds]"
  (`taught_problems.BETA = None`, "set by the dated pre-data amendment, never by hand"). The RULE that turns
  a dev read into a number is not written anywhere. That rule is the first thing the amendment owes.
- **Which dev read.** It needs, on exposed dev seeds (9000-9015), a growth arm that SOLVES a capacity
  problem with positive spend, then a second capacity problem's solo spend, so that beta can be set from
  their ratio (my reading: e.g. the smallest value on the batch grid under which the second problem solves
  on a stated share of dev seeds; the statistic is a choice the amendment must fix before the read).
  Problems as the plan names them: (ii) first, then (i) S0C1 (the SEQUENCE family).
- **Frozen.** First budget 52; whole batches only; zero-spend solves never enter the baseline; K = 3
  budgets; the SEQUENCE family is separate with its own homes and ledger chain.
- **Open.** The rule itself; the dev seeds used (all 16 or 8); what happens if no dev seed solves with
  positive spend (then beta has no baseline to scale and the amendment must say so, P8).
- **What it waits on.** (a) G2's repair: the canonical learner with its stack does not learn (ii) at all on
  dev seed 9000, and C16's (ii) cell is UNREAD in G3; a spend measured stack-off is a measurement of a
  learner that is not the confirmatory one. (b) The O1 contest: O1 changes which units a batch admits, so it
  changes spend; a beta read before it would be re-read after. (c) No SEQUENCE runner exists (C11 shares it).
- **Can start now, pre-data, no seed:** write the rule and the fallback as a dated draft for A+B; build the
  SEQUENCE runner and its ledger unit check ({10, 20, 30} + one zero-spend solve gives beta x 20) on
  fixtures. **Cannot start:** the dev read itself, until (a) and (b) close; a stack-off, pre-O1 dev read
  could be run only as a labelled feasibility read that sets nothing.
- **For G10 meanwhile:** no path grows a second problem on one home without beta. A G10 sitting design that
  needs growth on several problems before the amendment would need its own ruling, not a default here.

## 12. Folds on `accept_values` (2026-12-05 10:53Z relay; A+B confirmed 6f99bcd0)

1. Static red `test_nothing_in_src_calls_accept_values` (call or name string): no settings source can reach
   it. The reviewers asked for it to be named "in the same list as the code firewall"; that list is not on
   this branch (it is G10's, PR 35), so the G10 thread adds this test's name to it when it re-merges. Owed.
2. Refused while any taught problem has an unsettled batch (sized under the old values). Red.
3. Refused on a ledger with no pose row. Red.
4. The restore red now plants a `taught_values_change` row after the watermark as well as the pose rows.
5. On the brain's grower the ledger's values are set only after every refusal has passed. The change row
   carries `record` (the amendment's file path or commit) beside the dated note; an empty one is refused.
6. **Live-restart ask, both row kinds.** T6c's record must name `taught_pose` AND `taught_values_change`:
   the first live pose and the first use of `accept_values` on the live home are each the owner's own yes.
7. For section 11 (A): G3's beta amendment must also say how units spent under the old values count once
   beta is set, and its dated note carries the amendment's commit sha.

## 13. T6c piece A as built (2026-12-05 ~13:50Z)

Reviewers A and B (10:59Z relay): piece A may be built and may land before C, with the byte-identical rows
red as its baseline. Their conditions, and what was built for each:

- **Taught guard 2, after the learner's admit** (`Grower._guard_taught`, called by the loop through the new
  `GrowthLoop(after_admit=)` hook that `pose_arm` always passes; a bare loop has none). The learner's segment
  must (a) agree with the ledger on the birth fields that never change after admission,
  `TAUGHT_BIRTH_FIELDS = (unit_id, w_in, window, sign)`, exact on the stored bytes (the birth row's own JSON
  encoding); (b) have grown by exactly the batch; (c) hold its incumbents unchanged. `threshold`, `out` and
  `active` are not compared (thresholds may adapt, outputs learn).
- **On a mismatch the batch comes out.** The segment is put back to its pre-batch state where the learner
  can restore one (`_install`: G3's arm); a `unit_retire` row is written for every unit of the batch and one
  `taught_refusal` row (reason, unit ids, `rolled_back`), so ledger and learner agree; the problem takes no
  further batch or run on this grower. **Ticket:** spent, never reused. **Spend:** the batch's spend row
  STANDS (the births are immortal rows; the budget was paid; nothing is left unsettled). Reds: a changed
  input row, a changed sign, a missing unit, an extra unit.
- **NOT met on the Brain's adapter, stated.** `CanonicalGrowthAdapter` has no way to take units out (the
  Brain's `_g9_apply_source` has no retire operation; `engine/brain.py` is PR 18's file). There the retire
  and refusal rows are written with `rolled_back: false` and the problem is closed on the grower: the ledger
  says retired while the actor still holds the units. A retire operation on the Brain is owed before the
  live-home refusal can be lifted. Red on a learner without `_install`.
- **Restart form** (reviewer-level now; fails closed; throwaway homes only; part of the live-lift ask):
  every `pose_arm` first checks the learner's whole segment for the problem against the ledger with the same
  fields. Later rows are honoured: a unit with a `unit_retire` row must be inactive or absent; every other
  born unit must be present; a silenced unit without a retire row is accepted (silencing is a learner-side
  row the ledger does not hold). A refused pose writes nothing. Reds: missing, altered, unborn, duplicated,
  retired-but-active; and a healthy home with adapted thresholds, learned outputs, a silenced and a retired
  unit passes.
- **Guard 1.** None is invented. The taught pre-install guard is the label gate plus G7's gate, as built in
  `make_admission` (labels created and gated in one function, ticket spent by `admit_rows`). B's red:
  drawing and trace-training nine candidates leaves the live learner byte-identical.
- **The one count** (`Grower.counts()`): percept and taught as separate fields plus the sum; units born and
  candidate evaluations paid, refused batches included. Later O1 copies get their own field when they exist.
  Limit: percept evaluations are whatever percept's spend rows hold (zero today: percept does not journal
  its candidate evaluations), so the sum's evaluations are the taught ones.
- **NeurogenesisSelfImprove** stays as a dated item expiring at CI1's disposition; static red pins the 13
  src files that name it today, so nothing new imports it.
- **Baseline.** `test_run_arm_through_the_grower_writes_the_rows_a_bare_loop_writes` still passes: a healthy
  run's rows are unchanged by the guard.

**A consequence found while building.** `tests/test_g3_separability_reader.py`'s `_capped` fixture installed
a witness segment with no birth rows and then ran the loop; guard 2 refuses that. The fixture now journals
the witness the way an admitted batch is journaled (births, then its spend). Its assertions are unchanged.
Any other caller that installs units by hand and then runs a loop through the grower will be refused the
same way (C16 and C9 install by hand but do not run the loop; they pass).

**Admission body not moved.** Section 10 proposed moving `GrowthLoop._grow`'s admission behind one
`Grower.admit_taught`. Built instead as a hook: the body stays in `growth_loop.py` (6 lines added there) and
the grower's guard runs inside it. The move itself belongs with piece C's code move.

**Live-lift ask (for the owner, at T6c's end; not asked now).** Lifting `_refuse_live_home` needs the
owner's own yes and names: both new row kinds (`taught_pose`, `taught_values_change`), plus `taught_refusal`
and taught `unit_retire`; the boot-time guard (the restart form above); the retention state (a taught
retention read, C11 or the minimal learning-off read, must exist first: firm, both reviewers); and the Brain
retire operation above.

Checks run in the cloud: tests/test_one_grower_t6c_guard.py (15), test_one_grower_t6b (14),
test_one_grower_t6_pose, the G3 arm, C9, C10, C16, sequence and separability-reader files, the adapter list
file; ruff; gradient-claim, dormancy and P4c gates. Not run: the full battery, the percept fingerprint.

## 14. Reviewers' fixes on piece A, and the threshold ruling (2026-12-05 11:15Z-11:17Z relays)

Amendment (h) confirmed by both. Piece A: confirmed by both once these are in (built here):

1. **No false rows (B, high).** `unit_retire` rows are written only after the learner has really restored
   its segment. Where it cannot (the Brain's adapter): NO retire row; the `taught_refusal` row says
   `rolled_back: false`; taught growth closes on the WHOLE grower. A home holding such a row is VOID for that
   seed for every instrument (the pose itself refuses with "VOID home"). The Brain adapter is not refused
   outright; the Brain retire operation stays owed before any live lift.
2. **Durable refusal.** No in-memory flag: `Grower.taught_closed` reads the `taught_refusal` rows. A problem
   with a rolled-back one is refused at pose, at run and at admission; any not-rolled-back row refuses every
   taught pose. Red: a new grower over the same ledger (a restart) does not grow the refused problem again.
3. **Hook, not move: accepted.** Static red: the only `GrowthLoop(` construction in `src` outside
   `growth_loop.py` (definition and its self-check helper) is inside `Grower.pose_arm`.
4. **Evaluations.** `counts()` reports percept evaluations as None ("not journaled"), never 0, and the sum
   offers units plus `evaluations_taught_only`. DATED OWED ROW (expiry 2026-12-31): percept journals its
   candidate evaluations, then the sum becomes a true total.
5. **Fixtures: no escape.** Unchanged; the coordinator sent the notice to the stacked threads.
6. **Lows.** A birth row without a compared field (older format) is a refusal with a reason. The guard raises
   `TaughtRefused`, which is both an `AdmissionRefused` and a `LedgerError`.

**Threshold (A signs B's point).** `threshold` is added to `TAUGHT_BIRTH_FIELDS`. Fact checked: no code path
changes a grown unit's threshold after birth (the only unit-row operations are admit, out and silence, and
`grown_code` already refuses a restored unit whose threshold differs from its birth row). The earlier test
that accepted a moved threshold is now a red. Losing position recorded: "thresholds can adapt, so do not
compare them" (A; it cited D3, which adapts the reservoir pool's threshold, not a grown unit's). An adapting
grown threshold would be its own dated design with journaled changes.

**Links (grown-cascade thread, PR 45): logged as OWED at the meet, not built.** `GrownUnit` on this branch
has no link fields (`pre`, `depth`, `chain` exist only on PR 45), so guard 2 cannot compare them here. When
PR 45 meets this branch: `_unit_fields` adds the three keys when `unit.pre` is non-empty, `_birth_bytes`
compares them whenever either side carries them, with a red that a linked unit with an altered link weight
is refused; unlinked bytes stay identical. No linked unit can reach the growth loop yet.

G2's author's two cosmetic notes are applied (the re-copied site is marked in test_taught_problems_home.py;
test_growth_loop.py now matches the full new message).

## 15. Confirming read of e8e4abd2 and its notes (2026-12-05 11:20Z relay)

Piece A's fixes CONFIRMED by A and B (both read the grower.py diff; neither read test bodies or ran anything).
1. **Row order (B), built.** On a clean rollback the `taught_refusal` row is written BEFORE the retire rows:
   a crash between them leaves the problem closed and the restart compare failing closed. Red on the order.
2. **Closure covers taught growth only.** Percept keeps growing on a VOID home. Acceptable on throwaway
   homes; ADDED to the live-lift ask: whether percept may keep growing on a VOID live home must be decided
   explicitly by the owner.
3. **VOID is only as good as its readers (A). OWED** against the G9, G10 and join records: each owes its own
   line that a home with a not-rolled-back refusal row voids that seed.
4. **Scale (A).** `taught_closed` walks the ledger's event rows at every pose, run and admission, and
   `_taught_mismatch` walks them at every pose and admission: both join the list of whole-ledger walks (with
   `Ledger.ledger`, `baseline`, `unsettled`, `fold_percept_journal`) that need an index before large lakes.

**What is left of T6c, and where it can be built.**
- Piece B (Brain side): the state report calling `unposed_unsettled`, and a retire operation in
  `Brain._g9_apply_source` so guard 2 can take units out on the Brain. Both are edits to `engine/brain.py`
  (PR 18's file). Cloud-buildable on this branch only with its holder's agreement; not started.
- Piece C (code move, deletions): needs the percept fingerprint A/B on the owner's machine. Not cloud work.
- Cloud-buildable now and needed by both the live-lift ask and the beta check: the minimal taught RETENTION
  read (a learning-off read of held problems before and after each batch; a break refuses the batch and
  takes it out through guard 2's rollback). Needs short design lines first (what "held" means on the arm
  path, the bound, what a break writes).

## 16. Design lines: the minimal taught retention read on the arm path (2026-12-05 ~14:45Z; nothing built)

For reviewers A and B. Asked for by both as a firm condition of the live lift, and by amendment (h) for the
check half. C11 itself is not built.

**A finding that comes first.** The arm path holds ONE problem's grown segment per learner: the learner's
grown port (`_g9_context`) carries one `problem_id` and one unit list, and `ArmLearner.__init__` installs an
empty segment for its own problem. So when a second arm is built on the first problem's learner (the
"carried" check of amendment (h) section 6), the first problem's grown units leave the learner's port. The
first problem is then read on the frozen code plus the SECOND problem's units only. If the first problem
needed its units to be solved, it reads broken at once, on every seed, by construction and not by
forgetting. Consequences:
- A retention read on the arm path across two GROWN problems is not meaningful today. It is meaningful for
  (a) the frozen code's own taught items while one problem grows, and (b) one problem across its own batches.
- Amendment (h)'s check half as written (carried learner, second problem grown on the same home) cannot be
  run on the arm path until the port holds more than one problem's segment. That is a port change in
  `readout/posed_problem.py` (`_chat_context`, `chat_grown_drives`), the same file the unbuilt `wiring=` hook
  needs. The Brain's posed path does hold one actor per problem, but only c1d is growable there. This goes
  back to A and B as a question on amendment (h): it does not change the rule, it blocks its check half.

**What can be built now (the minimal read, one problem).**
- `ArmLearner.retention_read()`: learning OFF, the arm's own taught items through its reader on the current
  code; returns how many read right. No teaching, no sink write; the learner is byte-identical after (red).
- In `Grower._guard_taught`, after the segment compare: if the loop was posed with `retention=` (a callable
  returning the count; `run_arm` passes the arm's), the count read BEFORE the batch (taken by the admission
  wrapper just before the learner's admit) is compared with the count AFTER it using the existing
  `growth_loop.retention_ok(before, after, f_bound)`. A break is a mismatch with its own reason
  ("retention break: 7 right before, 4 after, bound 0"), handled by the same rollback: segment put back,
  refusal row first, retire rows, problem closed. Not opt-out on the Brain: `pose_taught` already has
  `CanonicalGrowthAdapter.read_retention` for held OLD problems; this is the arm path's equivalent and adds no
  second mechanism on the Brain.
- Reds: a planted batch whose units flip a taught item is refused and rolled back with the retention reason;
  a harmless batch passes; the read leaves the learner byte-identical; rows of a run with no break are
  byte-identical to a run without `retention=` (the read writes nothing).

**The three open points.**
1. **"Held" on the arm path.** Proposed: the arm's own problem's taught items (what it read right just
   before the batch), because the port cannot hold another problem. Held OLD problems wait for the port.
2. **Bound.** Proposed: zero items (`f_bound = 0`) for this minimal read, as `retention_feasible` defaults.
   F_bound (C11: mean + 2 sd over the 16 dev seeds) is a C11 quantity that needs its own dev read; using it
   here would need that read first.
3. **Brain.** No new mechanism: the Brain keeps `read_retention`. Whether `pose_taught` must CALL it around
   each taught batch before the live lift is a line for the live-lift ask, not built here.

**A caution on what a within-problem read shows.** New units can lower the count on an unsolved problem
while still being the right growth (the outputs have not learned yet). With bound zero the guard would then
refuse useful batches. So this read may need to be report-only on the growing problem and binding only on
items of problems already SOLVED, which on the arm path today means it binds nowhere. I recommend building
it report-only (the count before and after on every batch row's refusal-free path, kept in the arm's
readings) and making it binding only when the port holds a solved problem beside the growing one.

## 17. Retention design, round 1 (2026-12-05 11:25Z relay): agreed parts, built

1. Amendment (h) stays as written; its dated line 5 records that the check half is blocked until a learner's
   grown port can hold more than one problem's units. BETA stays None.
2. `ArmLearner.retention_read()` built: learning off, the arm's own taught items, the learner byte-identical
   after (red). REPORT ONLY: it binds nothing and satisfies nothing toward lifting the live-home refusal.
3. **Starting output weights, from the code: ZERO.** Every unit source in `src` builds a new unit's `out` as
   zeros: `targeted_source` and `random_source` (`(0.0,) * n_labels`, growth_campaign.py), the Brain
   adapter's `grown_source` (`responses = (0.0,) * len(learner.responses)`, growth_loop.py), and C16's
   embedded witnesses start the same way before teaching. A grown unit reaches the label drives only through
   `out`, so a read just before and just after an admit is identical: reviewer B's challenge holds, a
   before/after read AROUND THE ADMIT cannot fail. A break can only appear after teaching has moved the
   outputs. Red: the count is unchanged across a fixture install of nine freshly drawn units. Section 16's
   proposal to compare inside guard 2 is therefore withdrawn; when a binding read runs is in round 2.
4. The multi-problem port is NOT built here: one design with the `wiring=` hook, built by the owner of
   `readout/posed_problem.py` (the steps 6-8 thread), port first, with a single-problem byte-identical red.

Still in debate, nothing built: per-problem segments vs one unit list; when the binding read runs; whether
the Brain pose path calls the read bindingly; whether a new arm must refuse a learner that already holds
another problem's segment.

## 18. Retention: the DECIDED text (reviewers A and B, signed 2026-12-05 11:26Z), and what is built

**Decided, nine lines.**
1. Per-problem segments are BOOKKEEPING only. Unit ids are lake-unique; every admitted active unit drives
   at every read; the problem id never selects units at read time (red owed with the port); later problems
   may reuse earlier units; guard 2 and restore cover every segment. Dated G3 note: a learner may hold
   several problems' units (g3-growth-loop.md, dated note under amendment (h)).
2. A new arm refuses a port that holds another problem's non-empty segment. BUILT (below).
3. The port is one design with `wiring=`, built by the owner of `readout/posed_problem.py`, not here.
4. The binding read: item by item over every SOLVED problem on the learner, learning off, zero items lost.
   Baseline at the pose; read straight after an admit, at each grow step, and when the batch's trial window
   closes. The zero bound holds only where the read is deterministic at a fixed read index; otherwise C11's
   bound (throwaway homes only).
5. On a loss: a full pre-batch learned-state restore where possible (refusal row first, then retire rows;
   the row says the teaching since the boundary was undone), else HOLD + VOID. "Rolled back" is said only
   for a full-state restore. A reader counting epochs must read the refusal row (red).
6. The binding fixture available today: a problem the frozen code solves (i.S0C0), then c1d grown on the
   same learner, read at each grow step, with a planted break seen to fire. BUILT (below).
7. Amendment (h)'s check half stays blocked on the port; no beta from the setting half alone.
8. The live lift needs a full-state snapshot restore and `pose_taught` calling `read_retention` bindingly
   around each batch (unmetered reads). The first live use is Luan's own yes; that ask must say that held
   grown problems are unprotected today on either path and that the Brain still switches one actor's units
   in per problem.
9. Owed scale row: reading every item of every solved problem per batch needs a sampling rule.

**Losing positions (recorded).** Reviewer A's before/after compare around the admit alone with a
batch-only rollback (cannot fail: new outputs are zero; and it would leave moved frozen weights in place).
Reviewer B's HOLD as the only response, and "one list" as a structure rather than as bookkeeping. This
thread's proposal that the check live only on the arm path.

**Built (lines 6 then 2).**
- `Grower.pose_arm(..., held=)`: `{problem id: read}` for the problems SOLVED on this learner, each read
  returning its items as a tuple of right/wrong, learning off. The caller names them (the arm path has no
  list of what a learner holds; the port will). The baseline is taken at the pose. No `held=`, no read, and
  the rows are byte-identical to before (red).
- `Grower._guard_retention`: runs inside `_guard_taught` straight after a passing admit, and through the new
  `GrowthLoop(after_attempt=)` hook after every attempt's teaching, BEFORE the attempt row is written. On
  the arm path one attempt follows each batch, so the attempt's end is both "each grow step" and "the
  batch's trial window closes"; a read inside the attempt (per epoch) is not built. A loss is item by item
  against the baseline: one item lost and another gained is a loss (red).
- On a loss, where the learner offers `snapshot`/`restore` (built on `ArmLearner`: the whole learner,
  frozen code + stack + port, via `capacity_certificate._detached_copy`, put back in place) the state goes
  back to the last batch boundary (the admission wrapper takes the snapshot just before the admit; the
  first one at the pose), the held read is taken AGAIN, and only if it is back at the baseline does the row
  say `rolled_back: true`, `teaching_undone: true`, with the attempt's epoch cap in `epochs`, the lost item
  positions in `lost`, and retire rows for the batch admitted since the boundary. Otherwise (no restore,
  e.g. the Brain adapter, or a restore that does not bring the items back): `rolled_back: false`, no retire
  row, the whole grower closed, home VOID (reds for both).
- `Grower._refuse_taught` is now the one writer of a refusal row (guard 2 and retention): refusal row
  first, retire rows only when the units are really out.
- `ArmLearner.held_read()` (item by item, the `held=` read a later arm hands the grower), and line 2's
  refusal in `ArmLearner.__init__`: a learner whose port holds another problem's NON-EMPTY segment raises;
  an empty port of another problem, or the same problem id, is free.

**FINDING from the fixture (seed 9000, a fixture, not a reading): the break did not need planting.** The
frozen code solves i.S0C0 in 13 epochs, all 8 taught items right. Posing c1d on the same learner and
teaching it for 20 epochs loses ALL 8 items: c1d's teaching moves the frozen code's own shared output
weights. The read fires at the first grow step and the full-state restore brings all 8 back. So on the arm
path, with a zero bound, NO second problem can be taught on a learner that holds a solved one: the loss
comes from teaching through the shared frozen readout, not from the grown units. Growth cannot fix that by
itself; it is the same fact as line 8's "held problems are unprotected today", seen on the frozen code.
This goes to A and B as a question for the port design and for amendment (h)'s check half: once the port
holds two problems, the carried sequence will meet this on its first step unless teaching the second
problem is kept off the first one's weights. The planted breaks (scripted learners) are separate reds.

**Not built.** Line 1's port and its red; a read inside the attempt; the Brain path's binding call (line
8); the sampling rule (line 9). The closed-problem message still says "refused by guard 2" for a retention
refusal (its reason names the retention break); left as is to keep the existing readers' text.

## 19. T6c piece B, commit 2: the journaled retire operation (built 2026-12-05)

Cleared by the holder of `readout/posed_problem.py` (relay 11:29Z): one new op with its red, the rest of
the file byte-identical. Shape as the holder asked, with ONE stated difference.

- `posed_source`: `"retire"` joins the op set; a new branch after `"admit"`: fields are exactly
  `{op, problem_id, unit_id}`, `unit_id` a non-negative int. The unit is named by its ID, never by position.
- `PosedActor.retired(value, birth_records)` (new method, after `expanded`): stages a new actor without the
  named unit: its unit row, its carrier birth row, its feed COLUMN, its output mask and its return-port
  entries leave in one step, so the feed stays (pool rows x units). Checked: every other unit's learned
  outputs and feed column are unchanged; kept port rows keep their weights, eligibility, spike history and
  pending arrivals (pending arrivals to the retired unit are dropped); reader state, clock and counts carry.
  The lake's birth row is immortal and stays. A constructed population retires nothing.
- **Difference from the relay:** the holder wrote "a new branch after admit in `_effect`". `_effect` has no
  admit branch: admit is staged by the owner (`expanded`) because it changes the actor's shape, and
  `_effect` refuses anything but teach/read/reset by its existing line. Retire changes the shape too, so it
  is staged the same way and `_effect` is NOT edited (it refuses a retire by that same line).
- `Brain._g9_apply_source`: one `elif op == "retire"` after the admit staging line: refuses a unit any OTHER
  actor holds (no actor reads another's unit today; planted red), then stages. The append goes through the
  SAME common writer (`_append_learner_event`), the staged actor is installed after it, and the published
  chat context drops the unit. An unknown unit, a position field or a non-int id is refused BEFORE any
  append (red: no event row, no fault, sequence unchanged). No ticket.
- `Brain._g9_replay_event`: one `elif op == "retire"` after admit: the same `retired` staging.
- Red (`tests/test_one_grower_t6c_retire.py`): on a throwaway Brain a taught c1d batch is admitted, one unit
  retired by id; a FRESH PROCESS booting the same home finds the unit out of the actor, the feed one column
  narrower and no port row targeting it, with no fault. A second retire of the same unit is refused; the
  actor still teaches after the retire.
- The four PosedActor construction lines in brain.py, `_g9_reconcile`, the factory lookups and the holder's
  leave-alone list in posed_problem.py are untouched.

**NOT built (next, needs A+B):** the grower does not CALL this yet. `CanonicalGrowthAdapter` still has no
`_install`/restore, so guard 2 and the retention read on the Brain still end in HOLD + VOID. Wiring it means:
the adapter retires the refused batch's units through this op, the ledger's `unit_retire` rows follow, and
"rolled back" may be said for guard 2 (segment only). For a RETENTION loss a retire is not a full learned-
state restore (decided line 5), so that case stays HOLD + VOID until the Brain has a full-state restore.
First live use of a retire on the real lake is a new row kind there: Luan's own yes.

## 20. Retention build conditions from A and B (relay 2026-12-05 11:37Z), built

- **(A) The baseline lives in the pose row.** `pose_arm(held=)` writes the item-by-item baseline into the
  `taught_pose` row (`held`). A re-pose reads the held problems again and is REFUSED if any item right in
  the recorded baseline now reads wrong; the recorded baseline stays in force (a gain does not raise it); a
  re-pose that names other held problems, or none, is refused. Reds in `tests/test_one_grower_retention.py`.
- **(B) `held=` is opt-in today.** The live-lift ask must make it mandatory: no taught pose on the live home
  without the list of solved problems on that learner. Logged for the T6c record's live-lift lines.
- The zero bound stays (A and B: never-forgetting is not traded). Which mechanism lets a second problem be
  taught at all is the fixture `retention_forgetting_fixture_1205.py` (pre-stated at 76094e33); its table
  goes in section 21.

## 21. The mechanism fixture: table (2026-12-05; counts only, a dev fixture, no claim)

Script `retention_forgetting_fixture_1205.py` (first cells pre-stated at 76094e33, adjusted cells at
d13ffc98, each pushed before its cells ran). Rows: `retention-forgetting-fixture-1205.jsonl` (96 rows).
Seeds 9100 9101 9102 9103 9104 9105, in that order in every cell of the table. In every row i.S0C0 was
solved (10 to 28 epochs) with 8 of 8 taught items right; c1d then got 27 grown units and 180 epochs.
The session was stopped once mid-run: 11 rows that had written no result (f.metaplastic, f.ei,
f.consolidation on 9100/9101/9103; f.ei, f.consolidation on 9102) were run again from the same script;
no finished row was re-run. "Worst loss" is the largest number of baseline-right items read wrong at any
epoch end. c1d has 32 taught items and two labels, so 16 is what one constant answer scores.

| cell | right before c1d | lost at end | worst loss | c1d right of 32 (before -> end) | c1d stable |
|---|---|---|---|---|---|
| a as found (stack on) | 8 8 8 8 8 8 | 4 4 4 4 4 4 | 4 4 4 4 4 4 | 16 16 28 16 16 28 | 1 of 6 |
| b rest then c1d | 8 4 8 4 8 8 | 4 4 4 4 4 4 | 4 4 4 4 4 4 | 30 24 17 16 16 16 | 0 of 6 |
| b0 rest only, no c1d | 8 4 8 4 8 8 | 0 4 0 4 0 0 | - - - - - - | - - - - - - | 0 of 6 |
| c replay one for one | 8 8 8 8 8 8 | 0 4 4 4 4 0 | 4 4 4 4 4 4 | 28 16 16 16 16 29 | 1 of 6 |
| d.row frozen rows held | 8 8 8 8 8 8 | 0 0 0 0 4 4 | 4 4 4 4 4 4 | 16 22 16 16 16 22 | 0 of 6 |
| d.syn per-synapse | 8 8 8 8 8 8 | 4 0 0 0 4 4 | 4 4 4 4 4 4 | 14->16 16->24 16->18 16->16 20->16 16->24 | 0 of 6 |
| e.active own lines only | 8 8 8 8 8 8 | 0 0 0 0 4 4 | 4 4 4 4 4 4 | 16 25 16 16 16 27 | 0 of 6 |
| g combined | 8 8 8 8 8 8 | 0 0 0 0 4 4 | 4 4 4 4 4 4 | 14->16 16->25 16->16 16->16 20->16 16->27 | 0 of 6 |
| f.stack off | 8 8 8 8 8 8 | 4 0 0 0 4 4 | 4 4 4 4 4 4 | 16 32 18 16 16 28 | 0 of 6 |
| f.tail = B's (e) | 8 8 8 8 8 8 | 4 4 4 4 4 4 | 4 4 4 4 4 4 | 16 21 16 16 16 27 | 0 of 6 |
| f.short_term off | 8 8 8 8 8 8 | 4 4 4 4 4 4 | 4 4 4 4 4 4 | 27 16 20 16 16 16 | 1 of 6 |
| f.homeostatic off | 8 8 8 8 8 8 | 4 4 4 4 4 4 | 4 4 4 4 4 4 | 16 16 28 16 16 28 | 1 of 6 |
| f.intrinsic off | 8 8 8 8 8 8 | 4 4 4 4 4 4 | 4 4 4 4 4 4 | 16 16 28 16 16 28 | 1 of 6 |
| f.metaplastic off | 8 8 8 8 8 8 | 4 4 4 4 4 4 | 4 4 4 4 4 4 | 16 16 28 16 16 28 | 1 of 6 |
| f.ei off | 8 8 8 8 8 8 | 4 4 4 4 4 4 | 4 4 4 4 4 4 | 16 22 18 16 16 29 | 1 of 6 |
| f.consolidation off | 8 8 8 8 8 8 | 4 4 4 4 4 4 | 8 4 8 4 4 4 | 19 18 19 16 16 27 | 0 of 6 |

**What the counts say (the author's reading; A and B decide).**
1. **No cell holds the zero bound.** Every cell on every seed reads 4 of the 8 held items wrong at some
   epoch end (8 on two seeds with consolidation off). Under the decided line 4 every one of these runs
   would be refused at its first or an early grow step.
2. **The frozen rows are not the only route.** In d.row the frozen output rows never move during c1d (only
   grown output synapses learn), and 4 of 8 are still lost at some epoch on all six seeds, and at the end on
   two. Record section 18 said the loss came "not from the grown units": that holds for the as-found cell,
   but the grown outputs ALONE are enough to lose the items, because every admitted active unit drives at
   every read (decided line 1) and c1d's units fire on i.S0C0's texts.
3. **End-state losses do drop** where deposits are kept off the held problem's lines or the frozen rows are
   held: d.row, e.active and g end with 0 lost on four of six seeds, d.syn and stack-off on three, replay on
   two; cell a, the filler-only cell (f.tail = B's e) and every single stack part off end with 4 lost on
   all six.
4. **The wake-rest route is not the cause:** f.consolidation off against cell a is 4 lost at the end on all
   six in both, and its worst loss is larger (8 on two seeds). Rest alone (b0) loses 4 of 8 on two of six
   seeds before any c1d teaching.
5. **Guard (5), c1d must still learn: it barely learns anywhere.** Most rows end at 16 of 32 (one constant
   answer); the validation reads hold a stable run in at most 1 of 6 seeds in any cell. So no cell is
   shown to "stop forgetting while still learning"; the cells with fewer end losses (d.row, e.active, g)
   reach 22 to 27 of 32 on two seeds and 16 on the other four, about what cell a reaches.
6. A loss of exactly 4 of 8 everywhere suggests one label's items flipping together (a bias between the
   two shared label neurons), not item-by-item damage. Not checked item by item here; the rows hold only
   counts.

**Not run:** a 256-wide pool-feature learner (the posed door's own input); a per-item listing of which
items are lost; any cell on more than 6 seeds.

## 22. Protection shape: SIGNED by reviewers A and B, round 3 (relay 2026-12-05 16:50Z). Dated record line; NOT built

1. **Protection (binding).** A growth batch and its teaching run on a FORK; held problems are served from
   the last committed state; the item-by-item zero-loss read binds AT COMMIT; reads during the trial are
   report-only on the fork; a unit under trial does not drive held reads before commit. Zero loss binds
   every committed state.
2. **A refused commit** discards the fork; the home stays at the last committed state. It is an ordinary
   failed trial, not a fault: the spend row stands, the batch's units get retire rows, the reason is
   recorded, and the problem STAYS OPEN for its next batch inside its budget. A run that spends its budget
   this way ends with its own disposition, "blocked by retention". This REPLACES what section 18 built (a
   rolled-back retention break closes the problem for good). Closing for good stays for guard 2 and for a
   failed restore.
3. A commit must also show PROGRESS on the new problem, not only zero loss ("nothing lost" may be "nothing
   learned").
4. **Candidate fix, not adopted: an admission content rule.** Form to test (CHANGED by both reviewers,
   relay 17:04Z, after the G10 testbed on PR 28): the FIRING form, "a new unit is silent on every held
   text" (checked through a per-line index), not the lines form "reads no held or filler line": a unit
   that needs a met word together with a new word is the unit reuse requires. Removing filler deposits is
   NOT a fix (on the G10 testbed it made things far worse). The earlier wording was: hard on filler lines
   (no new unit reads an always-on line), soft elsewhere (the commit read decides). Adopted only if its fixture
   cell holds worst loss 0 on all six seeds AND c1d learns no worse than its fresh control. If adopted, the
   note states its limit (52 input lines; it forbids reuse of lines a held problem uses; it cannot be the
   last rule).
5. Protection and fix are separate and both are needed: line 1 gives safety and no capability.
6. Scale: the fork copies only what the trial touches; today's whole-learner copy per batch goes on the
   owed scale list.
No refusal rate is to be quoted from the six count-only seeds.

Withdrawn in round 2 by both reviewers: the wake-rest cascade and replay as the mechanism here.
Build order (this thread's): after the fixture additions (script rows v4 and v5).

## 23. The mechanism fixture, additions (2026-12-05; counts only, diagnostic, no claim, no cell adopted)

Rows appended to `retention-forgetting-fixture-1205.jsonl` (now 168): the posed-door cell (pre-stated
4c547ea1), per-item rows and the c1d-alone controls (6ec22f23), the round-2 rows (0f89bece). Seeds 9100 to
9105 in order. The learner has NINE label neurons; i.S0C0 and c1d both answer GREET or GOAL; i.S0C0's 8
items are 4 texts twice ("oak ..." GREET, "elm ..." GOAL), so 4 of 8 is one label's items.

| row | lost at end | worst at any epoch | lost at the 3 admits | lost at the 3 round ends | c1d right of 32, before -> end |
|---|---|---|---|---|---|
| a as found | 4 4 4 4 4 4 | 4 4 4 4 4 4 | 0,4,4 on all six | 4,4,4 on all six | 14->16 16->16 16->28 16->16 20->16 16->28 |
| d.row | 0 0 0 0 4 4 | 4 4 4 4 4 4 | 0,0,0 x3; 0,0,2; 0,0,2; 0,0,4 | 0,0,0 x3; 0,2,0; 0,2,4; 0,4,4 | 16 22 16 16 16 22 at end |
| e.active | 0 0 0 0 4 4 | 4 4 4 4 4 4 | 0,0,4; 0,0,0; 0,0,4; 0,0,4; 0,0,0; 0,0,0 | 0,4,0; 0,0,0; 0,4,0; 0,4,0; 0,0,4; 0,0,4 | 16 25 16 16 16 27 at end |
| g combined | same as e.active on every seed | | | | |
| A: e.active + confined units | 0 0 0 0 0 0 | 0 0 0 0 0 0 | 0,0,0 on all six | 0,0,0 on all six | 14->29 16->29 16->32 16->24 20->23 16->16 |
| B: d.row, units masked out of held reads | 0 0 0 0 0 0 | 0 0 0 0 0 0 | 0,0,0 on all six | 0,0,0 on all six | 16 22 16 16 16 22 at end |
| c1d alone, stack on (fresh control) | | | | | 10->32 3->19 1->22 2->16 2->16 0->16 |
| c1d alone, stack off | | | | | 10->17 3->32 1->22 2->16 2->16 0->29 |
| posed-door learner (no stack, t_post 52) | 4 4 0 0 0 0 | 4 4 4 4 4 4 | | | 16 16 20 16 16 16 at end |

Notes on the rows: the "before" count of a carried cell is read after i.S0C0 was taught, the fresh
control's before any teaching, so the two "before" columns are not the same thing. The posed-door learner
did not solve i.S0C0 (4 4 4 4 4 4 right of 8 at baseline, 6 on 9101): on the text code it is no retention
testbed. Stable c1d validation run: 0 of 6 for the fresh control with the stack on, 1 of 6 with it off,
0 of 6 in A and B.

**What the counts say (the author's reading; A and B decide).**
1. **One label swings.** At every epoch end with a loss the lost items carry ONE label (both labels at 2 of the
   9720 per-item epoch reads, both with consolidation off, where all 8 were lost). In cell a c1d's 32 items are answered with one constant label
   at 131 to 153 of 180 epoch ends on five seeds (31 on 9105), and the lost held label is the opposite of
   the label c1d is mostly being answered with at 155 to 172 of about 178 loss epochs on those five (93 of
   167 on 9105). At the end of cell a the GREET-minus-GOAL drive has the same sign and nearly the same size
   on all four held texts: one neuron wins every text.
2. **The always-on input grows.** The GREET and GOAL drives on the empty text (every line a filler) end at
   48 to 149 in cells a, d.row, e.active, g and B, against 1.6 to 2.7 at the first epoch end; in cell A they end at 2 to 38.
3. **The grown route is confirmed (cell B):** with the frozen rows held and c1d's units masked out of the
   held reads, nothing is lost at any of the 1080 epoch reads. d.row without the mask loses 4 at some
   epoch on all six seeds.
4. **Cell A holds worst loss 0 on all six seeds, at every one of 1080 epoch reads, at every admit and
   every round end,** and c1d ends at 29 29 32 24 23 16 against its fresh control's 32 19 22 16 16 16
   (higher on four seeds, equal on one, lower on 9100). What cell A is: deposits and stabilizers on the
   taught item's own lines only (e.active), PLUS units confined to c1d's own word lines and off every
   line inside their window in a held text. It is the LINES form, with a frozen-row rule beside it; it is
   not an admission rule alone. **The firing refusal removed 0 units on every seed** (after the confinement
   no unit crossed on a held text), so the FIRING form by itself is untested here: that needs a cell with
   the firing refusal and no confinement.
5. **The commit-shaped (end-of-trial) read** passes d.row, e.active and g on four of six seeds although each
   of them lost 4 items at some epoch on all six. A check at commit alone would have accepted those four
   runs; whether that is acceptable is exactly section 22 line 1's "a unit under trial does not drive held
   reads before commit".
6. **c1d at this budget sits at the known limit.** Alone on a fresh learner with the stack on it ends at 16
   of 32 on three seeds and never holds a stable run; cell a carried is no worse than that. So "c1d barely
   learns" is not a second, carried-learner finding; it is the 27-unit / 180-epoch fixture budget (the
   registered arm has 52 units and 400 epochs per attempt) on a learner whose stack repair is G2's.

**Not run:** the firing form alone; cell A without e.active (confined units on the as-found learner); the
registered budget; more than six seeds; any 256-wide pool-feature learner.


**Follow-up rows (pre-stated 4e704ff0; jsonl now 186 rows; same seeds, counts only).**

| row | lost at end | worst | lost at the 3 admits | units installed (refused) | c1d right of 32, before -> end |
|---|---|---|---|---|---|
| Ca: confined units, as-found learner | 8 8 8 8 8 8 | 8 x6 | 0,8,8 on all six | 27 (0) x6 | 14->18 16->25 16->20 16->25 20->28 16->16 |
| Fa: firing form alone, as-found learner | 8 8 8 8 8 8 | 8 x6 | 0,8,8 on all six | 7 10 3 11 9 9 (20 17 24 16 18 18) | 14->16 16->18 16->16 16->16 20->16 16->20 |
| Fe: firing form alone + e.active | 0 0 0 0 0 0 | 0 x6 | 0,0,0 on all six | 8 11 3 10 8 9 (19 16 24 17 19 18) | 14->15 16->14 16->17 16->19 20->16 16->19 |

7. **A unit rule alone protects nothing on the as-found learner.** With every c1d unit silent on the held
   texts (confined, or filtered by the firing refusal) and the frozen rows taught as found, ALL 8 held
   items are lost on all six seeds from the second admit on (cell a loses 4). The frozen rows' own deposits
   are a full route by themselves.
8. **The firing form holds zero loss only beside the own-lines deposit rule (Fe): 0 lost at every read on
   all six, but 16 to 24 of the 27 drawn units are refused** and c1d ends at 15 14 17 19 16 19 against its
   fresh control's 32 19 22 16 16 16 (lower on 9100, 9101 and 9102, higher on 9103 and 9105). The
   trace-trained source does not aim at units that are silent on held texts, so most of what it draws is
   refused. By section 22 line 4's own test (c1d no worse than its fresh control) Fe does not pass on these
   counts; cell A (lines form) came closer. Whether a source that is told the held texts changes that is
   not run.
9. So the two routes are separate and each is sufficient: the frozen rows' deposits (closed by e.active,
   and needing something of that kind on any path), and grown units firing on held texts (closed by
   confinement or the firing refusal, or by masking at read as in B).

## 24. Section 22 as built on the arm path (2026-12-05): trial, then commit

Reviewers' rulings on the fixture first (relay 17:08Z, two rounds, signed): cell A is NOT a fix and is not
adopted (its retention half is met; its learning half had no statistic written first). Seeds 9100-9105
have been read three times; nothing further rests on them. What enters the port note is only the required,
provisional admission assertion "every new unit is silent on every held text when admitted" (refusals
counted and reported). Cell B's masking stays a diagnostic. No readout-side rule is adopted. The plan for
any further run is pre-written and goes to A and B first (owed, after this build).

**Built (replaces section 18's close-for-good on a rolled-back retention break).**
- `Grower.pose_arm(held=, report=)`: `report` returns the NEW problem's report-only reads (the arm passes
  `ArmLearner.commit_report`: taught items right, the solved run ending its last attempt's validation
  reads, the smallest taught-item margin). `held=` without `report=` is refused.
- The pose is the first COMMIT: the learner's whole learned state is snapshotted there. A batch and its teaching are a TRIAL on top of the last commit. The read straight after
  an admit is now REPORT ONLY (kept in memory for the trial; nothing binds there).
- `Grower._guard_retention(loop, epochs, solved)` is the commit, called through
  `GrowthLoop(after_attempt=)` after every attempt's teaching and before its attempt row. It commits (new
  snapshot) if every held problem reads with ZERO items lost against the pose's baseline; guard 2 already
  ran at the admit. **There is NO progress gate** (A+B signed 17:11Z: B withdrew "not fewer"; on a plateau
  it stops no useless batch and can refuse a useful one; any gate later is its own dated G3 amendment with
  the line written first). Every commit writes a `taught_commit` row: the trial's unit ids, the epoch cap,
  solved, and the report, REPORT ONLY.
- A refused commit: the learner goes back to the last commit; one `taught_trial_refused` row (reason
  "retention: ...", the lost positions, `teaching_undone: true`, the attempt's epoch
  cap); `unit_retire` rows for the trial's units; the spend row stands; NO attempt row; the loop goes on to
  its next batch inside the budget; the problem is not closed. `Grower.blocked_by_retention(pid)` reads the
  disposition from the ledger: not solved and its last trial refused (no commit after it).
- Closing for good stays for guard 2 and for a failed restore: a loss the learner cannot undo (no
  `snapshot`/`restore`, or the held read not back at the baseline after it) writes the `taught_refusal`
  row with `rolled_back: false`; the whole grower closes; home VOID.
- Reds (`tests/test_one_grower_retention.py`, 11): the natural fixture (i.S0C0 solved, c1d grown on the same
  learner) ends UNSOLVED and "blocked by retention" after five refused trials (45 units born and retired,
  100 epochs taught and undone, no attempt row, the held problem at its baseline, the problem open); one
  lost and one gained is a loss; a trial that learned nothing IS committed and its row carries the report;
  the arm's report reads; the two VOID cases; baseline in the pose row; without `held=` no row changes.

**Pinned by A and B for the admission assertion (not built here; it gets its caller in the fresh-block
plan).** "Every new unit is silent on every held text when admitted": required, provisional, necessary and
never sufficient (two separate routes; for any shared learner the own-lines deposit rule is also needed,
always in its paired form: a row rewrite touches only the lines the deposit touched, or the bias is frozen;
never "no filler deposits" alone). It runs BEFORE any birth row (a refused candidate spends search and
leaves no permanent row); a batch is still exactly nine PASSING units; every candidate drawn to reach nine
is counted as an evaluation on the spend row; a stated cap on draws per batch. **Proposed cap: four draws
of nine (36 candidates) per batch; a batch that cannot reach nine inside the cap admits nothing, pays its
evaluations, and the run pauses as it does today when the source has no batch to give.**

**B's question, answered from the code: no stabilizer rewrites a grown unit's OUTPUT weights.** A grown
output synapse changes in one place, `posed_problem.chat_grown_deposit`: `out[li] + delta`, clipped to the
unit's sign, for the deposited label neuron only. The stack's `stabilize` is called on the label neuron's
own frozen row (`n.w`) in `_deposit` and never sees the grown outputs. So the inhibitory trim cannot reach
grown outputs today; a unit's output to label `li` moves only when `li` takes a deposit while the unit
crossed on that stimulus.

**New default for the multi-problem port (A+B; the steps 6-8 thread writes it):** once a problem is solved,
a row freezes the output synapses and return rows of every unit its held texts read through; later
teaching deposits nothing there; reuse only by a new unit reading the old one (PR 45 links).

**Author's choices, stated:** a learner that cannot restore and lost nothing is committed as it is (the
Brain adapter's case; the live path stays refused). "Blocked by retention" is read from the last trial.

**Not built.** The fork as a separate object: on the arm path the trial runs in place and the committed
state is the snapshot, so "held problems are served from the last committed state" has no server here
(nothing else reads the learner during a trial). "A unit under trial does not drive held reads before
commit" therefore holds only in that sense. The copy is the whole learner per commit (owed scale row).
The admission assertion (silent on every held text) is not built: it enters the port note first.
`run_arm` does not pass `held=`: no registered arm holds a solved problem yet.

## 25. Reviewers' conditions on section 24 (A and B confirmed 0746ee66 for the arm path; relay 2026-12-05 17:17Z), folded

**In plain words, what section 24's fixture shows.** Five refused trials, then "blocked by retention", with
the held problem intact: that is the demonstration that the protection ALONE gives no growth. It keeps the
solved problem and teaches nothing new. Growth on a learner that holds a solved problem needs a fix beside
the protection (the fresh-block plan tests the candidates).

1. **The trial in place is accepted on the ARM PATH ONLY.** Built and pinned by reds:
   (a) nothing of the learner is saved between an admit and its commit: the attempt row, the save-on-solve
   row and the solved sink are all written after the commit, so a trial that solved and was refused leaves
   none of them; (b) while a trial is open only the commit's own reads may read a held problem:
   `Grower.read_held(problem_id, other)` is THE way anything else reads one and it raises while the trial
   is open (the trial opens at the admission, before the learner's admit, and at every attempt through
   `GrowthLoop.before_attempt`; it closes at the commit or the refusal), so no judged number can be taken
   from a held problem mid-trial BY A CALLER THAT USES IT: this is a convention, not enforced (B,
   17:26Z: the held read is the caller's own function and nothing stops a direct call; enforcement
   comes with the fork object); (c) a refused trial that "solved" is never recorded as solved (state
   UNSOLVED, zero attempts, no sink call).
   **Dated line 2026-12-05:** the fork as a real object (held problems served from the last committed
   state by something other than "nobody reads during a trial") MUST exist before the multi-problem port
   and before anything of this runs on a Brain. Not built.
2. **Crash safety (built, `Grower._finish_trials`, run at every pose of a problem whose pose row carries
   `held`).** (a) Births with no commit row and no trial row after them are an unfinished trial: the next
   pose writes one `taught_trial_refused` row for them (reason "unfinished trial: ...", `epochs` null) and
   their retire rows. (b) A refused trial whose retire rows were cut short gets the missing ones, from the
   trial row's own unit ids. In both cases the units must already be out of the learner: a learner still
   holding them is refused with no row written (the caller restores the last committed state first; on the
   arm path a restart builds the learner again, so it holds none). A second restart writes nothing more.
3. **Dated line 2026-12-05: `run_arm` and the sequence runner must pass `held=` = every problem already
   solved on that ledger chain, by construction** (not by the caller remembering). Not built; until it is,
   amendment (h)'s carried check is not wired (line 8 there).
4. **`blocked_by_retention` is an END-OF-RUN disposition.** True only when the problem's last trial was
   refused AND the run has ended (its UNSOLVED pause row follows that trial). False mid-run (red).
5. **The draw cap for the admission assertion: 36 candidates per batch (four draws of nine).** A DECLARED,
   dated (2026-12-05), PROVISIONAL value. Reason: it is the smallest whole number of source draws that lets
   a batch of nine form when up to three in four candidates are refused, and it keeps the worst-case search
   cost of one batch at four times today's; it was chosen from the batch size and NOT fitted on seeds
   9100-9105 (the fixture's refused counts there, 16 to 24 of 27, were seen before it was written and it
   does not rest on them: at those rates a cap of 36 would often fail to fill a batch, which is reported,
   not tuned away). It is pinned before the fresh block is read and does not move after. The spend row of
   every batch carries the draws used and the candidates refused. A run that ends because the source
   could not fill a batch inside the cap gets its OWN disposition name, **"source exhausted"**, distinct
   from the plain UNSOLVED pause and from "blocked by retention". Not built (it lands with the assertion).
6. **Owed scale row (dated 2026-12-05):** the commit copies the WHOLE learner at every commit. At the
   target scale that is not affordable; the owed form is "copy only what the trial touches" (the rows and
   outputs a deposit can move, and the trial's units). Owed before the port; logged in BATTERY-OWED-PR23.
7. **Pending with the reviewers at 17:17Z, since signed (relay 17:19Z): the early stop** (two refused
   trials in a row end the run as "blocked by retention"). It changes the loop's stop rule, so it is
   written first as a dated pre-data amendment in g3-growth-loop.md (amendment (i)) and is built only after
   both reviewers confirm that text.

Reds added (`tests/test_one_grower_retention.py`, now 15): solved-but-refused leaves no attempt, save or
sink; a held read raises mid-trial and works at the pose and after the run, and `blocked_by_retention` is
False at each mid-run point; an unfinished trial is retired at the next pose (and a learner holding its
units is refused, and a second restart adds nothing); a refusal cut after three of nine retire rows is
finished at the next pose.

## 26. The admission assertion, built (2026-12-05; pins of section 24, cap of section 25 point 5)

`growth_campaign.silent_source(source, arm, held_texts, draws=SILENT_DRAWS)` wraps any source. A candidate
passes iff it has no crossing inside its window on ANY held text (the port's own `latency`, the learner's
tau; held texts only, never their labels). It runs inside the source call, so before any birth row: a
refused candidate leaves no permanent row. A batch is exactly nine passing units. **Author's choice, stated:**
the batch keeps 2.7's composition, eight excitatory units and the one inhibitory unit last, so a batch is
the first eight passing excitatory candidates and the first passing inhibitory one; with one inhibitory
candidate per draw, four draws give four inhibitory candidates, and a batch can fail on that slot alone.
Passing candidates beyond the nine are dropped (counted as drawn, not as refused). Cost: every candidate
drawn pays the inner source's search plus one evaluation per held text. `SILENT_DRAWS = 4` (36 candidates),
declared, dated, provisional.

The loop: a source may return a third member, its report; `Ledger.record_spend` carries it on the spend
row (`draws`, `candidates`, `refused`, and `exhausted` on a miss); no rule reads those fields. A batch that
cannot be filled admits nothing and pays (a spend row with 0 units). When a run ends UNSOLVED after the
source had no batch to give, `Grower.run` writes one row, kind `taught_source_exhausted`, disposition
**"source exhausted"**, with the report. This holds for every taught problem run through the grower, with
or without held problems. Reds (2): nine silent units admitted with the paid counts on the spend row; an
unfillable batch admits nothing, pays, ends "source exhausted" and does not read "blocked by retention".
Not built: its caller in `run_arm` (the fresh-block plan's runner).

## 27. Amendment (i) as built, and the reviewers' findings on a883cba8 (relay 2026-12-05 17:26Z)

**The early stop (g3-growth-loop.md amendment (i) r2).** `grower.REFUSED_IN_A_ROW = 2`. The commit counts
retention-refused trials per run and in a row (back to zero at a commit and at the start of every run; an
attempt-only refused trial counts; a crash-rule row is written at a pose and never counts). At two in a
row it sets `GrowthLoop.stop` and the loop pauses UNSOLVED. `Grower.run` then writes the ONE disposition
row, kind `taught_blocked` (`disposition`, `refused_trials`, `budget_unspent`), in both cases: the early
stop, and a run that ended paused on a refused trial without two in a row. `blocked_by_retention` reads
that row and nothing else: True while no commit follows it. **Disclosed:** the row is written after the
pause row, so a crash between the two leaves a paused problem with no disposition row (it then reads
"not blocked"; the trial rows still show what happened).

**G1 (A): a re-pose may name MORE held problems, never fewer.** The first pose row is still written once.
A later pose that names every recorded held problem and others appends one row, kind `taught_held_added`,
with the added problems' baselines (read at that pose); recorded baselines stay in force and are checked
first (a lower read refuses before anything is written). Naming fewer is refused. A problem first posed
with no held problem may be re-posed with some (a superset of none). Crash safety reads the added row as
the start of held posing: births before it are not an unfinished trial.

**B's two.** `_finish_trials` resets its pending list at the pose row. `read_held` is a convention, not
enforced (section 25 point 1 reworded).

**Tests changed because the rule changed (stated in (i) line 7 before the code):** the natural fixture
reads two refused trials, 18 units born and retired, 40 epochs taught and undone (five, 45, 100 under the
old stop rule); three scripted reds read two where they read five. New reds: a commit between refusals
resets the count and the run still ends with its one disposition row (three refusals, two commits, 45
units); an attempt-only refused trial counts; the superset re-pose each way; a crash-rule row then a pause
is not "blocked". The file now holds 20.

## 28. Closing items on a968a63d (A and B confirmed it as built; relay 2026-12-05 17:38Z), built

1. **A held loop runs only through `Grower.run`** (B). `pose_arm(held=)` returns a loop whose own `run()`
   is refused unless the grower is running it, so the per-run count and the disposition row cannot be
   skipped by a runner written like today's arm runner (which calls the loop directly; it passes no
   `held=`, so it is unchanged). Red.
2. **A disposition row cut short is written at the next pose** (A's stricter line). `_finish_blocked`:
   if the problem's latest run ended paused and its last word is a retention-refused trial with no
   `taught_blocked` row after it, the row is written from that run's own rows (`refused_trials` counted
   since its run row; `written_at: next pose`). A second restart adds nothing. Red.
3. **One list for `held=` and the assertion** (both). `growth_campaign.held_reads(held_arms)` builds
   `held=`; `silent_source(source, arm, held_arms)` takes the same list and checks every taught text of
   every held arm. Red: a candidate that fires only on the second held problem's text is refused; the
   inhibitory one too. Dated line: before the multi-problem port, this check moves to the GROWER side
   (the grower, not the caller's source, refuses a unit that fires on a held text). Not built.
4. **`blocked_by_retention` is the disposition of the problem's LATEST run** (B): False during any run
   (also a later one), after a later run's run row, and after a commit. Whether a problem EVER ended
   blocked (beta's baseline) is the presence of the row.
5. **The assertion's report is split by sign** (ruling 1): `excitatory` and `inhibitory`, each
   `{drawn, refused}`, and on a miss `short` names the slot(s) that ran short; the same fields ride on
   the "source exhausted" row.

The retention file now holds 23 tests.

## 29. The held runner and cell (a)'s source (plan blocking items 4 and 5), built 2026-12-05

**`growth_campaign.run_held_arm(cell, arm, ledger, held_arms, ...)`**, cells `C1`, `F`, `a`. One (seed,
cell) run of the TARGETED arm on a learner that already holds the solved problems of `held_arms` (arms on
the SAME learner; anything else is refused). By construction: `held=` is `held_reads(held_arms)`, the
assertion's texts are the same list, `report=` is the arm's commit report, and the loop runs through
`Grower.run`. C1 = no candidate rule; F = the assertion over the plain trace-trained source; (a) = the
assertion over the masked source. It returns `run_arm`'s outcome plus `blocked_by_retention`,
`source_exhausted`, held items lost per held problem at the end, and for (a) the lines masked and how
many of them are the second problem's OWN word lines (a cost of the mask, reported, not hidden).
`run_arm` itself is unchanged.

**Cell (a)'s source: `targeted_source(masked=)` with `held_early_lines(arm, held_arms)`.** The masked
lines are every line that spikes inside a unit's window (12) on any taught text of any held problem: the
held texts' own word lines and the lowest-index silent lines. **Author's reading of "trained with input
weights masked", for A and B:** each candidate is trace-trained as today, its weights on the masked lines
are then set to zero BEFORE it is scored, so selection and admission see the masked unit (the training
rule itself is not changed; no new learning verb). A unit that is zero on all those lines cannot cross on
a held text, so in (a) the assertion refuses nothing and any difference between F and (a) is the cost or
gain of the mask, not of refusals. Default `masked=()` changes nothing (red).

**Not built, and why.** The fixture-side own-lines readout switch and cell T's switch as loop cells
(next). The campaign driver over the block (prints the block and amendment (i)'s built sha, 5df1e388,
before the first row). **Cell (b), negatives: PROPOSED, not built.** The trace rule has no notion of a
negative, so (b) needs a new update. Proposal for A and B: after each training epoch, for every held text
on which the candidate crosses inside its window, dW_i = -eta x e_i on that text's trace (push the drive
down on the lines that made it cross); label-free, the held text's label never read. That is a new
learning rule (it needs its own gradient-claim declaration), so it is not written until they confirm the
rule's text. (b) is report-only and runs last, so it blocks nothing.

Reds: C1 through the runner ends blocked with its one disposition row and the held problem intact; held
arms on another learner and an unknown cell are refused; the mask is exactly the early lines, masked
units pass the assertion with zero refused, the default source is unchanged; the retention block and the
confirmatory block admit none of each other's seeds, and 9600-9607 is unregistered.

## 30. Reviewers' corrections on 2c9607d6 (relay 2026-12-05 17:50Z), built; cell (b); the driver

A and B confirmed the runner and the closing items. Corrections folded:

1. **F, (a), (b) and L are only those cells with the own-lines readout switch ON** (B). The switch is
   fixture-side (it patches one learner object and marks it). `run_held_arm` refuses those cells on a
   learner without it and refuses C1 on a learner with it; the outcome carries `own_lines_switch`. Red.
2. **Cell (a) masks DURING training** (both; section 29's post-hoc reading is withdrawn).
   `trace_train(masked=)`: the masked lines are zero at the first step and take no update, a fixed input
   mask on the same rule (no new learning verb; the declaration says so). Post-hoc zeroing would leave the
   threshold where full-input training put it. Red: the masked source's rows differ from the plain
   source's rows zeroed afterwards.
3. **Cell (a)'s mask is the silent tie (filler) lines only** (both). `held_filler_lines`: lines silent in a
   held text that still spike inside a unit's window there, minus every held word line. Held word lines
   stay open, so reuse stays possible and the assertion still has work to do in (a); section 29's
   "refuses nothing" red is gone. The outcome reports the held word lines inside the window and how many
   of the second problem's own word lines the mask covers. `held_early_lines` (the wide set) is now only
   cell L's confinement.
4. **Cell (b), built on the confirmed text with its pins.** `trace_train(negatives=)`: after each epoch,
   over the held texts in the list's fixed order, on every text the candidate crosses inside its window,
   dW_i = -eta x e_i at its crossing step, with the trace rule's own eta (no new value, no search). The
   negatives are rank codes of TEXTS; a held label is never read (red: a held arm whose labels raise).
   The assertion still runs afterwards. Every negative pass of every candidate is counted in the search
   cost on the spend row (red). The gradient-claim declaration calls it a local heuristic and says it is
   not a gradient of any stated objective. Report-only, last of the adoption-side cells.

**The driver: `evidence/retention_fresh_block_1205.py`** (pre-data; pushed before any row). Cells in the
plan's order C0, C1, F, a, P, b, L, T; one row per (seed, cell) appended, a finished (seed, cell) skipped.
It refuses the block without the written go (`preflight`) and prints, before the first row, the block,
the board line and sha, amendment (i)'s built sha (5df1e388), the stop rule and the draw cap. The two
fixture switches live there: `own_lines` (the fixture's e.active, now resolving the stack at call time so
it survives a restore), switched on AFTER the held problem is solved; `silent_unread` (cell T), on from
the learner's construction, so the held problem is solved on that reader too. A cell whose learner does
not solve the held problem writes an "unread" row. Report-only reads per row: held items wrong at every
epoch end inside a trial, the commit rows' reads, refused trials, draws by sign, units born, retired and
kept. **Author's choices, stated for A and B:** the admission is the tests' fixture placement (site and
fixture density; map positions are provisional and have no consumer); P is "(a) on the posed door's
class", so it gets the own-lines switch without a stack; T is C1 with no own-lines switch.

**Smoke, disclosed.** Each cell was run once on fixture seed 9950 (the 9900-9999 family) at 3 epochs per
attempt to see that it runs; the printed rows were looked at for shape, nothing was kept or tuned, and
no setting above was chosen from them. Two things seen there are worth saying before the block is read:
in F the inhibitory slot ran short on the second batch ("source exhausted", short = inhibitory), which is
the limit ruling 1 asked to be visible; and P's learner did not solve the held problem (an "unread" row),
as in the fixture.
A third thing seen in the same smoke, for the reviewers before the block is read: on fixture seed 9950
the (a) row and the L row were IDENTICAL in every read (same commits, same counts), with (a) masking 10
lines and L 41, one of the second problem's own word lines inside both masks, and 4 held word lines in
the window. On a pair that shares no word, a candidate trained on c1d's texts gets no trace on any line
outside c1d's own early lines, so the lines L closes and (a) leaves open carry only the untouched
initial weight. That is the plan's own statement (a tie on this pair says nothing), now with its
mechanism; it is one fixture seed at 3 epochs, not a reading.

## 31. Additions before the block is read (A and B confirmed fc173e80 and the four choices; relay 17:57Z)

Written into the plan's section 8a (f): the unread-seed rule as merged at 17:58Z (the retention half is
read only when all 8 seeds are read in the cell, else UNREAD; an unread seed is missing and never replaced
from the reserve; the learning half is paired on seeds readable in both the cell and C0, count stated, at
least 6 or unread); every row carries the PROVISIONAL mark of its fixture placement (B); the
masked word is **cog** (R1 distractor, line 8; the mask of (a) is lines 0 to 9 on every seed; the four
deciding words awl, bat, bee, bun are open in (a) and L); the report-only cell C0s (c1d alone with the
own-lines switch on) added to the driver, last in the order. Cap 36 and the adoption order are unchanged.

## 32. DESIGN LINES, not built: the fork as a real object, and the assertion on the grower's side (for reviewers A and B)

Both carry dated lines (sections 25 and 28): they must exist before the multi-problem port and before
anything of this runs on a Brain. Nothing below is code. Six questions at the end.

**What is wrong with today's form.** The trial runs IN PLACE on the one learner. The committed state is
a snapshot nobody reads; "held problems are served from the last committed state" holds only because
nothing else reads during a trial (`read_held` is a convention). A refused trial needs a restore, and a
restore that fails is a VOID home.

**Proposed shape: the trial runs on a COPY; the committed learner is never written before a commit.**
1. `Grower` holds, per held-posed problem, one committed learner (the object every held arm and every
   outside reader already holds) and, while a trial is open, one trial learner (a copy of it).
2. Admit and teaching go to the trial learner only. The arm teaches through the fork, not through its
   own `learner` attribute; its schedule and its counters stay one (epochs taught in a refused trial stay
   spent, as today).
3. Held reads from anyone else read the committed learner BY CONSTRUCTION: it is the object they hold,
   and a trial cannot have touched it. `read_held` and the trial-open flag go away.
4. The commit's own read is the one read of the trial learner: every held problem item by item, zero
   lost against the pose's baseline, plus guard 2. Pass = the trial learner's state is put into the
   committed learner in place (one assignment pass; callers keep their object) and the `taught_commit`
   row is written. Refused = the trial learner is dropped, the trial row and retire rows are written;
   NOTHING is restored, because nothing committed was written.
5. So the "restore failed" VOID case cannot occur on this path. VOID stays for guard 2 and for a learner
   that cannot be copied (refused at the pose, before any birth row, instead of at the first loss).
6. Crash inside a trial: the committed learner in memory is untouched; the ledger side is section 25's
   `_finish_trials`, unchanged.

**What the fork copies (the owed scale row).** Read from the code, a taught trial can write: the frozen
row of each label neuron that takes a deposit (and that neuron's trace fields), the stack's state for
those neurons (short-term, homeostatic, consolidation cascade and reference weights), and the output
synapses of every active unit that crosses on a taught text (old units too: outputs are not frozen at a
solve yet; the port default will freeze them). On the arm path that is nearly the whole learned state
(nine label neurons), so the first build copies the whole learner, as today. The interface is written so
the body can change without its callers: `fork.committed`, `fork.trial`, `fork.commit()`,
`fork.discard()`. The scale form is copy-on-first-write per row ("label row + its stack state" and "unit
output row"), which needs the port's row identities; it is owed WITH the port, not before it.

**The assertion on the grower's side.** Today the source wrapper (`silent_source`) refuses candidates;
the grower trusts its caller. Proposed: the held problems are given to `pose_arm` as OBJECTS that carry
both the read and the texts (`held={problem_id: held_arm}`; `held_reads` goes away), and the learner
adapter answers `crosses(unit, text)`. The grower's own admission step then checks every unit of every
batch against every held text BEFORE any birth row. The source wrapper stays where the draws are counted
and the batch of nine is formed (pins and cap unchanged); the grower's check is the binding backstop: if
it ever fires, the batch is refused whole, no birth row is written, search is paid, and the run ends
with an error naming the unit, because a source that passed a firing unit is a bug, not a disposition.

**On a Brain (read from the code, nothing run).** The posed path already stages: `PosedActor.admitted`
and `retired` return a staged actor and the Brain applies it through `_g9_apply_source`; each actor owns
its own learner. So on a Brain the trial copy should BE a staged actor (taught off the published one,
published at commit), not a second mechanism. Whether teaching can run on a staged actor today is the
posed_problem holder's to say; this note asks, it does not assume.

**Questions for A and B.**
1. Trial-on-a-copy as above, or keep in-place with an undo log of first-write pre-images (cheaper at
   scale, but held reads during a trial must then read through the log)? Recommended: the copy now, the
   row-wise form with the port.
2. `held=` changes from read functions to held-arm objects (read + texts), which changes the confirmed
   `pose_arm` call. Acceptable?
3. With no restore, is "VOID only for guard 2 or an uncopyable learner" the right closing set?
4. The grower-side check as a backstop over the counting source wrapper, or the whole draw loop moved
   into the grower (the grower then owns the cap and the "source exhausted" ending)?
5. A learner that cannot be copied is refused at the pose. Today the Brain adapter's case ("cannot
   restore and lost nothing is committed as it is") is allowed on paper while the live path is refused.
   Under this design that allowance is removed. Agreed?
6. The baseline stays the pose's recorded one; the commit never raises it when a held problem reads
   better. Keep (a later loss of a gained item is then not a loss), or ratchet the baseline up at each
   commit (stricter never-forget, but one more row per commit)?

## 33. The sequence runner holds the first problem by construction (section 25 point 3), built 2026-12-05

`growth_campaign.sequence_outcome`: when the second arm carries the first arm's learner, the second run
goes through `run_held_arm("C1", second_arm, ledger, [first_arm])`, so the retention commit, the early
stop and the disposition rows are in force without the caller asking; a second arm on its own learner
runs through `run_arm` as before. Red, with the runs stubbed. **Limit, stated:** the grown port holds one
problem, so a second `ArmLearner` on a learner whose first problem solved WITH grown units is still
refused at its construction. Amendment (h)'s carried check is therefore wired in the runner but stays
BLOCKED on the multi-problem port ((h) lines 5 and 8); no carried reading exists. `run_arm` itself takes
one arm and knows no chain; a caller that grows on a learner holding solved problems uses
`run_held_arm`.

## 34. The trial fork, AS BUILT on the arm path (section 32 as decided by A and B, 18:04Z to 18:08Z), 2026-12-05

Section 32's design was merged and signed by reviewers A and B (eight points), and both accepted the
codec form of "explicit state copy" with six conditions (relay 18:08Z). This section is what the code
does. **Arm path only. NO PORT OR BRAIN USE on this whole-copy form (dated 2026-12-05).**

**The fork** (`growth_campaign.TrialFork`, driven through `ArmLearner.trial_probe / trial_open /
trial_fault / trial_commit / trial_discard`): `committed` is the learner every caller holds. `open`
makes `trial`, a detached deep copy, checked equal to the committed learner under the learner's own
codec (`_snapshot`: checkpoint tree plus the lake-derived cache) and on the uncoded attributes. Admit and
teaching go to the trial only (the arm's `learner` and its reader are pointed at it while it is open).
`commit` puts the trial's coded state into the committed learner in place through `_restore_snapshot`
and checks the two then read equal; `discard` drops the copy. There is no restore anywhere.

**What a trial may write** is exactly what the codec and its cache carry. `TrialFork.fault()` names any
other write, on either side: the committed learner's coded digest changed; the committed learner's
uncoded attributes changed; the trial's uncoded attributes changed; the trial gained a sink.
- The uncoded attributes are a CLOSED list, `growth_campaign.FORK_FIXED` (`unit_roles`,
  `_effect_depth`, `_hydrated`, `_hydration_count`, `_hydration_refusals`): the codec's own left-out set
  minus the two sinks and the three cache members the snapshot carries. The codec carries every
  attribute it does not name as left out, so a new plain attribute is coded; a learner with a left-out
  attribute that is not on the list, or with any attribute the codec cannot carry, is refused (B).
- They are compared at open (the probe) and at the commit's check, on both sides (A).
- A learner with any sink set is refused: teaching on a copy would bypass it.
- **Random stream (B):** the learner's stream is in the codec. A commit carries the trial's stream
  position into the committed learner; a discard leaves the committed one where it was. The arm's
  teaching schedule and its counters are the arm's, not the learner's: epochs taught in a discarded
  trial stay spent, as before.

**Order at a commit** (`Grower._guard_retention`): (1) the fork's own check, BEFORE the commit row and
before any write to the committed learner (B: a difference is a refused commit with nothing changed);
(2) the item-by-item read of every held problem ON THE TRIAL against the pose's baseline; (3) the
`taught_commit` row; (4) the state goes in; the loop's save-on-solve and attempt row come only after.
- Zero loss: commit. A held item lost: the copy is dropped, `taught_trial_refused` row, retire rows,
  the problem stays open (amendment (i) counts it).
- **VOID set** (`rolled_back: false`, the whole grower closes): guard 2 where the learner cannot put a
  segment back; the committed learner changed during a trial ("taught trial fork"); the commit pass
  failed after its row was written ("taught commit"). "Failed restore" is gone with the restore.
- A trial that wrote outside the codec while the committed learner is untouched: the copy is dropped,
  one `taught_trial_refused` row with reason "trial fork: ...", retire rows, and the run RAISES. Not
  VOID, not counted toward amendment (i)'s two in a row. (My reading of A's "raises" with B's "refused
  commit with nothing changed"; for the reviewers' read.)
- A run that raises mid-trial drops the copy on its way out; the ledger side is the existing crash
  rule at the next pose (`_finish_trials`).

**Uncopyable learner (point 3):** `pose_arm(held=)` refuses, before any row, a learner without the
trial methods or whose probe fails. The "cannot restore, lost nothing, committed as is" allowance is
removed.

**Held problems (point 4):** `grower.Held(read, texts)`: `read(state)` gives item by item which taught
items that learner state reads right; `texts` are the texts every new unit must be silent on. No
instrument class is named in the grower. `read_held`, the trial-open flag and the snapshot are deleted:
anyone holding the committed learner reads the last committed state by construction.

**Backstop (point 5):** inside the grower's admission wrapper, before the ticket and before any birth
row, every unit of the batch is checked against every held text with the adapter's ONE test
(`ArmLearner.crosses`); `silent_source` calls the same method. A fire writes one durable
`taught_backstop` row (problem, unit id, held problem, text index) and refuses the admission. The
source keeps the draws and the cap on the arm path. **Dated line: on a Brain the pose applies the
counting wrapper itself (governed side); not built.**
- **Cell C1, said plainly:** C1 is the plan's route control and its units are meant to cross. It names
  its held problem with NO texts (`held_reads(..., silent=False)`), so the retention read binds and no
  silent check runs. Every other held cell passes the texts. The pose row does not record which form was
  used; the cell does. (For the reviewers: is a field on the pose row wanted?)

**Baseline (point 6):** the pose's recorded baseline binds and is never raised by a commit. Each commit
row carries `held_gained` (items wrong at the baseline, right now) and `held_gained_then_lost` (items
that were gained at an earlier commit of this grower's memory and read wrong now), report only. **Dated
line: a held problem's baseline rises only when that problem itself is taught or solved again and
commits, by a dated row; not built.** The gained set lives in the grower's memory, so after a restart
"gained then lost" starts empty (report only; said here).

**Fixture switches (A+B 18:08Z):** the driver's `own_lines` and `silent_unread` put a subclass on the
ONE learner object (same name and module as the base, so the codec names the base), never on the base
class. The copy keeps the object's class, so the switch is on the trial as on the committed learner, and
the runner's switch check (a class attribute) reads the same on both. `own_lines` keeps its one-turn
scratch (which lines the taught stimulus used) in a table keyed by learner object, outside the learner.
The driver's report-only "held items wrong at each epoch end" now reads the trial's state.

**Reds** (tests/test_one_grower_retention.py, 39 tests): the committed digest and random stream are
unchanged by a trial and after a discard; a commit carries state and stream; a trial then committed
equals the same teaching in place; nothing mutable on the closed list is shared by reference; faults
named on both sides; the closed list; sinks refused; uncopyable refused at the pose with no row; commit
pass failed = VOID with its commit row present; committed-side write = VOID with no commit row;
trial-side write = dropped and raised; backstop before any birth row, on a double and on the real arm
with the wrapper counted calling the same method; gained and gained-then-lost on the commit row; a plain
learner built after a switched one equals one built before; the switch on the trial copy.

**Not built, owed before the port's first Brain use (dated 2026-12-05):**
1. Atomic commit and a written crash rule for "commit row exists, state not saved" (point 2).
2. The scale row (point 7): overlay or copy-on-first-write of touched rows, and an index by input line
   for the grower-side check. The whole copy costs one learner copy per trial and two digests per commit.
3. **The Brain form has a named gap (posed path owner's answer, relayed 18:11Z, from reading
   posed_problem.py and brain.py at f4665c2b, nothing run): a staged posed actor CANNOT be taught as a
   trial today.** Every op is append-first (the immortal event is written before the effect, and restart
   replay rebuilds dropped state); staging exists only inside one event; rollback is one event's failure
   path and closes the all-learning latch after an admitted append; admission needs real immortal birth
   rows and spends a ticket, so a refused trial would leave births with no spend row and the reconcile
   refuses that problem. Smallest change named by the owner: an off-journal trial entry that deep-copies
   the committed actor, runs the effect on the copy with no append, and on commit writes the trial's
   admit and teach events through the normal path and installs; it needs trial units that are not lake
   births until commit, or an abandon row the reconcile accepts. A commit must go through events. Not
   checked: whether a teach on a copy drives anything shared through the reservoir. PR 19 6.10's
   sequence limits apply to a trial copy too. Point 8 of section 32 stands as a requirement; this is
   what is missing for it.
4. First Brain use of the fork is Luan's own yes.

**Smoke only (seed 9950, 3 epochs, nothing tuned, nothing read from 9440-9455):** cells C1, F, a and T
run end to end through the fork.

## 35. Folds on the fork as built (A and B confirmed 32c2c732 against the signed text; relay 2026-12-05 18:22Z)

Both read `TrialFork` and the grower's commit path; tests, driver change and section 34 were not read;
nothing was run by them. Four folds, built:
1. **A trial that wrote outside the codec, committed learner untouched: right as built** (copy dropped,
   trial row and retire rows, raise; not VOID; not counted toward the two-refusals stop). It is a BUILD
   FAULT: on the fresh block that run is a crashed row, the cell unread for that seed, missing and never
   replaced (plan 8a (h)).
2. **The switch-off of the silent check is by name and recorded.** `Held(read, texts,
   assert_silent=True)`; with the assertion on, an empty text list is refused at the pose (an empty list
   never switches the backstop off). `assert_silent=False` is the named switch-off; the runner passes it
   for C1 only (`held_reads(silent=False)`). The pose row carries `held_assert` {held problem: in force},
   a `taught_held_added` row carries it for the problems it adds, and a re-pose that names a held problem
   with the other value is refused. **Dated line (2026-12-05): on a Brain a held pose without the
   assertion is refused; the switch-off is for an instrument's control cell only. Not built (no Brain
   form exists).**
3. **Gained items are rebuilt at the pose** from this problem's commit rows (`held_gained` and
   `held_gained_then_lost`), so "gained then lost" no longer starts empty after a restart. Report only.
4. **A run that raised mid-trial (A, low):** the copy is dropped and the grower refuses any further run
   of that problem until it is posed again on a grower opened over the ledger; that pose finishes the
   trial's rows (`_finish_trials`: one trial row, retire rows). The cleanup itself writes no row (the
   ledger may be what raised).

Reds added (41 tests in the file). The Brain gap of section 34 item 3 stays a named blocker before any
Brain use.

**Section 35, addendum (A and B both confirmed 6dcb8a8a; B's findings, relay 18:28Z, built):** the driver
now writes the crashed row itself per (seed, cell) and carries on, so a relaunch cannot re-run it (red,
runs stubbed); plan 8a (h) names cell T beside C1 (T runs C1's path, silent check off); the mid-trial
fault flag is set before the copy is dropped; the re-pose refusal names every changed held problem.

## 36. Readout widening law R1 and R4, the growth loop's side, built on test doubles (2026-12-05)

Source: Phase B's handoff note (docs/handoff/phase-b/R1-R3-R4-HANDOFF-1205.md on
claude/project-thread-mk8trc at c214b1dc) and the posed path owner's proposed signatures (relay 18:24Z).
The posed side (the ops, their validation, effect and replay, `PosedActor.read_held`, the line map) is the
steps 6-8 thread's and does not exist on this base. Nothing here was run against a Brain.

- **R1, the solve.** `GrowthLoop._attempt` tells the learner's adapter (`on_solved()`, optional) after the
  ledger's SOLVED row and the save row are durable and before the sink. `GrowthLoop.run` on a problem the
  ledger already reads SOLVED tells it again and teaches nothing (a crash between the ledger row and the
  posed event; the event is idempotent on the posed side: equal map = no-op, different map refuses).
  `CanonicalGrowthAdapter.on_solved` calls `growth_loop.emit_solved(owner, pid)`, which appends ONE posed
  event `{"op": "solved", "problem_id"}` through the owner's common writer. It carries no line map: the
  actor stamps its own map, t_post and rank-rule version when it applies the event.
- **The emit is OFF until the posed side declares the op.** `emit_solved` reads
  `posed_problem.LINE_SET_OPS` and emits only when "solved" is in it; on this base the name does not
  exist, so nothing is emitted (the op would be refused by the posed source's validation). The steps 6-8
  thread declares `LINE_SET_OPS = ("solved", "reopen")` in the commit that builds the ops; the red here
  covers both states. The arm path (`ArmLearner`) has no `on_solved` and emits nothing.
- **Reopen: NOT built, and my earlier answer is corrected.** The loop has no route that teaches a SOLVED
  taught problem again: `run` returns at once on a closed problem, and `Ledger.new_teaching` (which has no
  taught caller in src) leaves a SOLVED state SOLVED and closed. So nothing in the loop can emit "reopen"
  today; the posed side's refusal of a teach on a solved actor is the whole rule. A reopen route would be
  a new loop feature with its own design (budget, k_max, the held read at the reopen).
- **R4, the held read.** `growth_loop.held_items(owner, problem, seed, *, pool=None)` returns one bool per
  taught episode of the problem's first teach epoch, in teach order (answer == the probe's taught label),
  through `PosedActor.read_held(turns, pool=pool)`; `pool=None` is the live reservoir, forked by the
  actor. `CanonicalGrowthAdapter.held_items(*, pool=None)` is the same for the adapter's own problem. A
  module-level function, because a leave reads every solved problem, frozen learners included, and those
  have no bound adapter. Arm-path learners read text lines, not the pool, and are not part of this read.
- **R3, the owner mask: NOT built.** The line map is stamped by the actor at the solve, and the posed
  side refuses a map holding a unit whose owner is the reader's own problem. What the adapter's
  projection (the feed columns and return rows it appends at an admit) must mask is not stated precisely
  enough to build without guessing; asked.

Reds: tests/test_growth_loop.py (three, on doubles). Gates run: dormancy, method dormancy.

## 37. Admitted-unit counts beside every contrast (g3-growth-loop.md addendum (g) r2, A's fold), built 2026-12-05

Disclosure only; no score, penalty or statistic reads it. Every arm outcome (`run_arm`, `run_held_arm`,
`presized_outcome`) now carries `admitted`: the units in the arm's segment at its terminal turn, solved
or not (INCUMBENT 0; a presized arm, which is constructed and never admitted, the units its last network
carried). `primary` reports, per contrast, each arm's per-seed counts and `comparator_admitted_more`
(the comparison arm's total against TARGETED's; None where an outcome carries no count), so a MET over a
comparator that admitted more units is worded "better than that arm". Red: the verdict, both contrasts'
statistics and the solve rates are identical with and without the counts. On the retention cells a
refused trial's units are retired, so `admitted` there is the units kept; born and retired counts are on
the driver's row.

**Sections 36 and 37, folds (A and B confirmed 4d7dde13, 6832ade5 and cfdacca4; relay 18:37Z), built:**
`presized_outcome` refuses a budget below one batch by name (an empty size grid has no count);
`emit_solved` emits only while the actor's reader holds no line map (a SOLVED problem run again adds no
second row; the posed half is the steps 6-8 thread's); the switched-off emit and `held_items` carry a
dated P3 row beside the code (owner of the wire: steps 6-8; dated 2026-12-05, expires 2026-12-31); the
retention driver runs one smoke run outside the block (9950, cell a, 3 epochs) before any block seed
and stops if it raises (plan 8a (i)).

## 38. The solve snapshot is the held baseline (A and B, BUILD NOW on fixtures, relay 2026-12-06 00:39Z)

Finding (reviewer A, from a G10 fixture arm; read-only check on this branch, answered 00:37Z): the held baseline
was read at the NEXT problem's pose (grower.py `pose_arm`), not at the solve, so any weight-moving step between
a solve and the next pose would have been absorbed into the baseline. No such step runs on the G3 path today;
nothing enforced it.

Built:
- `GrowthLoop.on_solve` (set by the grower when the learner offers `held_read` and `held_digest`): called once a
  solve is final (after the commit, if a trial was open) and BEFORE the attempt row that makes the problem SOLVED.
- `Grower._solve_snapshot` writes one `taught_solve_snapshot` row: `items` (the per-item read of the problem's
  taught items), `reader` (`SOLVE_SNAPSHOT_READER`), `digest` (the learner's digest under the trial fork's codec,
  `ArmLearner.held_digest`). The digest is taken before and after the read; a read that moved the learner raises.
- `pose_arm(held=)`: for each held problem with a snapshot, every item right in the snapshot must read right at
  the pose, else TaughtRefused naming the problem and the items, before any row. The snapshot IS the baseline
  (B): the pose row's `held` holds it and every commit compares against it item by item; the read at the pose is
  only a check. Items gained are fine. The pose row records `held_baseline_source` per held problem.
- No snapshot for a held problem (solved before this build, or solved off the loop, e.g. by `attempt` directly
  as the older fixtures do): today's pose read stays the baseline, marked "pose read (no solve snapshot)" in the
  pose row. Reviewers may rule this a refusal instead.

Which read (A: same h.read path as today's baseline; B: the solve's own stabilizing read). They are NOT the same
read here: the solve's stabilizing read is the VALIDATION split's reads (`ArmLearner._validation_solved`), while
the held baseline and every commit read the TAUGHT items (`ArmLearner.held_read`). Used: `held_read` (A's form),
because the snapshot must be compared item by item with the pose read and the commit reads, which are over the
taught items; validation items cannot be compared with them. Learning off, taken on the committed learner at the
solve with no step in between (digest red). The reviewers settle it at the build sha.

Reds (tests/test_g3_solve_snapshot.py, dev seed 9000): one snapshot row per solve with reader + digest equal to
the learner's digest at the solve and items equal to the read; the snapshot is the pose row's baseline; a planted
teach between run_arm(problem 1) and pose_arm(problem 2) that flips a held item is refused at the pose with no
pose row; MUTATION: with the snapshot removed the same flip passes the guard (the flipped item enters the
baseline); a snapshot read that moves the learner raises.

DATED LINE (A, 2026-12-06): the extended solve row is new row content in the grower ledger; on the real lake it
rides with Luan's yes on opening live growth, beside the legacy migration, and must NOT ship to the live path
quietly (pose_arm still refuses the live home). The posed path's retire "before" (brain.py, retire binding
read) is NOT in this build: a separate owner item on the posed path / port with the same rule.

### 38a. Folds (A+B confirmed 98f55b5a, held_read on the taught items ACCEPTED; B's validation-read form losing)

- (B, medium; CORRECTED 01:07Z, see the last line of 38a) Baseline = per-item OR of every snapshot of the problem since its last `unit_retire` row
  (`Grower._solve_snapshots`), so a later solve with an item read wrong never lowers it; snapshots of different
  lengths are refused. Red: a second solve drops an item and the next pose refuses it.
- (B, pin) `on_solve` runs after `_guard_retention`, i.e. after the commit. That is right here ONLY because the
  commit keeps or discards the trial and runs no weight-moving step (TrialFork.commit copies the trial's coded
  state in and checks the digest). Red: the snapshot's digest equals the digest of the trial state on which
  `solved` was read (and the committed learner's after).
- No-snapshot case (F, union of A and B): the marked fallback (today's pose read) applies only to problems solved
  before this build or off the loop; each is named and counted in the pose row (`held_no_snapshot`) and in
  run_held_arm's outcome. A problem posed by this build (its pose row carries `solve_snapshot`) that SOLVED on
  the loop with no snapshot is a FAULT, refused by name ("learner that writes no solve snapshot" / "solve
  snapshot is missing"). `pose_arm(claimed=True)` / `run_held_arm(claimed=True)` refuses any held problem
  without a snapshot (covers a learner without held_read/held_digest). The fallback stays for dev and fixture
  runs and pre-build ledgers. Mutation red now removes the mechanism (snapshot rows and the fault check).
- OWED (driver): retention_fresh_block_1205.py's block run must pass claimed=True and solve its first problem on
  the loop (run_arm) before any block seed; today it solves it with `attempt` (off the loop) and would refuse.
  A (2026-12-06 01:07Z): this driver change is done BEFORE the retention fresh block runs (a gate on that run,
  not a follow-up); it changes how the first problem is solved, so it goes to A+B as its own change first.
- CORRECTION (B, 2026-12-06 01:07Z): NO reset on `unit_retire`. On a taught problem those rows are written only
  for trial units refused, rolled back or left unfinished (never committed, so in no snapshot); resetting on them
  reopened the path (solved -> a refused trial -> weaker re-solve accepted). The OR runs over EVERY snapshot of
  the problem. A retire of COMMITTED units, once built (the posed-path retire item), resets by its own row kind.
  Red: test_a_refused_trials_retire_rows_do_not_reset_the_baseline.

### 38b. The retention fresh-block driver change (the gate A set on 01:07Z), built 2026-12-06, for A and B

Built as a DIFFERENT form from the owed line's "solve its first problem on the loop", for the reviewers to rule:
the plan solves the held problem with `first.attempt(400)`. Moving that solve onto the loop (run_arm / pose_arm)
changes the plan's procedure: GrowthLoop.run diagnoses before its first attempt and, on a growth kind, tries to
GROW the held problem first (and a held problem with grown units is then refused by the second ArmLearner, the
one-problem port rule). So the driver keeps the plan's attempt(400) and writes the snapshot AT that solve:
- `Grower.snapshot_off_loop_solve(learner, problem_id)`: same row, read and digest as a loop solve, with
  `route: "off-loop attempt"`; refused on the live home and unless the arm's last attempt is a solve. Called by
  the driver right after `attempt(400)` returns True, before any other step.
- Block seeds and the preflight smoke run with `claimed=True` (a held problem without a snapshot refuses);
  `--smoke` runs stay unclaimed.
- Red: test_an_off_loop_solve_snapshotted_at_its_solve_is_a_claimed_runs_baseline (refusal before a solve; the
  route and digest; a claimed C1 run takes the snapshot as its baseline). Exposed-seed check: the preflight
  (9950, a, 3 epochs) ran end to end on the claimed path, held_no_snapshot [] (not read; 9950 is exposed).
If A+B want the loop route instead, the diagnose-first and grow-first differences above need a plan amendment.
- FOLD (A+B ruled O, 01:11Z; losing = L, the loop route): the solving attempt's record carries the learner's
  digest at its end (`ArmLearner.attempt`, solved attempts only); `snapshot_off_loop_solve` refuses if the
  current digest differs, so a teach, read-with-effect or any change between the solve and the snapshot refuses.
  Red: test_a_teach_between_the_off_loop_solve_and_its_snapshot_is_refused. The driver crash-row red's stub now
  asserts claimed=True on block seeds and the preflight (it took no `claimed` argument after 330fb664).

## Amendment (dated 2026-12-06; A+B round 1 on the posed trial fork, relays 04:12Z and 04:14Z): commit order on the POSED path

Section 34 signs the commit order "commit row, then the state goes in", where a crash between the two is
VOID ("commit row exists, state not saved"). That order stands on the ARM path.

On the Brain's POSED path the commit is a journal bracket (posed-trial-fork-DESIGN-1206.md, r1,
section 3.4). The order there is:
1. `trial_commit_close`, which makes the state durable and carries the whole `taught_commit` body field
   for field;
2. the grower's `taught_commit` row.

A crash between the two is RECOVERED: the commit row is written from the close body at boot or at the
next pose, whichever comes first. It is not VOID. A posed-path `taught_commit` with no matching closed
bracket is refused. Every other line of sections 32 to 35 applies to the posed path unchanged.

## Dated amendment line on GrowthLoop amendment (e) (2026-12-06; ticket rule D, A+B 05:26Z)

The loop's check right after the learner's admit ("the adapter admitted a batch without consuming its
ticket", growth_loop.py `_grow`) also accepts a ticket the learner HOLDS (`holds_ticket(ticket)`), and only
that. Holding is narrow: the exact ticket object, inside THIS adapter's open trial (the door's trial dict),
one ticket at a time (a second admit while one is held is refused, `G9_TICKET_HELD`). The held ticket is
consumed exactly once when the trial ends: by the bracket's admit at commit, or with the refused rows at
discard (also for a "concurrent" discard). A commit that leaves it unconsumed raises. Crash: a ticket held
at a crash dies with the process; the batch's spend row stands; the restart's `_finish_trials` retires the
units; a fresh ticket for those ids cannot be minted (`known_unit`), so no restart finds a spendable ticket.
Reds: tests/test_posed_trial_grower.py (`test_ticket_rule_d_holds_one_exact_ticket_and_pays_it_once`,
`test_a_refused_trial_leaves_no_posed_trace_and_its_ticket_is_consumed`) and tests/test_growth_loop.py
(`test_an_adapter_that_holds_no_ticket_and_ignores_it_is_still_caught`). The crash case is covered by
`test_a_crash_between_the_close_and_the_row_is_recovered_at_the_next_pose` only for the committed case;
the held-ticket crash before any close rests on `_finish_trials` (arm-path reds) and `known_unit`.


DATED 2026-12-15 (A+B joint, G3 thread): "first Brain use" of the multi-problem port in this document means its first use on a live home (Luan's yes; the live home refuses the port). Port Brains on test, scratch and instrument homes are not it. Items owed before the first Brain use stay owed; G10 served sittings that admit on a port Brain without them run on discarded exam copies only, and the G10 write-up says so.
