# ARC A-track levels A0 and A1 -- PRE-REGISTRATION DRAFT r2, 2026-12-15

Status: DRAFT r2, not frozen. r0 and r1 were each read by lenses A (design) and B (code-as-built), all CONFIRM WITH
CHANGES, every finding folded into the text below (log in section 7). No seed claimed, nothing run. Governs A0 and A1
of `engine-test-ladder-ARC-RECUT-DESIGN-1215.md` (sections 2, 8-15). Ruling: Luan 2026-12-15 21:33:40Z ("ARC as
target, keep engine gates"). Generator: `arc-task-generator-DESIGN-1215.md` r2 (863b524d6), module not built yet.

## 1. Interface pin and what it does as built

- Pin: grid branch `claude/project-thread-ajo5rg` head d62db105e (draft PR 108). Interface identity recorded in R3's
  header and checked by red (f): blob sha of `readout/grid_answer.py` (6579dc232cd6, same at 7c9e3b03e) and sha256 of
  `inspect.getsource(Brain.answer_grid_task)`. R3 runs from a worktree with the grid branch merged into the runner
  commit (clean merge; no merge to main). A fold that moves either sha needs a dated re-pin line.
- `Brain.answer_grid_task(demos, tests, arm)` teaches a FRESH `GridReader` per call on `copy.deepcopy(self.reservoir)`
  (brain.py:5822), stops at the first pass that reproduces every demo cell or at `MAX_PASSES` = 40
  (grid_answer.py:48, :166-171), answers each test with learning off, two attempts. Nothing is kept between tasks.
- A0-A1 are STATELESS (re-cut section 15): G-a and G-e are not applicable; passes are labelled "(stateless, G-a/G-e
  N/A)"; the tasks join the cumulative re-solve set by dated line once a kept grid reader lands (P4b, owed by the
  grid thread). Only `brain._grid_percepts` moves (brain.py:5824, never persisted); red (h) checks the rest.
- No benchmark training (re-cut section 16, Luan 2026-12-15 21:58:55Z): nothing is taught except each task's own
  demos while it is answered; no teach stream is used; no value is chosen from an A0/A1 result. The reservoir form
  "carriers reset before every cell" is labelled "chosen on a toy grid pilot (disclosed)" in every A0/A1 record until the
  grid thread re-makes it on the scan-order ground (re-cut section 17); A0/A1 re-pin to that sha before any read.
  The generator's leakage rule still runs (trivially met).
- Arms: `reservoir` (the engine claim) and `percept` (the 64-wide frame; control). Both are reported at every level.
- MAX_PASSES = 40 is C8's per-task compute cap for A0-A1. `passes` = 40 does not say whether the demos were solved
  (grid_answer.py:171); R3 recomputes a demo-solved flag only if the interface exposes it (asked of the grid
  thread), otherwise it reports passes = 40 as "cap reached, solved unknown"; passes < 40 means solved.

## 2. Fixed baselines and k (drawn once, before any brain read)

- Baselines: echo, constant (first demo output), most-common-colour fill, random from the demo output colours
  (seeded per draw), all at pass@2,
  through the same runner and scorer as the brain. The demo colour map is A1's program: a CEILING, printed beside k,
  never p0.
- p0 draw: 200 tasks from stream `arc.gen.predrop:A1:0` (used for nothing else) via `arc_task_gen.predrop_rate`, draws passing
  generator rules 1-3; the best
  baseline is chosen on this same draw; p0 = its one-sided 95% Clopper-Pearson upper bound. Recorded once, committed
  with its sha before any brain read.
- k = max(10, the smallest k with P(X >= k | n = 20, p0) <= 0.05).

## 3. A0 (plumbing)

- Tasks: 8 hand-checked fixtures, A1 family (injective colour map), 2x2-3x3, 3 demos, 1 test; each test output
  differs from its test input and from the first demo output; generator rules 1-3 hold (by hand, then by the checker
  once built). Committed as JSON under `evidence/arc-a0-fixtures/` with a file sha before any read.
- Pass = all of, per brain seed:
  1. Percept-arm planted control: `GridReader(grid_answer.WIDTH)` with `beta[i, map[i]] = 1` on the map's domain,
     `beta[i, i] = 1` for every other colour, all else 0, answered by
     `grid_answer.answer(reader, None, t, answer_shape(demos, t), "percept", {})` (the pool is unused on this arm,
     :135-136); exact on all 8 at attempt 1. Covers frame, answer, shape and scorer, not `teach()`. Exempt from red (d).
  2. Reservoir-arm plumbing control: on the brain's path (`copy.deepcopy(brain.reservoir)`, a fresh `{}` cache,
     `GridReader(pool.n)`), (a) a closed-form ridge fit of the 10 readout columns on reservoir features over demos
     plus the test pair, and (b) `grid_answer.teach` with `grid_answer.MAX_PASSES` set to 2000 (restored after),
     convergence checked by recomputing argmax on every row. Outcomes: both fit all 8 -> plumbing OK; neither fits ->
     "reservoir cannot represent the map (FAIL-capacity)", reported, the arm reads as FAIL; (a) and (b) disagree, or a
     crash -> that arm VOID on that seed.
  3. Controls: scorer counts for echo, constant and random equal an independent recount from the fixture JSON;
     random's count reported against its computed chance, no bar.
  4. Determinism: each arm, same seed, two fresh processes -> byte-identical attempts and `repr` confidences.
  5. Gate L0 passed on the same sitting (else `GATE_UNMET:L0`).
- The brain's own exact counts on both arms are reported; no accuracy bar at A0.

## 4. A1 (one global colour map, held-out test grid)

- Tasks: n = 20 per brain seed from `arc.gen.scored:A1:{seed}` (task stream seed = brain seed), 2x2-3x3, 3 demos,
  1 test; generator rules 1-6 (r2).
- Brain seeds: 4 from a board block claimed after this draft is confirmed; reserve 4.
- The section 3.2 controls run per brain seed on A1's tasks too.
- Score: pass@2 exact (pass@1 beside). Seed pass = exact on >= k of 20. Level pass for an arm = 3 of 4 seeds; the
  pooled 80-task Wilson interval is reported beside.
- Percept arm validity (level scope): if the percept arm FAILS A1, a reservoir-arm FAIL is reported as
  "uninformative"; a reservoir PASS still counts. The reservoir is credited only where the reservoir arm passes.
- Gates: L0 and L1 on the same sitting (`GATE_UNMET` otherwise).
- Reported beside: cells right vs echo's, output size right, passes, per-task exact table, demo colour map ceiling
  (100% by construction), full-DSL `arc_solver` ceiling (`make_solver(time_budget=None)`).
- Pre-data expectation (grid thread dev, toy recolour: reservoir 0/20 exact, percept 17/20): the reservoir arm fails
  A1, the percept arm passes; k = 10 is expected to come from the floor.

## 5. VOID and reserves

- VOID only on: a crash, an interface refusal, or a section 3.2 disagreement. Never on a low score; FAIL-capacity is
  not VOID. Every VOID is reported with its cause.
- At most ONE reserve substitution per level per arm; a second VOID makes the level INCONCLUSIVE. A crash or refusal
  that repeats on the reserve seed is a finding, reported, not a second VOID.
- A FAIL is never replaced by a reserve seed.

## 6. Runner and reds (this thread builds, after the generator)

- R3 `instruments/arc_alevel_run.py`: scratch home (`NORD_HOME` scratch, `SNDL_LIVE_HOME_GUARD=1`); the examinee runs
  in a subprocess and receives stripped JSON (demos and test inputs only); the scorer runs in its own process with
  outputs and programs (G-c); `torch.set_num_threads(1)`; fsynced JSON lines with header (git head, interface shas,
  generator sha, fixture sha, p0 sha, env key = platform|numpy|python + shas of `tools/determinism_baseline.json` and
  `tools/kernel_partition_baseline.json`).
- Reds: (a) a corrupted fixture map fails the percept planted control; (b) an echo stub's counts match the recount;
  (c) a non-deterministic stub fails A0.4; (d) across the subprocess boundary, the examinee cannot import the
  generator or see test outputs; (e) a record missing the arm label is refused; (f) another interface sha is refused;
  (g) a FAIL is never replaced by a reserve; (h) brain state before and after A1 identical except `_grid_percepts`:
  the R7 tuple (`res.fingerprint()`, `res.count`, `_reservoir_ticks`, `_reservoir_fp`, test_grid_answer.py:146) plus
  a hash of the lake tree; (i) a second VOID marks the level INCONCLUSIVE; (j) the runner refuses any `generate(...,
  "teach", ...)` task and any learning call outside a task's own demos (re-cut N-1), except the section 3.2
  plumbing control by name (discarded copy, scorer process, never the answer path, never informs a pin; re-cut
  section 17); (k) the runner calls only `Brain.answer_grid_task`, never a chat or reasoning-cortex path (N-6);
  (l) the per-level reads ledger count is printed beside every result (N-8).

## 7. Fold log

r0 -> r1 (A: 1x1 contradiction, controls vacuous, reservoir planted control, stateless check, sealed process, exact
k, percept validity; B: pin stale, `_grid_percepts`, planted control call, 1x1 baselines, determinism, passes flag).
r1 -> r2 (A: reservoir control was a capacity test -> closed-form + teach with FAIL-capacity, reserve cap, p0 upper
bound on a fixed draw, validity scope, stale text removed, total planted map; B: hunk sha -> getsource sha, 2000
pass cap via the module global, map domain, R7 tuple for red (h), partition file named). Q1: proceed now. Q2: 3 of 4.
Q3: percept arm has a level pass used as a validity check, not credit.

## 8. Dated re-pin 2026-12-15 ~22:15Z: grid interface 9688ff7 (N-2 grounding landed)

Supersedes section 1's pin: grid branch head 9688ff7 (PR 108), `readout/grid_answer.py` blob 256e3e5; the
`Brain.answer_grid_task` hunk changed only its docstring (its getsource sha is re-recorded by R3). What changed: the
per-cell carrier reset is grounded on scan-order invariance (grid red R11), the recolour pilot chooses nothing, the
pilot is committed (`evidence/grid-io-pilot-1215/`), every interface value's source is in grid-io-DESIGN section 10,
`arc_score --engine` refuses the evaluation split without a `--prereg` file. So the "chosen on a toy grid pilot
(disclosed)" label in section 1 is RETIRED. Every result now carries `demo_solved` (bool) beside `passes`; R3 reports
it instead of "cap reached, solved unknown".

## 9. Dated note 2026-12-15 ~22:25Z: the grid learning loop is coming

Luan chose (grid thread card, 22:22Z) that grid tasks go through the engine's select-first / grow-only-if-needed /
keep-in-the-lake loop, measured by fewer demos or passes than a fresh brain. When that loop lands, a dated line here
re-pins to its sha and A0-A1 become COMMITTED: G-a and G-e apply, and the reads follow re-cut section 18 (CLEAN arm =
a brain carrying nothing from ARC-shaped tasks, the headline; CARRIED arm = what the loop kept from earlier scored
tasks under N-5 (a)-(b), beside; the gap = the self-improvement gain). Until then this draft stays stateless at 9688ff7.

## 10. Dated re-pin 2026-12-15 ~23:15Z: grid interface ab44e93 (GD built)

Supersedes section 8's pin: grid branch head ab44e93 (PR 108), `readout/grid_answer.py` blob 06547927. GD (T146) is
built: `Brain.answer_grid_task(demos, tests, arm="reservoir", carry=False)`. The default `carry=False` is the
FRESH/CLEAN read (fresh reader, held set untouched) and is the stateless behaviour this draft reads, plus one extra
result key `"start": "zero"`, which R3 records. `carry=True` (the CARRIED arm) and `HeldSet(sham_seed=...)` (SHAM) are
NOT read under this draft: A0/A1 stay stateless here. A0/A1 become committed, with CLEAN/CARRIED/SHAM arms and gates
G-a/G-e, only by a later dated amendment with both lens reads, per section 9 and re-cut section 18. New result keys
(`held`, `unbound`, `kept`, `demo_cells`, per-record `loo`) are recorded, not scored.

## 11. Dated note 2026-12-17 ~16:05Z: grid branch merged main

Grid branch head is now c8697d1d (main merged); `readout/grid_answer.py` blob is unchanged (06547927), so the
section 10 pin stands; R3 records the head it runs from. Main's reservoir record schema is now `d14.reservoir.v3`,
and a held reader's binding includes it: readers kept under a v2 binding read as unbound (none exist outside tests).
Not read here (A0/A1 read `carry=False` only); it matters for the later committed amendment.

## 12. Dated note 2026-12-21: runner R3 built, development read (never counted)

R3 = `instruments/arc_alevel_run.py` (scorer, baselines, recount, reads ledger, planted controls) +
`instruments/arc_examinee.py` (sealed subprocess, stripped JSON, opaque ids, no generator/scorer/reasoning import);
reds `tests/test_arc_alevel_run.py`. A0 fixtures committed (`arc-a0-fixtures/a0-fixtures.json`); the p0 draw is
committed (`arc-a0-fixtures/a1-p0-draw.json`): best non-ceiling baseline random_palette 2/200, CP95 upper 0.0311,
k binomial 3, k = 10 (floor). DEV read in `arc-a0a1-dev-1221/` (cloud GIL build, `make_reservoir` form): A1 seed 0
reservoir 5/20, percept 8/20; both planted controls pass. A1 scored seed 0 and pool seed 0 are DEV-EXPOSED, never
counted. Counted reads run the `--brain-home` form on a free-threaded build (PC), on a claimed board block.

## 13. Dated disclosure 2026-12-21: R3 lens folds, development result, frozen inputs

Lenses A (design) and B (code-as-built) read R3 at cee1e4571; both CONFIRM WITH CHANGES, folded here. Nothing in
sections 2-5 changes: k = 10, the 3-of-4 seed rule, the percept validity rule and the VOID rules stand as written.

- Development result vs section 4's expectation. The section 12 DEV read gave the percept arm 8/20 on A1 (k = 10),
  not the 17/20 the grid thread's toy recolour suggested; the reservoir arm gave 5/20. Both planted controls passed
  (percept 8/8, reservoir ridge 8/8 and teach 8/8), so the miss is few-shot reading, not plumbing. Section 4's
  expectation line is a pre-data guess and is left as written; this line records that the data contradicted it.
  Under section 4 a percept FAIL makes a reservoir FAIL "uninformative".
- That DEV read drew A1 from the SCORED stream at seed 0. Seed 0 (pool and stream) is DEV-EXPOSED and can never be
  a counted seed (code: `DEV_EXPOSED`). From now on a development read draws A1 from the generator's new "dev"
  stream (allow-list widened by a dated line in arc_task_gen; red `test_dev_stream_is_not_the_scored_stream`), and a
  counted read from "scored" only.
- Frozen inputs (committed at cee1e4571, before any counted read; never edited again, a change = a new dated pin):
  `a0-fixtures.json` sha256 52324267ded11078b0f9c6456e4a0bfe420488194c3ad8c8f62cd0f297a64402;
  `a1-p0-draw.json` sha256 1d5315418d4e8bfc72878ec2acb8e3c6851a6715c4de3fe89067299e474e2ba5.
- Interface pin in full (section 10, unchanged in substance): grid_answer.py blob
  0654792790ad5b7c92e7bcd650916df35d7c7c14 AND sha256 of `getsource(Brain.answer_grid_task)`
  1487125dc56e36fb1dc2472981174138503ec2cc06efac6593b71eeb8c1c3a86. A counted read with either different is VOID.
- Runner folds (code): `--seed` required; a counted read refuses any seed not in `COUNTED_SEEDS` (empty until a
  dated pin line cites the board claim) and a development read refuses a counted seed; the examinee builds
  `make_brain(seed=brain_seed)` and sets `torch.set_num_threads(1)`; one repo-level reads ledger
  `evidence/arc-reads-ledger.jsonl` with an "open" row before the examinee runs and a "close" row with the verdict
  (the four section 12 DEV reads are carried into it); task rows record attempts and confidences; baselines are
  recounted independently; the section 3.1/3.2 controls run inside every read (percept: planted reader; reservoir:
  plumbing on `brain.reservoir` of a same-seed brain on a throwaway home for a counted read); a crash or interface
  refusal is VOID with its cause; A0.4 runs the examinee twice; `level_verdict` applies section 5 (one reserve,
  second VOID INCONCLUSIVE, FAIL never replaced). Header carries sha256 of the generator, fixtures, p0 record and
  both tools/ baselines.
- Still owed before a counted read: the L0/L1 gate check (every summary reads `GATE_UNMET` until built), red (h)
  (brain state identical across A1), the beside-reports (cells vs echo, size right, arc_solver ceiling), a claimed
  board block, and a free-threaded build (PC).
- When to spend the counted A1 read is Luan's call (asked 2026-12-21): now, expected to read "uninformative" on
  today's interface, or after an L-track change turns a red green (re-cut N-8).

## 14. Dated note 2026-12-21: lens round 2 folds (no rule changes)

Lenses A and B read the section 13 folds (head 5e444cc45); both CONFIRM WITH CHANGES, folded. Sections 2-5 are
unchanged; these lines record how the code now applies them.

- Verdict and gate: an otherwise-passing seed reads `GATE_UNMET:L0` (A0) or `GATE_UNMET:L0,L1` (A1), with the score
  verdict beside (`score_verdict`), because sections 3.5 and 4 make the gate a condition of a pass.
- Both section 3 controls run per brain seed on every read: the planted percept reader (3.1) on both arms, and the
  plumbing control (3.2) on the reservoir arm. A planted-reader FAIL fails the read at A1 too.
- VOID: a crash anywhere after the ledger's "open" row (malformed reply, bad attempts, scorer error), an interface
  refusal (pin mismatch, or any task the interface refused), or a scorer/recount disagreement is VOID with its cause;
  the ledger always gets its "close" row and every record its header. A baseline recount mismatch is a FAIL of 3.3.
- Section 5 as applied by `level_verdict`: exactly 4 main seeds; one VOID main may be replaced by the first reserve; a
  reserve VOID with the same cause kind as the main it replaces is a FINDING (reported, counted as not passing), not a
  second VOID; a reserve VOID with another cause, or two VOID mains, is INCONCLUSIVE; a VOID with no reserve read yet
  is PENDING; a FAIL is never replaced. The pooled Wilson interval is reported beside. `level_report` applies section
  4's cross-arm rule (a reservoir FAIL beside a percept non-PASS reads "uninformative").
- Development reads get a scratch `NORD_HOME` too; the examinee refuses to run if the scorer modules share its
  process (red).
- Disclosure: on the "dev" stream at seed 0 the percept arm read 12/20 (k = 10), against 8/20 on "scored" seed 0.
  The percept arm sits either side of k between draws, so section 13's expectation that a counted read now would be
  "uninformative" is not settled. The fold checks re-read A0/A1 on DEV-EXPOSED seed 0 after RUNNER changes, not
  engine changes: they are instrument checks of R3, never an N-8 re-read, and all are in the repo ledger, the two
  VOIDs from a wrong plumbing argument included.
- Still owed before a counted read, in full: the L0/L1 gate check; red (h) (brain state identical across A1); the
  guard at the brain's teach calls (re-cut section 17/19); random's count against its computed chance (3.3); the
  beside-reports (cells vs echo, output size right, `arc_solver` ceiling); a claimed board block entered in
  `COUNTED_SEEDS` by a dated line; a free-threaded build (PC). Reds (a), (c), (d), (e), (f), (g), (i), (j), (l) exist.

## 15. Dated note 2026-12-21 ~07:10Z: leak guard built; the counted-read timing stays with Luan

- Demo-swap leak guard built in R3 (ladder design section 12): every read also answers each task's test with another
  task's demos (seeded cyclic shift, A0/A1 only), the hybrid keeping the test task's id. A swapped-pair pass@2 that
  no fixed baseline also solves on that pair is a leak red and the read is VOID; a refusal on the swap pass is a
  reported non-match. Reds: a derangement keeping the test id; an examinee answering from an outside table of test
  outputs is caught (it scores 8/8 on the plain read); echo and all-refusal show no leak. Instrument check (pool
  seed 0, dev stream 0, percept arm): A0 4/8, A1 12/20, no swapped-pair match, in the repo ledger.
- `--dev` with `--brain-home`: the counted path (`make_brain(seed)` on a scratch home, `Brain.answer_grid_task`) as
  a DEV read on a seed outside `COUNTED_SEEDS`, so the counted path can be run end to end on the PC before any
  counted read (lens B's condition).
- Counted-read timing (card to Luan, 2026-12-21): the two lenses split. Lens A: holding complies with every rule,
  but recommends SPEND-WHEN-READY (a counted before-block on today's pin; a post-change read goes on a fresh block
  under N-8; the DEV numbers are on another build and cannot stand in). Lens B: HOLD (the verdict cannot read PASS
  until the gate check exists; the counted path has never run end to end; the pin can stay the same while engine
  behaviour changes, so a same-pin "before" is weak; first run the `--brain-home --dev` form on the PC). Because the
  lenses do not agree, the Dec 11 "as recommended" rule does not settle it: the card stays with Luan. Either way the
  next steps are the same: the gate check, red (h), the beside-reports, and a `--brain-home --dev` run on the PC.
- The L0/L1 gate check is the ladder runner's L0 (G0a, `g0a-chat-correction.md`) and L1 (`ii.twin`, posed-reader
  release) reads on the same build; it needs the ladder prereg (held) and the PC. Until then every summary reads
  `GATE_UNMET`.

## 16. Dated note 2026-12-21: leak-guard lens folds (A and B on 7006a6916, both CONFIRM WITH CHANGES)

- Wording: A0/A1 are one family; the cyclic shift crosses programs (each task draws its own map) within it. A donor
  map that coincides on the test colours is excused per pair by the baselines (incl. the `demo_colour_map` ceiling)
  and by a new excuse, the donor's partial map with identity on unseen colours (an honest answer; red added).
- A refusal on the swap pass cannot happen on A0/A1 (all same-shape); the non-match rule is for later levels.
  Coverage is reported (`refused`, `uninformative` when all refused).
- The guard's baselines use the read's own seed tag; a crash in the swap pass is VOID with a "swap:" cause; the
  guard counts are logged on the read's ledger "close" row.
- A leak-red VOID is an instrument fault, not a seed fault: no reserve replaces it, and `level_verdict` returns HALT
  for the level until the leak is explained.
- Not covered by a red yet: `main()`'s `--dev` flag and the real `Brain` path (PC only).

## 17. Dated re-pin 2026-12-21 ~10:15Z: grid interface d5e7d724 (reading v1, size rules v3, augment off)

The grid thread moved the interface (PR 108 head d5e7d724; designs grid-{reading,held-rebind,size,augment}-DESIGN-
1221.md). Pin now: grid_answer.py blob dd9838b4a409b59a7e3c723438707fe3e9ed5d28 AND sha256 of
`getsource(Brain.answer_grid_task)` d257fa1d8384f3d2a9e7c1b883f35d5230efcd9a7b8126e3f9a716149bb48d8b. A read at the
section 10 pin (06547927) is now refused as VOID. No counted read was made at the old pin.

- Arms. The reservoir arm reads [1; frame/|frame|; centred phi/|.|] (FEATURE_SCHEMA
  "grid.read.bias-frame-cphi.unit.v1"). Every A-read runs four arms: reservoir, percept, phi (the old reservoir
  input), frame ([1; frame/|frame|], the reservoir arm's matched control with no phi). Section 4's percept validity
  rule stands. Engine credit (the grid reviewers' ruling, added here): the reservoir is credited only where the
  reservoir arm passes AND the frame arm fails; reservoir minus phi is the frame block's share, reported beside
  (`level_report`). The section 3.2 plumbing control runs on each arm's own features (reservoir, phi, frame).
- `augment` stays False on every A-read (the runner never passes it; the header records the pin). A read with
  augment=True is a different interface and would need its own dated pin and label. Task rows now carry the
  interface's "stop", "short" and "size_rule".
- N-2 question for the lenses: the reading schema and size rules v3 were designed by the grid thread on its own
  grounds (designs above); A-level data did not choose them (this thread made no A-read to pick between them).
- Instrument check on the new pin (DEV, DEV-EXPOSED pool seed 0, "dev" stream seed 0; never an N-8 re-read; in the
  ledger, files in `arc-a0a1-dev-1221/repin-check/`): A0 exact reservoir 3, frame 4, phi 2, percept 4 of 8 (all
  controls OK, A0.4 deterministic, no leak). A1: reservoir 7, frame 10, phi 6, percept 12 of 20 (k = 10). On this
  draw the frame arm does at least as well as the reservoir arm, so under the credit rule the engine would get no
  credit; it agrees with the grid thread's toy (frame 0.676 vs reservoir 0.605 cells).

## 18. Section 17 folds (lenses A and B on d122461d6, both CONFIRM WITH CHANGES)

- Engine credit is at LEVEL scope: both arms judged by 3 of 4 seeds, on the SAME seed set (one reserve swap applies
  to every arm, or credit reads PENDING). Credit = reservoir PASS and frame FAIL; a frame VOID, INCONCLUSIVE,
  PENDING or HALT gives PENDING, never credit. Per-task credit is reported beside, never counted. The frame arm is a
  control: a percept FAIL does not make a frame FAIL "uninformative" (section 4's validity rule is about the
  reservoir arm).
- N-2 disclosure, in full. Engine reasons for the move (grid designs): random-frame eigenvalue/energy measures, the
  readout form from Jaeger 2001 and Lukosevicius 2012, the schedule argument for PATIENCE = 2, and the scan-order
  red R11 for size rules v3; the r0 designs were committed before the toy reads. Three things trace to toy recolour
  data, an A1-family rule (re-cut section 17 names this case): the change was prompted by the grid-io toy
  "v+3 mod 10"; the frame arm and this credit rule were added after the toy results were seen (they make credit
  STRICTER, not a fitted value); red rb16 is built from a toy recolour task. Labelled "interface moved after an
  A1-family toy" on every A-read at this pin. The DEV reads at pin 06547927 are a separate block in the ledger.
- The section 17 instrument check is scoped to instrument outcomes: the pin is refused and re-accepted, controls
  run per arm, A0.4 holds, the leak guard runs. Its arm scores are DISCLOSURE ONLY and choose nothing: not PATIENCE,
  not augment on/off, not any pin (N-3). It re-read A1 after an interface change that turned no L-track red green,
  so it is not an N-8 re-read and is counted in the DEV reads count printed beside every A1 result.
- Code: the plumbing control refuses (VOID) a task whose size rule is not "same" (it reads the SAME map); the frame
  arm's plumbing builds no pool; reds added for plumbing on the frame and phi arms.

## 19. Dated re-pin 2026-12-21 ~12:20Z: grid interface 3be1d7fc0 (source stamps, carry refused off "scored")

Pin now: grid_answer.py blob 482274636a524828c66ecf78b6eae4f755a4262e AND sha256 of `getsource(Brain.answer_grid_task)`
a4c31023144e0a26b7b71d51dee4c7eff5fb9affc4d86ddbaf11e39cb7b99154 (PR 108 head 3be1d7fc0). Sections 17-18's arms and
credit rule stand. A read at d5e7d724's pin is now refused as VOID.

- N-2 citation (section 18's owed line): grid-reading-DESIGN-1221.md line 121 and grid-size-DESIGN-1221.md line 131
  at 3be1d7fc0 state that PATIENCE 2, MAX_PASSES 40 and SIZE_RULES (six-rule menu and order) were fixed by design
  reasoning before any A-level or ARC-shaped read; the grid design itself adds that only MAX_PASSES literally
  predates any ARC-shaped read, that the toy could not have chosen PATIENCE or SIZE_RULES, and lists the toy-traced
  changes. Section 18's label "interface moved after an A1-family toy" stays.
- Re-cut section 21's owed grid items landed (held schema v4: source {stream, level, seed, sitting}; carry refuses
  any stream but "scored", rb26; rebind skips unstamped/non-scored records and reports them, rb27; answering never
  rebinds, rb28; carry on the live home refused). Limits the grid thread states: the stamp is caller-asserted, and
  select/warm start still read unstamped records. So a future CARRIED runner must (i) stamp only from its own
  scored draw, and (ii) refuse a held set containing any unstamped or non-scored record. R3 runs CLEAN only.
- Instrument check (A0 only, DEV-EXPOSED pool seed 0, never an N-8 re-read, in the ledger): reservoir 3, frame 4,
  phi 2, percept 4 of 8, identical to section 17's; controls OK per arm, A0.4 true, no leak.

## 20. Section 19 folds (lens A CONFIRM WITH CHANGES, lens B CONFIRM; these lines win over 19)

- N-2 wording, exact: the grid design says the values were fixed by design reasoning "before any A-level or
  ARC-shaped read could choose them". Literally, only MAX_PASSES predates every ARC-shaped read. PATIENCE (5f3de85e)
  and SIZE_RULES (bc806276; its r0 committed with its build) came after both the grid toy pilot AND this thread's A1
  DEV reads at pin 06547927; the grid design argues neither could have chosen them because both read same-size
  tasks only. Recorded as that argument, not as a timing fact.
- CARRIED floor (necessary, not complete; the future CARRIED amendment adds to it): (i) stamp only from the runner's
  own scored draw; (ii) refuse a held set with any unstamped or non-scored record; (iii) every record's
  {level, seed, sitting} must match a ledger row of a COUNTED scored sitting (the v4 stamp has no ledger-row field,
  so the match is by those keys); (iv) the held set comes only from a home the runner built itself, with no imports
  or sidecars; (v) no record from the task being answered. The stamp is caller-asserted, so (iii)-(iv) carry the
  weight.

## 21. Dated note 2026-12-22: beside-reports built; counted-read timing still Luan's

- Section 4's beside-reports are in every summary (`beside`), never bars: cells right at attempt 1 vs echo's, output
  size right at attempt 1, random_palette's observed count against its computed chance (section 3.3; exact per task:
  one attempt matches with probability P^-cells when every target colour is in the demo-output palette; pass@2 =
  1 - (1 - that)^2), and the full-DSL `arc_solver` ceiling (`symbolic_ceiling`, N-6; a ceiling that cannot run is
  reported, never VOID). A0 fixtures: ceiling 8/8, random expected 0.055.
- Luan's Dec 21 15:08Z "I approve all as recommended" did not settle the counted-read timing: the lenses were split,
  so there was no single recommendation (coordinator's reading). The read stays held; holding spends nothing.
- Still owed before a counted read: the L0/L1 gate check (ladder runner, PC), red (h) (PC), a claimed board block,
  a `--brain-home --dev` run of the counted path on the PC, and Luan's call on timing.
- Lens fold (combined A+B read, CONFIRM WITH CHANGES): random_palette draws in the test INPUT's shape, so the
  computed chance is 0 where input and output shapes differ (fixed, red added; A0/A1 keep shape today). A leak-red
  VOID returns before the beside-reports are computed: that VOID is the one summary without them.

## 22. RULING 2026-12-22 07:11:52Z (Luan, decision card): "Hold until an engine fix lands"

Card question: "When should the one counted A1 read of the brain be spent?" So the counted A1 read waits until an
engine change has turned a non-ARC (L-track) red green, by the N-8 route of ladder design section 12. This settles
the lens split in sections 15 and 21. `COUNTED_SEEDS` stays empty and no board block is claimed until then. Still to
build meanwhile: the L0/L1 gate check, red (h), and a `--brain-home --dev` run on the PC, which also records a
pre-change development score at the pin then in force (lens B's condition; never a counted before-block).

## 23. Dated note 2026-12-22: red (h) and the L0/L1 gate check built; the counted path run end to end as DEV

- Red (h): on a `brain_home` read the examinee reports section 6's R7 tuple before the first and after the last
  answer, and the runner hashes every file of the home around the examinee's whole process. A move of either, or a
  missing report, is a VOID. This holds for the main pass, A0.4's second pass and the swap pass.
- Gate check: `arc_alevel_run gate OUT --seed S`, passed to a read with `--gate OUT`. This corrects section 15's
  description of it: per ladder prereg section 3, L0 = the three G0 test files green (none skipped) and L1 = one
  committed Brain in a throwaway home learning `i.S0C0` through G2's own `attempt` (`stable` and `future_solved`).
  "Same sitting" is read as: same seed, same committed `src` and `tests` trees with nothing edited, same
  interpreter. A FAIL is never replaced by a repeat on the same seed and build.
- Driver re-pin (ladder prereg section 3 refuses a driver at any other sha): the five files are pinned by git blob in
  `GATE_DRIVERS`, taken at main 28dfb9291, replacing main 43bceb2bd for L0 and L1 only.
- L4a: ladder prereg section 0 lists it before A1, and says G-a applies to committed A-levels. A0/A1 are stateless
  (re-cut section 15), so it is recorded N/A on the gate row, not passed.
- Review: one combined A+B read of the first build, both CONFIRM WITH CHANGES, all eight findings folded (driver pin,
  nengo plugin and inherited pytest options, a test of the examinee's own branch, home hash around the process,
  live-home guard on L1, no replaced FAIL, label required, L4a named). The folds had no second read.
- Practice (DEV, never counted; cloud Linux, CPython 3.15.0b4 free-threaded, torch 2.16.0+cpu; this branch merged
  with grid 3be1d7fc0; brain seed 5, dev stream 5): `make_brain` runs on that interpreter, so the counted path no
  longer needs the PC to be exercised. Gate row: L0 103 of 103, L1 PASS (stable at epoch 11, `future` 1.0). All
  eight reads completed: no VOID, no leak, controls OK, A0 deterministic, brain and home unchanged.

  | exact at pass@2 | reservoir | percept | phi | frame |
  |---|---|---|---|---|
  | A0 (of 8) | 2 | 4 | 1 | 4 |
  | A1 dev (of 20, k = 10) | 7 | 9 | 7 | 7 |

  Outputs in `arc-a0a1-dev-1222/`; the ledger rows' `out` paths are the cloud scratch paths they were written to.
  Disclosed: the same eight reads ran once before the folds with identical counts, and two A0 reads before that
  (reservoir 2, frame 4), and one A0 reservoir read after a later start-flag change (`--job`) again gave 2, all
  outside the repo ledger. Seed 5 is now in `DEV_EXPOSED`. An A0 `PASS` in these rows is
  the instrument's (A0's bars are plumbing), not a learning score.
- What it shows: the reservoir ties its matched control (frame) on A1 on this draw, so it would earn no engine credit.
  One seed, disclosure only; it chooses nothing.
- Still not shown: a run on the PC's Windows stack, which a counted read needs first. Still owed besides: the claimed
  board block, the teach-call guard on generator-marked grids, and a re-pin through A+B when PR 108 lands. The
  section 22 hold stands.
- Repository checks, first run on this branch in a free-threaded cloud Python: two older reds of this thread's code
  found and fixed (undeclared `_fit_map` / `_fit` in the gradient-claim gate; `arc_examinee` in no self-check tier).
  Not a battery: the selected battery is still owed before main.

## 24. Dated note 2026-12-22: what an A1 pass would show, and the PC practice run

Written before any counted read. It adds no bar and changes no scoring rule: k, the arms, the credit rule and the
section 22 hold stand. It adds one reporting line, written by hand until R3 prints it.

**Why it is needed.** `demo_colour_map` (read each colour's partner off the demos, apply it to the test) solves every
A0 and A1 task by construction: the rule is one colour map, the demos show every changed colour, and no test colour
is new. So does `arc_solver`. Sections 2 and 4 and re-cut section 13 already call this a CEILING and print it beside
k. They do not say what a pass then means. This section does.

**What an A1 PASS shows, for the arm that passed:** from three demos of a task, a fresh reader taught by the brain's
own learning rule finds a one-cell colour rule and applies it, exactly and within two attempts, to a grid whose
layout it has not seen, on at least k of 20 tasks in 3 of 4 seeds. That is well above echo, constant, fill and random.
It is a check that few-shot reading works on this one family. It meets A2's A1 condition (A2 also needs L3). A pass on the percept
or frame arm alone says nothing for the reservoir.

**What it does NOT show:**
- Not reasoning, abstraction or a new skill. A lookup table of three or four entries, read off the demos, scores
  100%, so a pass at k = 10 of 20 can still be half of what the table does.
- Not a handling of anything unseen but the layout: every test colour is in the demos.
- Not that the reservoir is needed. The task needs no memory and no neighbours. Even with engine credit (reservoir
  PASS and frame FAIL, section 17) the claim is only "phi helped the few-shot reader on a task that does not need
  it".
- Not never-forgetting or self-improvement: A1 is stateless.
- Not an ARC score, and not a forecast of A6-A8.

**What an A1 FAIL shows** (controls OK): that arm misses a rule the demos determine within the colour-map family.
Section 3.2 shows only that its features can represent the map when the test pair is fitted too. A reservoir FAIL
counts against the reservoir only if the percept arm passes; otherwise section 4 labels it uninformative. That is the
case on seed 5 (percept 9 of 20, below k).

**Reporting rule.** Every A1 result, pass or fail, is printed with the `demo_colour_map` count on the same line and
with this sentence: "A1 is an entry check: a colour lookup table solves every task." It is never a headline and never
cited alone as progress toward AGI or self-improvement. The first level where no fixed baseline is the rule itself
is A2 (position rules, `CEILINGS["A2"]` is empty); `arc_solver` still solved 12 of 20
on one A2 draw (generator design, seed 1).

**PC practice run (DEV, seed 5, never counted; Windows, CPython 3.15.3 free-threaded; this branch at
ab5a67c9f merged with grid 3be1d7fc0).** Gate MET, controls OK, no VOID, no leak. Every attempt grid on all eight reads is
identical to the section 23 cloud read (made on a slightly earlier build; confidences differ in low digits), so its scores are the same numbers, not a second sample. This closes section 23's "a run on the PC's Windows
stack". Files in `arc-a0a1-dev-1222/pc/`; its 16 ledger rows are appended.

| A1 DEV, of 20 | reservoir | percept | phi | frame |
|---|---|---|---|---|
| all demos reproduced | 19 | 20 | 20 | 18 |
| test exact at pass@2 | 7 | 9 | 7 | 7 |
| cells right at attempt 1, of 127 (echo 19) | 105 | 110 | 98 | 106 |

`demo_colour_map` 20 of 20. Most failed tasks had every demo reproduced (reservoir 12 of 13, percept 11 of 11, phi 13
of 13, frame 11 of 13), so the misses are mainly on the test grid. These reads do not say why; note that teaching
stops at the first pass that reproduces the demos. One seed, disclosure only; it chooses nothing (N-3).

Review: one combined A+B read, both CONFIRM WITH CHANGES, all seven findings folded; the folds had no second read.

## 25. Dated re-pin 2026-12-22 ~21:00Z: grid interface on main 84ad400c0 (margin "solved", vote report off)

PR 108 and PR 152 landed on main (landing batch 1, selected battery green). Pin now: grid_answer.py blob
5ca6e978198aac6d4673e61b5f16e2130129a61d AND sha256 of `getsource(Brain.answer_grid_task)`
6c886a53cb73a81557857f217e2fe46afe66938d5115e6e65a7ce0333fd88d83. A read at section 19's pin (3be1d7fc0) is now
refused as VOID. R3 runs on this branch directly; no grid merge is needed. The gate drivers' blobs (section 23) are
unchanged.

- What changed for an A-read: a demo cell now counts as reproduced when its taught colour leads every other by
  ln 9, not when it is merely first, and the plateau is read on the summed shortfall. So teaching runs longer. `vote`
  and `augment` are off by default and the runner passes neither. Arms, credit rule and k stand. Section 3.2's plumbing control had moved with it: its teach fit was read by
  the interface's own check, which now asks the lead. It is again read by argmax, as section 3.2 says (red added);
  its teach still runs to the margin.
- N-2 (grid-margin-DESIGN-1221.md sections 1-2): engine reason: ln 9 is the least lead at which the colour holds half
  the softmax whatever the other scores. The value is derived and no other margin was tried, but both halves (the
  margin and the shortfall plateau) were prompted by the grid toy, which includes a recolour rule, an A1-family
  rule. Section 18's label "interface moved after an A1-family toy" stays on every A-read, and matters more here
  because this move raises A1. Reads at earlier pins are a separate block.
- Instrument check (DEV, never counted, brain seed 5, dev stream 5, cloud 3.15.0b4t; the SAME tasks as sections
  23-24; ledger rows appended, files in `arc-a0a1-dev-1222/repin-main/`): gate MET, controls OK, A0 deterministic, no
  leak, no VOID, brain and home unchanged.

  | exact at pass@2, old pin -> this pin | reservoir | percept | phi | frame |
  |---|---|---|---|---|
  | A0 (of 8) | 2 -> 6 | 4 -> 6 | 1 -> 4 | 4 -> 6 |
  | A1 DEV (of 20, k = 10, `demo_colour_map` 20) | 7 -> 13 | 9 -> 14 | 7 -> 12 | 7 -> 14 |

  A1 is an entry check: a colour lookup table solves every task.
- What it shows: on this one DEV seed every arm reaches k (not a level result, which needs 3 of 4 seeds), the no-reservoir frame arm (14) at least as high as the
  reservoir arm (13). Under the credit rule the engine would still get no credit. If the frame arm keeps passing, A1
  cannot credit the reservoir whatever the reservoir scores. The percept and frame arms, which read no
  pool, gained too (+5 and +7 on A1), so the gain is not specific to the reservoir.
- DEV reads on the ledger so far: A0 28, A1 24, plus section 23's disclosed unledgered ones.
- Not an N-8 re-read and not the section 22 release: the grid reader's stopping rule is not an engine change that
  turned a non-ARC (L-track) red green, and no other PR in landing batch 1 (136, 33, 133, 116) is titled as one. The hold stands, `COUNTED_SEEDS` stays empty. These scores choose nothing.
- Section 24's DEV table and its "case on seed 5" are at the old pin; its wording on what a pass and a fail show
  stands.
- Review: one combined A+B read, both CONFIRM WITH CHANGES, all five findings folded; the folds had no second read. The
  reads above were made before the plumbing fix; their controls were OK under the stricter check, so they stay OK.

## 26. Dated note 2026-12-23: gate-driver re-pin at main 9af75ae4d (landing batch 3)

Landing batches 2 and 3 are on main. The grid interface pin (section 25) and the three G0 test files are unchanged. Two gate drivers
moved and are re-pinned in `GATE_DRIVERS`: `taught_campaign.py` 4a755ae63ac3cf69b2353be3524ef4d2a28ec35e and
`taught_problems.py` df7c2411d225f4e27969c91bed04e5ce0fa729a0. What moved: composite word problems (`cq.*`, `hx.draw`)
were added, with refusals to teach them alone. `i.S0C0`'s items, streams and labels, and `attempt`'s steps and
predicates for it, are the same code as before.

Checked: teach, validation and future episodes of `i.S0C0` hash the same before and after on three seeds. The gate run
on the merged build (seed 5, cloud, `arc-a0a1-dev-1222/gate-seed5-main-9af75ae4d.jsonl`) gives L0 103 of 103 and L1
PASS at epoch 11, as before. No A-read was made.

The hold (section 22) stands. Batch 2's G2 stack repair is parked with no level learned, and batch 3 adds readers that
are off unless a problem names them. Neither records an L-track red turned green for the path A1 reads.

This re-pin has had no A+B read. It is owed with the next change, and before any counted read.

## 27. Dated note 2026-12-24: gate-driver re-pin at main d1dd48f23 (landing batches 4 and 5), and the section 22 condition

**Re-pin.** `taught_problems.py` moved to 7e874b047e4a34e86090bab9c84045bd8e4750dd (a posed-path record, the cap4d
scoring line and the growth door for generated ids were added). The grid interface pin and the other four drivers are
unchanged. The `i.S0C0` episode hash is the same as in section 26. Gate run on the merged build (seed 5, cloud,
`arc-a0a1-dev-1222/gate-seed5-main-d1dd48f23.jsonl`): L0 103 of 103, L1 PASS at epoch 11. The reservoir code under the grid path did change since section 25 (speed rewrites meant to be
bit-identical; slow units, off by default), so two A0 DEV reads were made on seed 5, reservoir and phi arms (ledger rows
appended): reservoir 6 of 8 and phi 4 of 8, with
attempts, confidence and passes on every task equal to the section 25 reads. This checks A0 on one seed only. No A1
read was made.

**Has the section 22 hold been released?** Luan's words were "Hold until an engine fix lands". Section 22 reads that as
an engine change that turned a non-ARC (L-track) red green, by the N-8 route. One candidate now exists: G2(ii), the
word-order problems, read MET once on 10 fresh seeds (PR 161, signed by reviewers A and B on 2026-12-23) with the
order-carrying posed reader that landed in batch 3.
- For release: it is a counted, non-ARC test, its need was dated long before the change, and the reader is on main.
- Against: the grid path never calls that reader, and the reader is off unless named. PR 161 is not yet on main, and
  it reports that the one-tick reader solved the same 10 seeds.
- Against: A1 is an entry check (section 24). On DEV seed 5 the frame arm, which has no reservoir, scored 14 of 20
  and the reservoir 13 (section 25). If frame keeps passing, the one counted read cannot credit the engine.
- Requiring the fix to reach the path A1 reads is this thread's proposed condition. Neither N-8 nor section 22 says it.
- The hold is Luan's, so this thread does not release it by its own reading. It goes to Luan on a card with the
  recommendation to keep holding until a fix reaches the path A1 reads. `COUNTED_SEEDS` stays empty meanwhile.

**Review.** One combined A+B read of sections 26 and 27 (2026-12-24): both CONFIRM WITH CHANGES, all four findings
folded above. The reviewer recommends to keep holding.

**Ruling, 2026-12-24 15:07Z (Luan, card).** "Keep holding". The option read: "The one counted A1 run waits until an
engine fix changes the part of the engine that reads ARC grids." The G2(ii) pass does not end the hold, and the
condition proposed above is now the rule for it, beside N-8. `COUNTED_SEEDS` stays empty.

## 28. Dated note 2026-12-24: re-pin at main 19d081118 (landing batch 6)

**What moved.** `Brain.answer_grid_task`'s source hash is now
e4d62fa81a4798c597552004e0d4bba5437ea80c94e3ef9c740ba6979453a18e. The diff is one docstring line (the expiry date of
the unused `carry` and `augment` keywords, 2026-12-31 to 2027-02-28); no code line of the method changed.
`grid_answer.py` keeps its blob. Two gate drivers moved: `taught_campaign.py` to
c99e0699260505bad315941f1ec8f76437c63817 (one comment) and `taught_problems.py` to
bea3dae9065bdbbc0a30b267d8b7e0a982d0fd05 (new problem families and fillers). The `i.S0C0` episode hash is unchanged.
No file under `reservoir/` moved in this landing.

**The hold stands.** Nothing in batch 6 changes the grid path's code, so the 15:07Z ruling is not met. The new online
ridge reader serves posed problems only. Owed before a counted read: an A+B read of this re-pin.

**Checks** (merged build, cloud): gate on seed 5, L0 103 of 103, L1 PASS at epoch 11
(`arc-a0a1-dev-1222/gate-seed5-main-19d081118.jsonl`). The exam's own tests, the move gate (410), the self-check stage
and the gradient-claim gate pass. No A-read was made.

## 29. Dated note 2026-12-24: gate-driver re-pin at main f204597ee (landing batch 7)

`taught_problems.py` moved to c9cdef8d95b10cd5322b344833f622ade1d796ac: four comment lines, no code.
The other drivers and both grid pins are unchanged, and so is the `i.S0C0` episode hash. No file under `reservoir/`
moved. The hold stands: batch 7 does not change the grid path's code. The A+B read owed in section 28 covers this too.

**Checks** (merged build, cloud): gate on seed 5, L0 103 of 103, L1 PASS at epoch 11
(`arc-a0a1-dev-1222/gate-seed5-main-f204597ee.jsonl`); the same four test groups as section 28 pass (move gate 411).
No A-read was made.

## 30. Dated note 2026-12-25: gate-driver re-pin at main ff35cfead (landing batch 8)

`taught_problems.py` moved to 13335de4975cf8318e5438c8f356ecc8b8ff8ce9: the grow-on-failure test's `gf`
problems were added. The other drivers and both grid pins are unchanged, and so is the `i.S0C0` episode hash. No file
under `reservoir/` and no line of `engine/brain.py` moved. The hold stands: batch 8 does not change the grid path's
code. The A+B read owed in section 28 covers this too.

**Checks** (merged build, cloud): gate on seed 5, L0 103 of 103, L1 PASS at epoch 11
(`arc-a0a1-dev-1222/gate-seed5-main-ff35cfead.jsonl`); the same four test groups as section 28 pass (move gate 412).
No A-read was made.

## 31. Dated note 2026-12-25: main dbd4dd6bb (landing batch 9), no re-pin

No gate driver and neither grid pin moved, and no file under `reservoir/` did. `engine/brain.py` changed so that more
learner records are saved to and restored from a home at a restart. Red (h) hashes the whole home, so those records are
inside its check. The hold stands: batch 9 does not change the grid path's code. Merged build (cloud): gate on seed 5,
L0 103 of 103, L1 PASS at epoch 11 (`arc-a0a1-dev-1222/gate-seed5-main-dbd4dd6bb.jsonl`); the same four test groups as
section 28 pass (move gate 413). No A-read was made.

## 32. Dated note 2026-12-25: gate-driver re-pin at main 549f93111 (landing batch 10)

`taught_problems.py` moved to d11f5e841305142fc6365c97f6dd7eb8eb223a0b: the shared-brain test's `gs` problems
were added. The other drivers and both grid pins are unchanged, and so is the `i.S0C0` episode hash. No file under
`reservoir/` moved. `engine/brain.py` changed in what a restart restores and saves (recall store, time clock), not in
the grid path. The hold stands. The A+B read owed in section 28 covers this too. Merged build (cloud): gate on seed 5,
L0 103 of 103, L1 PASS at epoch 11 (`arc-a0a1-dev-1222/gate-seed5-main-549f93111.jsonl`); the same four test groups as
section 28 pass (move gate 414). No A-read was made.

## 33. Dated note 2026-12-28: gate-driver re-pin at main 0b5926467 (landing batches 11 to 15)

Two drivers moved. `taught_problems.py` to 93b07d84f21b7b86c2760047269aa3815d7df31b: spare exam texts for the
`gs` problems. `test_g0b_route_consumption.py` to c7cd247d41e0c48d6555707bb2598dae58544ff5: a fixture that
frees each test's brain, no assertion changed. The other three drivers and both grid pins are unchanged, and so is the
`i.S0C0` episode hash. No file under `reservoir/` moved. `engine/brain.py` gained night practice (off by default)
and a chat answer for posed problems, and its lifelong learner no longer prunes; none of these is in the grid path. The
hold stands. The A+B read owed in section 28 covers this too. Merged build (cloud): gate on seed 5, L0 103 of 103, L1
PASS at epoch 11 (`arc-a0a1-dev-1222/gate-seed5-main-0b5926467.jsonl`); the same four test groups as section 28 pass
(move gate 416). No A-read was made.

## 34. Dated note 2026-12-29: gate-driver re-pin at main 2b8887865 (landing batches 16 to 21)

`taught_problems.py` moved to df31ddd6b895592912e50365d871f21a2ac6d64f: more `gs` slots, a declared purpose for reading
`future_d`, and the memory problems. The other drivers and both grid pins are unchanged, and so is the `i.S0C0` episode
hash. `reservoir/recurrent_pool.py`, which the grid path uses, changed: one block moved into a helper, and a rebuild
can now replay units that left. Neither is meant to change what a fresh pool computes, so two A0 DEV reads were made on
seed 5 (ledger rows appended): reservoir 6 of 8 and phi 4 of 8, with attempts, confidence and passes on every task
equal to the section 25 reads. This checks A0 on one seed only.

The hold stands: this change is about restarts, not a fix to how the engine reads grids. The A+B read owed in section
28 covers this too. Merged build (cloud): gate on seed 5, L0 103 of 103, L1 PASS at epoch 11
(`arc-a0a1-dev-1222/gate-seed5-main-2b8887865.jsonl`); the same four test groups as section 28 pass (move gate 426).
No A1 read was made.

## 35. Dated note 2026-12-29: gate-driver re-pin at main 29894fac9 (landing batches 22 to 26)

`taught_problems.py` moved to 9efb69b5224ec03000ba405caa92fc3aa335162c: new "say it back" and stated-lesson
problems, and a rule on which `gs` problems may share a home. The other drivers and both grid pins are unchanged, and
so is the `i.S0C0` episode hash. No file under `reservoir/` moved. The hold stands: these batches do not change the
grid path's code. The A+B read owed in section 28 covers this too. Merged build (cloud): gate on seed 5, L0 103 of 103,
L1 PASS at epoch 11 (`arc-a0a1-dev-1222/gate-seed5-main-29894fac9.jsonl`); the same four test groups as section 28
pass (move gate 434). No A-read was made.

## 36. Dated note 2026-12-30: gate-driver re-pin at main 6e7491058 (landing batch 27)

`taught_problems.py` moved to a17cca6513c15b6a2bfcbc29dc24ec9171f75fda: problems whose rule the owner says.
The other drivers and both grid pins are unchanged, and so is the `i.S0C0` episode hash. In
`reservoir/recurrent_pool.py` only the join calls changed (their `coin` argument has no default now); the grid path
joins no unit. The hold stands: this batch does not change how the engine reads grids. The A+B read owed in section 28
covers this too. Merged build (cloud): gate on seed 5, L0 103 of 103, L1 PASS at epoch 11
(`arc-a0a1-dev-1222/gate-seed5-main-6e7491058.jsonl`); the same four test groups as section 28 pass (move gate 436).
No A-read was made.

## 37. Dated note 2027-01-01: grid method re-pin at main f9fccb6de (to landing batch 31)

**Re-pin, a code change.** `Brain.answer_grid_task`'s source hash is now
8f76ab2938a463ea56926aa9e43c6077a8721d2e09445646d088c7665d40cc09. The method now takes its reservoir copy from
`Brain._grid_pool()`, which refuses a brain on the slow quarter and otherwise returns the same deep copy as before.
The method hash does not cover `_grid_pool` itself. `grid_answer.py`, all five gate drivers and the `i.S0C0` episode
hash are unchanged, and no file under `reservoir/` moved. Git reported no conflict on this merge, so the pin has to be
checked after each landing, not only when a conflict is reported.

**Checks** (merged build, cloud): gate on seed 5, L0 103 of 103, L1 PASS at epoch 11
(`arc-a0a1-dev-1222/gate-seed5-main-f9fccb6de.jsonl`); the same four test groups as section 28 pass (move gate 436).
Two A0 DEV reads on seed 5 (ledger rows appended): reservoir 6 of 8, phi 4 of 8, with attempts, confidence and passes
equal to the section 25 reads on every task. One seed, A0 only. No A1 read was made.

**The hold stands.** The helper adds a refusal; it does not change how the engine reads grids.

**Review of sections 28 to 36.** One combined A+B read by a helper of this thread (2027-01-01, static checks only):
confirmed, with one omission. Section 34 should also name `reservoir/criticality_regulator.py`, which gained
`state_dict` and `load_state_dict`. The same read found the code change recorded here. Owed before a counted read: an
A+B read of this section.
