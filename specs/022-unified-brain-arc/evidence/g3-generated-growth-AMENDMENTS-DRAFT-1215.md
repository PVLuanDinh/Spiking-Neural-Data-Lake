# G3 amendments (l), (m), (n) for growth inside a G10 sitting: DRAFT r0, 2026-12-15 (PRE-DATA, nothing built or run)

Asked by the coordinator 08:43Z after T6b design r1 (g10-t6b-in-sitting-growth-DESIGN-1215.md sec 4; PR 23 50dd30b02):
draft (1) and (2) now, and (3) a reviewed G3 budget rule as the alternative to waiting on (h)'s read. Code read at
held head H' 248df83f4. When lenses A and B confirm, each enters `g3-growth-loop.md` as a dated amendment; until
then nothing here binds and no code changes. Scope of all three: the ENGINE PATH of G10 (`engine_generation`,
`g10_engine_binder`), on throwaway homes only; the canonical arm path, (h), C16 and CANONICAL_PROBLEMS are unchanged.

## (l) Generated capacity problems may be posed for growth (against the CANONICAL_PROBLEMS pin)

**What changes.** The pin (growth_loop.py:1507-1512) says the posed path's allow-list is closed: "never 'any
Problem', no generated or unregistered problem". (l) adds ONE second closed list, not "any Problem":
`GENERATED_GROWTH_FAMILIES = ("cap4d",)`. An id is admitted for growth iff all of:
1. `pg.is_generated(pid)` and its family is in the list (cap4r and cap4 stay out until named by a dated line);
2. the id is a SERVED id of the committed table (`readout/capacity_table.json`), so its CAPACITY proof and its
   witness check passed at generation time (capacity_family.py: proof, witness, end check);
3. `pg.scoreable(pid)` passes, i.e. `CAP_IN_SET` is True: G2's author's dated line on PR 19 moving the family into
   the registered set is a PRECONDITION; (l) does not set it;
4. the family's C16g control (below) has PASSED, recorded by a dated line naming its sha.
CANONICAL_PROBLEMS and its identity check stay byte-identical; a subclass `GeneratedGrowthAdapter` replaces only
the identity check with 1-4. Every other construction check (canonical learner class, stack, seed, width, t_post,
response order, ONE construction epoch, the COMPLETE ITEM SET: distinct texts == `n_teach_codes`, labels in the
responses) is inherited unchanged. The seed check (`seed_block`) is unchanged.

**Consequent fix, not a rule.** `bind_engine` builds RetentionSets with `tp.PROBLEMS[pid]` for every actor on the
owner (growth_loop.py:1844); under (l) it resolves through `pg.resolve`, so a held generated actor does not break a
later bind. Registered ids resolve exactly as today.

**C16g, the family's port control (C16's row, carried to a capacity family).** On fixture seeds 9900-9907 (C16's
fixture seeds; exposed, never confirmatory) and on N = 8 served cap4d ids drawn by a string-keyed stream from
worlds 0 and 1 only (never a G10 run, check or spent world): the bare canonical learner reading the id's OWN
committed witness units through the grown port learns the id to G2's solved predicate, learning OFF at evaluation.
Reds, each must hold on every cell: (a) the same units masked off: unsolved (the proof says no readout setting
solves it, so this red is certified, not measured); (b) incapable planted units of equal count and norm, each a
function of one word slot and CERTIFIED incapable by the exact lift certificate on the augmented code before the
run: unsolved. Null: port None, byte-identical incumbent. PASS = the witness arm solves on at least 7 of 8 cells
and both reds hold on all 8; a witness that cannot be embedded as first-crossing units (C16 R1) is REFUSED, not a
pass. ACCEPTANCE IS NOT SOLVABILITY: C16g shows the port can carry a solution, not that the grower finds one.

## (m) In a sealed sitting, the attempt epoch is fed by the scorer (against the pre-frozen schedule)

**What changes.** `bind_engine` requires a "pre-frozen teaching schedule" (growth_loop.py:1784-1789): the adapter
teaches its own epochs. In a sealed sitting the scorer serves and labels every presentation, so (m) defines a
second schedule kind, `scorer_v1`, allowed only inside `engine_generation.examinee_session` (refused elsewhere):
1. **Frozen by the scorer, not the examinee.** The item order is the scorer's, fixed by the job (problem, seed,
   split, cap) before the examinee boots. The examinee never chooses, reorders or skips an item, and teaches only
   items the scorer served in THIS sitting (no held-out or validation text is ever taught).
2. **One attempt = one scorer pass** of `n_teach_codes` consecutive taught presentations (cap4d: 4). After each
   attempt the loop does exactly what GrowthLoop does after a failed attempt: judge (the problem's solved
   predicate on the taught items, learning off), diagnose, and grow under the problem's budget (rule (n)).
3. **Every presentation is charged.** Each scorer presentation is charged `teach_ticks` to the sitting's B before
   it is taught (as today). Any training of a candidate unit or replay inside growth (the unit arm's training
   epochs, refit) is a presentation of an already-served item: it is charged `teach_ticks` each BEFORE it runs,
   and reported apart as `replay_presentations`. Whether G10's cost counts them is G10's line (owed, N36 sec 25),
   not G3's; G3 only guarantees none is free and none is hidden.
4. **Same writer.** Births are G3/G7 rows written through the existing lake writer before installation; guard 2
   and `taught_refusal` apply unchanged.

## (n) A flat budget for generated growth on one home (the alternative to beta; against (h) 1 and 9)

**What it replaces, in scope only.** (h) 1: "second growing problems stay refused" until beta is read; (h) 9: G3
gives no part-, run- or dated-scoped value and does not count pre-opening. (n) is a NEW RULE for one scope, by its
own reviewed amendment, not a value of beta and not a pre-opening:
1. **Scope marker.** A ledger is in (n)'s scope iff its FIRST row is a `budget_rule` row `{"rule":
   "flat_first_gen_v1"}`, written before any problem row, one-way (never removed, never written later; a ledger
   with problem rows refuses it). Only the G10 engine path writes it, on a fresh throwaway home at generation 0.
2. **The rule.** On such a ledger every problem's budget is `values.first` (FIRST_BUDGET, 52, G3's pre-registered
   value), whatever was solved before; `k_max` fresh budgets per problem lifetime as now; beta never enters.
   Only ids admitted by (l) may be opened there (a registered id refuses).
3. **Walls.** (h)'s setting and check halves refuse a ledger carrying the marker (as (h) 10 for composites); a
   marked ledger's spend is never (h)'s m, never a baseline for any unmarked ledger, and is labelled
   "flat budget (n), not beta" in every report. Composite rows refuse on a marked ledger.
4. **Why flat, stated.** (n) gives up beta's adaptivity: a later problem never gets more or less than 52. Total
   growth on a home is bounded by 52 x k_max per problem opened, so it grows with the number of problems, not
   capped per home (the owner's scale goal). The cost of a too-small 52 is a censored, unsolved sitting, read as
   such; the cost of a too-large one is units, counted on every row.

**Alternative (n'), not recommended.** A per-id budget from the certificate: whole batches covering the id's
smallest witness k* times a fixed margin. It is tighter but the margin is a new hand value.

**Alternative (n''), wait.** G waits on (h)'s read, whose preconditions (points 4, 5, 8) are open.

## Questions for the lenses

Q1. (l): are conditions 1-4 and C16g enough to replace the pin's "never generated" for this scope? Is N = 8 ids x
8 seeds and 7 of 8 right?
Q2. (m): is `scorer_v1` a faithful replacement for "pre-frozen" (no examinee choice, no leak, nothing free)?
Q3. (n): is a scoped flat-first rule admissible as a reviewed amendment against (h) 1 and 9, with the walls in 3?
Or (n') / (n'')?
Q4. Anything here that changes a G10 value rather than a G3 one.

## r1: lens round 1 (A and B, Opus subagents, 2026-12-15) folded. This section rules where the text above differs.

Verdicts: (l) A and B CONFIRM WITH CHANGES; (n) A and B CONFIRM WITH CHANGES; (m) A CONFIRM WITH CHANGES, B REJECT
as written. (m) is redrafted below as (m) r1 for round 2.

### (l) r1
- L1 (A1, B4). C16g's bar is EVERY cell, as C16's ("the every-seed pass rule stays", g3-c16-port-control-1205.md).
  Sample: 8 ids, each paired with one fixture seed (id i on seed 9900 + i), 8 cells; PASS = witness arm solves on
  8 of 8 and both reds hold on 8 of 8. Stack OFF, as C16 (Fold 2); the verdict binds to that configuration.
- L2 (A2, B3). There are no committed witness units: the table holds quads only. C16g recomputes the witness with
  `capacity_family.witness` on the fixture seed's own canonical learner, with `others` = every other served id of
  the id's world in the committed table (pinned by the table's provenance digest) and the pinned PC solver. The
  units are installed AS BUILT (GrownUnits, window 12, LP thresholds), never re-embedded through `c16_embed`
  (window 6 would drop the LP's guarantee); each cell first refuses unless `check_witness` latency-silence holds
  on that seed. Outputs start at zero and are LEARNED (C16 R7); planted outputs would solve by construction.
  Fold 3 (reds re-read at the horizon the sitting can teach under (m)) and Fold 4 (embedded = static witness
  agreement; here: installed units agree with `check_witness`) carry.
- L3 (A3). Red (a) masked is MEASURED, not declared.
- L4 (B4). Red (b) incapable units are built from the id's own `cap_quad` buckets (one word slot each), certified
  incapable by the exact lift certificate on the augmented code before the run. `future_solved` adds nothing for
  gen ids (splits reuse the 4 taught texts, taught_problems.py:272): reported, not a criterion.
- L5 (A4). Worlds: the cap4d table holds worlds 0 and 1 (exposed dev); C16g reads only them. N36.2's new check
  worlds need the table regenerated: a regenerated table (new provenance digest) re-runs C16g on its own new
  worlds before any sitting on them; no carry-over is assumed. Condition 4's sha = the table digest + C16g record.
- L6 (B1). Identity is by id, not object (`pg.problem` builds a new Problem per call): `kind == "gen"`, family in
  GENERATED_GROWTH_FAMILIES, id in the committed served table.
- L7 (B2). Every registered-id site on the posed/growth path takes ONE resolver `admitted_problem(pid)` =
  registered by object identity, else (l)-admitted by L6, else refused; never `pg.resolve` wholesale (composite
  and same_home refusals stay). Sites at H: growth_loop.py:1844; posed_problem.py:416, 664, 1489-1494, 2183, 2234,
  3140, 3158; brain.py:6860, 7092, 7288-7292, 7310-7312, 7396, 7432, 7519-7531; engine_generation.py:854. A red
  per site family (bind, admit/birth, consolidate/retire, held read, fork).
- L8 (A5). The pin's comment is amended to point to (l). `CAP_IN_SET` is one switch for cap4r, cap4 and cap4d
  (problem_generator_pure.py:331): (l) admits only cap4d; cap4r/cap4 stay refused by the list even when it is True.

### (n) r1
- N1 (A10). Stated plainly: **(n) loosens (h) point 1 within its scope, by dated pre-data amendment.** Its effect
  equals what (h) 9 calls pre-opening (every problem gets `first` = 52); it is admissible only because it is a
  reviewed, scoped rule using a value already in the pre-registration, which (h) 9 anticipates.
- N2 (B12). Marker predicate: written before any NON-STANDING problem row (the percept grower's standing
  "percept" open row and percept "unit" rows may precede it); one-way; a ledger with any non-standing problem row
  refuses it. Restart: append-only, lake order.
- N3 (A11). Walls in code, each with a red: (i) only `engine_generation` (G10 engine path, throwaway home,
  `assert_not_live_home`) may write the marker; any other caller refuses; (ii) an UNMARKED ledger still raises
  BETA_UNSET after a positive solve; (iii) `open_composite` and `Grower.accept_values` refuse on a marked
  ledger; (iv) `readiness(ledger=)` agrees with `budget_for`. (h)'s runners refusing the marker is OWED with (h)
  point 10 (no runner exists). A marked ledger's results are never a G3 read of any kind (primary, sequence,
  baseline); `baseline` rows written there carry `"flat budget (n), not beta"`.
- N4 (B13, A12). Bound as built: no src caller runs `new_teaching` for a taught problem, so a problem spends at
  most 52 in practice; the retry rule freezes growth on a second run under the same budget. Sitting copies
  inherit the carried ledger and are discarded: a copy's spend never returns to the home, so each sitting can
  spend up to the problem's remaining budget ON THE COPY only. Reported per home: total units admitted (carried)
  and per sitting (discarded), never summed. `pose_taught`'s projection-table bound is unchanged.
- N5. (n) is preferred over (n') (a hand margin) and (n'') (blocked on (h) 4, 5, 8) by both lenses.

### (m) r1 (redraft after B's REJECT; for round 2)
Facts taken (B5-B10, A6-A9): GrowthLoop.run is a PULL loop (`learner.attempt(epochs)`, growth_loop.py:1468-1525);
`take` PUSHES one callback per turn (sealed_exam.py:219-246); diagnosis is refused on counted runs (GATE10); the
only training inside growth is `grown_source`'s offline `trace_train` (20 epochs x items per candidate, reported
as evals, never presented to the brain); there is no posed refit; the examinee routes and teaches the CHAT
learner, not the posed actor; `bind_engine` journals the whole schedule and refuses drift.
1. **No loop rewrite.** The examinee inverts `take` into a pull source: `take` runs on a worker thread whose
   per-turn callback hands the served turn to a bounded queue and waits for the answer; the adapter's
   `attempt(epochs)` pulls `epochs x n_teach_codes` served turns from that queue, answers each through the POSED
   actor's read, teaches it through the posed actor's learn, and returns. GrowthLoop, its run rows, retry rule,
   a_max/idle, terminal states and trial hooks are unchanged. No second process (the examinee's child check holds).
2. **Schedule kind `scorer_v1`.** The factory journals `{"schedule": "scorer_v1", "job": <scorer job digest>}`
   instead of texts; restore refuses a different kind or digest. Refused outside `examinee_session`.
3. **Diagnosis OFF** (GATE10): every unsolved attempt grows until the budget is spent; stated in every report.
4. **Judge.** `attempt` returns solved iff the posed reads of the last `n_teach_codes` served turns all matched the
   labels the scorer delivered with them. This is NOT G2's predicate: rows write state `SOLVED_SERVED`, never
   `SOLVED`, and fire no `solved_sink`. The scorer's own closed row stays the sitting's verdict.
5. **What is G10's, not G3's (A8, B8, B10).** G3 guarantees only that nothing is hidden: each served turn is
   charged `teach_ticks` before it is taught (as today); each batch's offline `trace_train` work is known before
   the draw and REPORTED on the row as `growth_evals`; judge reads are the served turns' own routes (no extra
   read). Whether `growth_evals` is charged to B, and the examinee being told the problem id and an admission
   seed in SEED_BLOCK (argv), are G10 values that N36.2's dated cost line must adopt before any sitting.
6. **No held-out reads (A7).** RetentionSets and amendment (i)'s checks on this path read only (l)-admitted gen
   ids, whose validation and future texts are their taught texts (taught_problems.py:272): no unserved text.
   A registered id on a marked home is refused (n 2), so no registered retention read occurs.
7. **Where growth carries (A9).** TRAIN on the carried home grows under the pre-frozen schedule (driver-side
   TaughtPose); KEEP/EXAM sittings grow under `scorer_v1` on discarded copies. One ledger, two schedule kinds,
   each named on the problem's bind row; `units_admitted` on a sitting row counts sitting growth only.
Size (B): (l) ~400-500 lines + reds; (m) r1 ~300-400 (pull adapter, posed routing in the examinee, binding
kind) + reds; (n) ~100-150 + reds.

## r2: lens round 2 (A and B, 2026-12-15). (l) and (n) CONFIRMED WITH CHANGES (folded below, entered as G3
## amendments (l) and (n)); (m) r1 REJECTED by B (A: CONFIRM WITH CHANGES, three blocking) -> (m) r2 owed.

(l) r2 folds: L9 (A L-1) a sitting row on an (l)-admitted id carries `port_control: "C16g, stack OFF"` unless
C16g was read at the sitting's own stack configuration; the sitting never claims a control it did not have.
L10 (A L-2) for gen ids G2's solved predicate reads only the 4 taught texts (no generalisation): stated beside
"acceptance is not solvability". L11 (B L-b) a cell whose fixture learner already reads every item right
(`witness` returns ()) is REFUSED, never passed. L12 (B L-c) `check_witness` is run on the witness AS BUILT
(planted outputs); the learned arm then zeroes the outputs.
(n) r2 folds: N6 (A N-1) N1 now reads: (n) loosens (h) 1 AND sets aside, within its scope only, (h) 9's "G3 gives
no part-, run- or dated value" and "pre-opening is never counted"; (h) 9 did not anticipate it (it named a
composite rule). N7 (A N-2) red: `baseline()` and `_positive_solve_exists` are never read for a marked ledger;
`readiness(ledger=)` takes the marker branch (B N-a). N8 (B N-c) N2's predicate is over `kind == "problem"` rows
other than the standing percept row, and the grower's pose rows. N9 (B N-b, M2) N4's sitting bound: a problem the
home has already run is a RETRY on the copy (one attempt, then paused, growth_loop.py:1479-1486), so copy growth
occurs only for ids never run on the home; G10's slots give KEEP/EXAM ids never taught as TRAIN (generator slot
rule), and a sitting on an id already run on the home is refused, not silently growth-free.

### (m) r2 (for lens round 3; replaces (m) r1)
Each point names the round-2 finding it answers (A M-n, B Mn).
1. **One new loop branch, named (A M-1, B M1).** GrowthLoop gains `served=True` (only with schedule `scorer_v1`).
   When `attempt` reports a served solve, the loop writes op `attempt` with `served_solved: true` and
   `set_state("SOLVED_SERVED")` (open stays True), then RETURNS: no `on_solve`, no sleep-save row, no
   `_tell_solved`/`emit_solved`, no `solved_sink`. Reds: the fold never yields SOLVED from a served solve;
   `baseline`, `_positive_solve_exists`, `run`'s open check, `_may_grow`, `readiness`, grower.py:1889 and
   `_run_taught` treat SOLVED_SERVED as not SOLVED. Size +~60 lines.
2. **Sitting end without a G3 verdict (B M5).** A scorer `spent` or `done` reaching `attempt` raises
   `SittingClosed`; the served branch catches it, writes `set_state("CLOSED_SERVED")` (open stays True, never
   UNSOLVED or SOLVED) and returns. An attempt cut short writes no solved row of any kind (A M-5).
3. **Protocol (B M5, M6).** `take` runs on a DAEMON worker thread that never touches the brain. Worker -> main:
   TEACH(turn) after the callback charged it to B, READ(episode), SPENT, DONE, always one terminal sentinel in a
   `finally`. Main -> worker: ANSWER(text), ABANDON (posted in the main thread's `finally` on any error; the
   worker then lets `take` end and the sitting is recorded abandoned, never censored or solved). `attempt` takes
   `owner._r2_lock` per turn (teach or read), never while waiting on the queue. Every served READ episode is
   answered by the posed read on the main thread, inside or between attempts.
4. **Drain, no examinee skip (A M-5, B M5).** After the loop returns (served solve, budget spent, paused), the
   main thread keeps answering reads and teaching every served teach turn (each already charged), with no growth,
   until SPENT or DONE. No served turn is dropped.
5. **`epochs` pinned (A M-4, B M6).** One attempt = one scorer teach epoch (the scorer's teach phase before its
   read phase); `attempt(1)` only. The judge (A M-6): solved iff the posed answers, taken BEFORE each item's
   teach with learning on between items, matched the served labels on every teach EPISODE of that epoch. Not
   G2's predicate.
6. **Labels only from the wire (A M-2, B M4).** Under `scorer_v1` the adapter's `_texts/_labels` start EMPTY and
   are filled only from served teach turns of this sitting; `grown_source` trace-trains only on served
   (text, label) pairs; the loop's pre-attempt growth (growth_loop.py:1490-1500) is skipped until one full
   served epoch exists. The examinee never computes a label from the id (`pg.label` is not called on this path;
   red: monkeypatched `pg.label` raising does not fail a sitting).
7. **Binding (B M3, M7).** `scorer_v1` binds only an id never bound on the home (KEEP/EXAM ids; a pre-frozen-bound
   id refuses, as does a retry, (n) N9). The factory journals `{"schedule": "scorer_v1", "job": digest}`; the
   digest comes by argv, is self-declared, and the DRIVER checks it equals the job it sent before counting the
   row.
8. **G10's values, listed for N36.2's dated cost line (A M-3, A8, B8, B10).** (i) read turns are answered by the
   POSED actor, not the chat learner (the examinee G10 measures changes); (ii) the examinee is told the problem
   id and an admission seed in SEED_BLOCK by argv; (iii) whether `growth_evals` (offline trace_train work, known
   before each draw) is charged to B. G3 guarantees none is hidden; G10 decides.
9. Unchanged from r1: diagnosis OFF (GATE10); scorer owns order; no unserved text (gen splits = taught texts);
   TRAIN grows pre-frozen on the carried home, sittings grow on discarded copies.
Size: (m) r2 ~450-550 lines + reds (loop branch, pull adapter, protocol, drain, binding kind, driver digest check).

### (m) r3: lens round 3 folded (A and B CONFIRM WITH CHANGES, blocking items answered here). Amends (m) r2.
- R1 (A F1, B4). **Served teaching is never inside a trial.** Under `scorer_v1` every served teach turn is taught
  on the COMMITTED posed actor; a trial bracket (`_open_trial`/`trial_discard`) wraps only a batch's admission,
  and a refused or discarded trial retires the batch, never served teaching. **The held retention guard is OFF on
  `scorer_v1` sittings** (G3 rule change, stated): its reads would use other ids' unserved texts with
  examinee-computed labels. `bind_engine` builds no RetentionSets for other actors on this path. Retention of
  the home stays judged where it is today, on the carried home in TRAIN (pre-frozen, guard on). Red: a held copy
  with a refusing guard leaves every served turn's teaching in place. `SittingClosed` inside an open trial
  discards the trial (batch retired, spend row stands) before CLOSED_SERVED.
- R2 (B1). **Served constructor path.** `CanonicalGrowthAdapter.served(owner, problem, *, n_codes, ...)` sets the
  served mode BEFORE the item build and skips growth_loop.py:1726-1739; `n_codes` comes by argument (cap4d: 4,
  a family constant), never from `problem.items`/`teach_epochs`. The complete-item-set check moves to the first
  full served epoch: distinct served teach texts == n_codes and every label in the responses, else the sitting
  refuses. `pose_taught`'s `n_codes` setdefault is not reached on this path (red: `pg.label` and
  `problem.items` raising do not fail a served sitting).
- R3 (B2). `grown_source` rebuilds its items on EACH draw from the de-duplicated served (text, label) pairs.
- R4 (B3). `bind_engine` and posed_problem.py:985-1012 accept one more config form, `{"schedule": "scorer_v1",
  "job": digest, "projections": ...}`, and nothing else new. `TaughtSitting` refuses a non-tuple schedule (red: a
  string schedule no longer passes the equal-epoch check on characters).
- R5 (B5). The job digest is an HMAC under a random key that never leaves the driver; the examinee gets the HMAC
  only and cannot recover the seed; the driver recomputes and compares before counting the row.
- R6 (B6, A F3). The served solve writes `record_attempt(pid, False, ..., served_solved=True)`; the commit body's
  `solved` is False on this path and `served_solved` carries the flag.
- R7 (B7). Turns are handled exactly as today's callbacks (route every turn, teach only labelled final turns);
  the served attempt keeps a one-message lookahead: an epoch ends at the first READ after its teach turns, or at
  `done`/`spent`. READ turns are learning-off and never enter the served items (A F4).
- R8 (B8). **Every charge is made by the worker.** `TickBudget` is touched only on the worker thread; a charge
  the main thread needs (e.g. `growth_evals`, if G10 adopts it) is a CHARGE(n) message the worker applies before
  releasing the next turn, answering SPENT if B cannot pay.
- R9 (B9). ABANDON ends the sitting by the examinee process exiting; the scorer sees EOF and records it
  abandoned. Red.
- R10 (B10). The served attempt is a separate body; the pre-frozen `attempt` and its whole-call lock stay
  byte-identical (red).
- R11 (A F2). Point 8's G10 values gain: (iv) TEACHING also moves from the chat learner to the posed actor; (v)
  the stop rule: sitting growth stops at the first served solve even if the scorer's read then fails; (vi) no
  retention guard inside a sitting (R1).
Size: (m) r3 ~550-650 lines + reds.

### (m) r4: confirm round (A and B CONFIRM WITH CHANGES, nothing blocking) folded. Amends R1-R4 and R6 of r3.
- R1' (A F1, B2). A `scorer_v1` pose gets NO `_held` entry, so no trial ever opens on this path: no
  `_open_trial`, no `after_attempt`/`_guard_retention` wiring, no `_backstop` or `_guard_taught` trial reads, no
  commit or discard rows. Admission is the plain (non-trial) admit with guard 2 unchanged. The "SittingClosed
  inside an open trial" clause is struck. Red restated: a copy of a home holding SOLVED problems, given a
  `scorer_v1` sitting, writes no trial or commit rows, and every served turn's teaching stands.
- R2' (B1). On the served path every site that reads the problem's own items reads the de-duplicated served
  pairs instead: the door's admission silence check (`fires_on_taught`/`may_fire_on_taught`,
  posed_problem.py:140-155, 3140, 3158), `teach_cap_for` (976, 1494) with the cap computed from n_codes, and
  `crosses` (growth_loop.py:2020); the `PosedActor` registered-problem check (2183-2186) goes through (l)'s
  `admitted_problem`; `_held` (1669) is not reached (R1'); the bound `diagnose` (2216-2221) is not reached
  (diagnosis OFF) and refuses if called. Red: `problem.items`, `problem.teach_epochs` and `pg.label` raising
  fail no served sitting through admission, teaching, judging and reads.
- R3' (B4). A draw before the first full served epoch refuses (no growth before one served epoch, as r2 point 6).
- R4' (B3). Served sittings use a new arm class `ServedSitting` (per_epoch = n_codes), with its own branch in
  `run_stream`'s isinstance dispatch (engine_generation.py:741); `TaughtPose`/`TaughtSitting` are unchanged
  except the refusal of a non-tuple schedule (red); `bind_engine`'s tuple check (growth_loop.py:1802-1815)
  gains the `scorer_v1` branch.
- R6' (A F3). No commit row exists on this path, so the "commit body" clause is struck; `record_attempt(...,
  served_solved=True)` passes through `**report` unchanged. Red: the attempt-cap fold does not count a served
  solve as a failed attempt.

## Sample size (P1)

Dated 2026-12-21 (reviewer B's objection on PR 102; nothing has run). This file registers C16g ((l) and r1 L1); g3-growth-loop.md
takes it in by reference. C16g is built and has not run; no C16g seed may be claimed before this section (reviewer D).
Numbers below are those L1 already fixes; nothing is invented.

- One-shot: one fixed block of 8 cells (id i on fixture seed 9900 + i) read once, because C16g is a positive control
  with an every-cell bar (L1, as C16), not an estimate of a rate.
- Measured SD: none. Each cell is a binary PASS/FAIL; no pilot has measured anything.
- Effect: the witness arm solves a cell and both reds hold on that cell.
- Target: PASS only on 8 of 8 cells with both reds 8 of 8 (L1). If each cell passes independently with probability q,
  P(PASS) = q^8 = 0.66 / 0.85 / 0.92 at q = 0.95 / 0.98 / 0.99: a sound port with a per-cell failure rate of 5% fails
  the control about one time in three. This is stated before data; it sets no new bar.
- Looks: one. Spending: none (one look). Futility: none (one look). Cap: 8 cells; a crash re-runs the same cell.

Dated 2026-12-21 (reviewer C, before any C16g seed). The gate for a C16g seed claim is this section (first committed on
PR 102 at b796e73db); g3-growth-loop.md cites it. A FAIL reads "port carrying the family's solution NOT SHOWN", with each
failed cell and its cause listed (witness arm unsolved, red (a) or red (b) broken, REFUSED embedding); never "the port is
unsound": at q = .95 a sound port fails about one time in three.
