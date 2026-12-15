# G3 amendments (n) and (l) as built (branch g3-lmn-build on PR 89 head 248df83f4), 2026-12-15

Text: g3-growth-loop.md amendments (l) and (n); draft g3-generated-growth-AMENDMENTS-DRAFT-1215.md (r1, r2).
Nothing here is a measurement. C16g is built, NOT run: `C16G_PASSED = {}` and `CAP_IN_SET = False` are untouched,
so every generated id is still refused on every path.

## Commits (reds' intents before each build)
- (n): intents 126d329d6, build aa5d66666. (l): intents 2377cd915, build c5e50ce74. C16g: intents 6aeb14ed7,
  build 1662969bd (the same commit changed the C16g test's `unit.w` to `unit.w_in`, a field name, assertion unchanged).
- As-built lens round (A and B, Opus subagents, both CONFIRM WITH CHANGES): intents ecfa0642a, folds 3b6e8588d,
  adapter raise line kept in place (no SITE_ADAPTER re-pin) 9c4a1d026.
- Dated re-pin PENDING A+B sign: tests/test_taught_problems_home.py SITE_CUSTOM / SITE_REGISTERED (78bd4ca45):
  the two posed membership sites read the one resolver; messages unchanged.

## Folds
- A1/B1: `record_event` refuses kind `budget_rule`; `flat_first()` reads the marker's position (one marker, rule
  flat_first_gen_v1, before every non-standing problem and pose row) and refuses anything else as FLAT_FIRST_LATE.
  Static red: `mark_flat_first` is called in src only from `CarriedLakeEngine._boot`. Tests call it directly
  (they are outside the wall); `_append_raw` is private and a late raw row is refused on read.
- A3: behaviour tests for accept_values and readiness (readiness agrees with budget_for after a solve). Lens A,
  round 2: these and the A4 site-family tests below were GREEN at their intents commit (pins of behaviour already
  built, not reds); likewise the static `mark_flat_first` caller test.
- A4: behaviour tests per site family: bind (teach_cap_for), held read, consolidate, retire, admit. FORK stays a
  static red (a fork needs a whole engine generation): disclosed.
- A7: C16g NONE refuses without a checked witness; Fold 4 = after `_install` the WITNESS/MASKED segment equals the
  checked units on (unit_id, w_in, threshold, window, sign, out, active; out and active added in lens round 2),
  else FOLD4 refusal (raised, not an assert statement);
  `c16g_campaign` has no default red horizon (owed from G10's N36.2) and returns red_epochs and stack OFF.
- B2: `capacity_table_digest` cached and CRLF-normalised (LF bytes: same digest as before).
- B3: AMNESIC + budget_rule refused at construction.
- B4: the marked ledger's scope calls `growth_refusal` ((l)-admitted only). The (n) reds now run with admission
  monkeypatched (never set); a red takes it away again. Their GEN/GEN2 inputs changed from unserved i0/i10 to
  the first two served world-0 ids (an unserved id is no longer admitted).
- teach_cap message keeps "teach_cap: a registered problem" (", or an (l)-admitted one"): no re-pin of
  test_posed_reader_rule.

## Names and scope notes
- A8: the text's `admitted_problem` is built as `taught_problems.growth_problem` (resolve or KeyError),
  `growth_refusal` (None or the reason) and `is_growth_problem` (object check). Same rule.
- B5: brain.py composite-only sites (composite probe and composite held parts, 3 `PROBLEMS[` reads) stay on
  the registered table: generated ids never become composites, and composites refuse on a marked ledger.

## Owed (not built here; A5)
- The "flat budget (n), not beta" label is on the ledger's open row only; engine receipts and sitting rows do
  not carry it yet. N4 per-home/per-sitting unit report, N9 refusal of a sitting on an id already run on the home,
  and L9's `port_control: "C16g, stack OFF"` on sitting rows: all sitting-row fields, built with (m).

## Pre-existing reds (fail at 248df83f4 too)
- tests/test_engine_generation.py: 5 taught-binding tests (G9_PROJECTION_TABLE_SHORT fixture).
- tests/test_one_grower_t6b.py::test_no_taught_loop_is_constructed_in_src_outside_the_grower.
- tests/test_one_grower_t6b.py::test_the_batch_is_read_from_the_unit_arm_at_one_site: from the PR 23 merge
  (g10_shared_weights.py `batch_size(` reader), not from (n)/(l).

## Lens round 2 (A and B, both CONFIRM WITH CHANGES), folded
- Re-pin 78bd4ca45: B SIGNED both lines; A signed SITE_REGISTERED and refused SITE_CUSTOM until a doctored
  generated Problem is refused. Fold: `is_growth_problem` compares `vars(problem)` with a fresh
  `pg.problem(id)` (an edited field or an instance-level method override is refused); the generated adapter's
  identity check uses it. Red: field, intents and method doctoring refused at is_growth_problem, the adapter and
  OwnedPartDReader (REFUSAL_CUSTOM). SITE_CUSTOM re-sign asked of A.
- Fold 4 compares out and active too. `c16g_campaign` refuses red_epochs that is not an int >= EPOCHS (400) and
  reports the horizon actually used (the round-1 test's value 123 became 456 for that reason).
- `_boot`: a never-marked later generation or a corrupt marker (LedgerError) closes the brain and raises
  EngineRefused before the generation is set.
- Static pin: `mark_flat_first_gen` is called in src only from `engine_generation.mark_flat_first` (green at
  its intents commit). Module-level calls and aliased imports are outside the AST tests (A4 round 2): disclosed.
- B5 round 2 (info): `budget_rule=None` on an already-marked home runs with the ledger's rules but no (n) label
  on receipts: part of the owed label work above.

## Lens A round 3 (re-sign of SITE_CUSTOM REFUSED at f4c090d2b), folded
- A's own doctoring passed `vars() ==`: always-equal int/tuple/str subclasses in FIELDS, and a change to the caller's object
  after the adapter's check. Fold: `is_growth_problem` compares type-exact at every level (`_same`); the
  generated adapter keeps a FRESH `pg.problem(id)`, never the caller's object (OwnedPartDReader keeps only the id
  and re-resolves). Reds 33fb43561 (a07edd2a6 amended before the fix: the depth red doctors the segment read back; lying int,
  lying tuple, lying element; fresh problem; Fold 4 on depth; at the reds commit the depth red fails downstream
  with PosedRefused, not FOLD4).
- The round-2 line "an edited field ... is refused" held only for plain values until this fold.
- Fold 4 compares every GrownUnit field (pre, depth and chain included).
- The boot red (tests/test_g3_flat_first_budget.py N-R13) reads SOURCE only; it never boots on a corrupt ledger.
  The marker step now closes the brain on any exception, not only LedgerError/EngineRefused.

## Lens A round 4 (SITE_CUSTOM REFUSED at 61dbb2a1d: a lying str-subclass ID), folded
- `growth_refusal` refuses any id that is not a plain `str`; `is_growth_problem` refuses a non-str id or kind
  before any lookup. A registered-equal str subclass is now refused too (a tightening; no src caller passes one).
  Red 1664b20fe.
- Lens A SIGNED SITE_CUSTOM at aa8c3c3c4 (lens B signed both lines in round 2): the re-pin 78bd4ca45 stands.
  A's minor (fails closed): a generated object given a registered id raised pg.Refused; now refused by name
  (is_growth_problem False, adapter ValueError, OwnedPartDReader REFUSAL_CUSTOM).

## (m) scorer_v1 served sitting, BUILT (2026-12-15; text: amendments draft (m) r2 + r3 + r4)
Commits: M1 reds fabf1c7a9 (fix 56d0c9786), build 10911da44; M2 reds 89d12bb5c, build 089ebaf30; M3 reds
184d762aa (fix 551e05b9b), build cacd37fec; growth_evals red 78673185c, build e17c44ef3. Reds:
tests/test_g3_served_sitting.py (42).
- Loop (r2 1-2, r4 R6'): `GrowthLoop(served=True)` only with a served learner (and a served learner only with a
  served loop), diagnosis OFF, epochs 1. `_run_served`: refuses a trial hook and a re-run (N9); no draw before one
  served epoch; a served solve writes `attempt` solved False + `served_solved` True, then state SOLVED_SERVED
  (open stays True; no on_solve, save row, solved event or sink; baseline untouched); `SittingClosed` writes
  CLOSED_SERVED and no attempt row.
- Adapter (r3 R2, R3, R7; r4 R2', R3'): `ServedGrowthAdapter` (a GeneratedGrowthAdapter; same identity check)
  builds no item; `ScorerSchedule(job 64-hex, n_codes == SERVED_N_CODES[family] (cap4d 4), feed)`. One attempt =
  one served teach epoch: each labelled teach episode is answered by the posed read (label stripped, learning
  off) BEFORE it is taught on the committed actor (one `_r2_lock` per turn, never while waiting); solved iff every
  answer matched its served label; the epoch ends at the first read after its teach turns (kept for the next
  pull); reads never enter the items; the first epoch must be the complete item set (SERVED_ITEM_SET), a text
  served with two labels refuses (SERVED_ITEM). `grown_source` now reads the items at EACH draw (behaviour of
  the pre-frozen path unchanged: its items never change). `drain()` answers and teaches every remaining turn,
  no growth, no judge.
- Binding (r3 R4, R1; r4 R1'): `bind_engine`'s scorer_v1 branch needs the adapter's own schedule and an id never
  bound on the home; journals `{"schedule": "scorer_v1", "job", "projections"}`; builds no RetentionSets.
  `posed_problem.check_engine_binding` accepts exactly that form beside the pre-frozen one; a scorer_v1 bind's
  teach cap is `served_teach_cap` = TEACH_CAP_V1 x the family's n_codes. `pose_taught` with a ScorerSchedule:
  refuses `held` and an id already in the ledger (N9), takes n_codes from the schedule. No `_held` entry, so
  no trial, commit or discard row on this path.
- Protocol (r2 3-4, r3 R8, R9): `ServedFeed` runs `take` on a daemon worker that never touches the brain; the
  worker charges every labelled teach turn to B before main sees it (only charges in the sitting); B refusing a
  charge posts ("spent",) (the attempt closes; drain skips it) and take tells the scorer; one terminal
  ("closed", end) always; ABANDON on any main-thread error ends take, and the process exits.
- Examinee (r2 8, r4 R4'): `examinee_session(..., served={"problem_id", "job", "pose"})` (optional 8th argv JSON)
  poses through `grower.pose_taught` with G10's pose callable, runs the loop, drains, and returns acked, ticks,
  cpu_s, growth_evals and `served_receipt_fields`: served_job (as given), state, units_admitted (this sitting, on
  the discarded copy: N4), port_control "C16g, stack OFF" (L9), budget_rule "flat budget (n), not beta" on a
  marked ledger, and `examinee_reader_lr` of the actor bound in this sitting (N38 witness; condition (c): the
  answering actor is always fresh, N9 refuses a pre-bound id). `ServedSitting` (per_epoch n_codes) is refused by
  the driver's runner; `TaughtSitting` refuses a non-tuple schedule. Driver side: `served_job_digest(key, job)`
  (HMAC-SHA256, key >= 32 bytes) and `check_served_job` (before counting the row).
- End to end (fixture pose, cap4d w0 i0, seed 9900, the problem's item, label and teach-epoch roads raising;
  CORRECTED by the lens fold below: cap_quad/cap_table are still read, about 90 times a sitting, for identity
  and refusal checks only): every served
  turn read on the posed actor, none on the chat learner; 3 epochs at B 400 -> CLOSED_SERVED, 27 units admitted
  on the copy; at B 6 the scorer's spent turns are answered by take and every turn is answered.
- G10's, not built here: charging growth_evals (no CHARGE message exists until G10 adopts it); problem id, seed
  and pose by argv; the driver's key handling and the receipt check call; `bound_m_r` in the pose (N37.0
  condition (b)).
- Disclosed: the door's shared-admit judge still reads OTHER solved actors' registered texts with their labels on
  a copy that holds solved TRAIN problems (guard 2 unchanged, r4 R1'); not exercised (the test copy has none).
  `TickBudget` is shared by reference with the worker; main never charges it. Wide regression: 392 pass; the 8
  failures are the pre-existing reds below plus test_one_grower_t6c_guard's loop-construction pin
  (growth/feed_readout.py, from main's merge before 248df83f4).

## (m) as-built lens round (A and B, both CONFIRM WITH CHANGES, nothing blocking), folded
Commits: fold reds' intents 3112d14b6 (fix 6bc315bcb: the R1' red patched Brain.close after the sitting, so its
row check was vacuous; it now patches before and asserts the copy's served and solved rows were read), fold build
96ae726ed. Reds: tests/test_g3_served_sitting.py (55 pass). Green at intents (pins of built behaviour, not
reds): R1' copy holding a solved problem, held pose refused, id bound without a ledger row refused, main-thread
error abandons, witness exact with a rate in force, outcome pins (B 400 x 3 epochs -> CLOSED_SERVED 27 units;
B 6 x 4 epochs -> CLOSED_SERVED 9 units).
- Folded: `ServedGrowthAdapter.grown_source` draws fresh from the base per call (no draw before one full served
  epoch); the base `grown_source` is back to its pre-(m) form (pre-frozen path unchanged, red). Served `diagnose`
  refuses (diagnosis OFF). `bind_engine` refuses a served sitting on a multi-problem-port Brain. posed_source
  reads a non-dict `engine_binding` carrier as not served (refused by name, no AttributeError). units_admitted
  counts births for the problem id with no `before` subtraction (N9: every one is born this sitting). The
  examinee joins the worker with a 60 s timeout and refuses if it is still alive. Drain teaching, SOLVED_SERVED
  as no positive solve, RetentionSets never built, ABANDON: reds added.
- R4' DIFFERENT from the text: ServedSitting is refused by the runner; it has no run_stream branch.
- G10 values to adopt (not built here): (i) charging growth_evals by a CHARGE message; (iv) problem id, seed
  and pose by argv; (v) the driver's key handling and the `check_served_job` call before a row counts; (vi)
  `bound_m_r(..., brain.posed_reader_lr())` in the pose (N37.0 condition (b)) with a per-arm parity red.
- Disclosed: no red shows the `_r2_lock` is never held while main waits on the worker. CLOSED_SERVED on the
  first attempt writes no run row (the N9 ledger check covers a re-run). Wide regression at 96ae726ed: 405 pass,
  8 fail, the same 8 pre-existing reds as above.
