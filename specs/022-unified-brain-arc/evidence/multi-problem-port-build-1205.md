# Multi-problem posed port: BUILD RECORD (PR 23)

Design: `specs/022-unified-brain-arc/evidence/multi-problem-port-design-1205.md` on PR 30, as confirmed by
reviewers A and B at b86631ef (relay 2026-12-05). One builder: this thread, on PR 23. No second port (P2).
Any departure from the design is a dated amendment to it. First use on a Brain and lifting the live-home
taught refusal are Luan's own yes. Nothing here runs on, reads or writes the live home.

STATUS (2026-12-05, commit clock ~20:20Z): step 0 only (census and checks, below). The code steps wait
for (a) the PR 48 merge into PR 23 and (b) leave to edit `readout/posed_problem.py` and the `_g9_context`
sites of `engine/brain.py`. The steps 6-8 thread gave written leave for both; the tool layer here
refused those edits without the owner's own approval, so a decision card is with Luan.

## Step 0a. Census of `t_post_g` values in use (design r2 item 4: "the build's first step")

Read from code at PR 23 c235f0db (grep of `t_post_g` over src, tests, evidence scripts):

| path | value | how set |
|---|---|---|
| arm path, `instruments/growth_campaign.py` `ArmLearner` | 13.0 | `T_POST_G = 13.0` (V5: one step after `TRAIN["window"] = 12`); refuses `t_post_g <= window` of any unit |
| posed door, `readout/posed_problem.py` `PosedActor` | caller's `factory["t_post_g"]` | no default; must be a finite float above every unit's window (lines ~347, ~537) |
| chat learner context, `posed_problem.py` (`_g9_publish_context` payload) | the actor's factory value | copied; checked again above every window (~999) |
| `instruments/replay_hydration.py` | 15.0 | the only literal in src that builds a posed factory |
| tests (posed fixtures: t6b, certificate probe, g9 adapter, fcc_e2b) | 15.0 | literal |
| tests (`test_g9_posed_actor.py`) | max window + 3 | derived per fixture |

Reading: TWO values are in use for grown units with a 12-step window: 13.0 on the arm path and 15.0 on
every posed factory built in src or the posed fixtures. No caller in src builds a posed factory with 13.0.
So R-SINGLE-IDENTICAL is stated per value: on the posed port it is checked at the factory's own value
(15.0 in every existing caller); the arm path does not go through the port (it is the incumbent learner's
own `_g9_context`, which the design does not replace).
Proposed port rule, for the reviewers (design r2 item 4 asks for "a stated rule with headroom, recorded in
the lake at first bind"): `t_post_g` = the FIRST bind's factory value, recorded on the bind row; every
later admission whose window does not fit under it is refused and counted (never re-timed). With today's
callers that fixes 15.0 (window 12 + 3 steps of headroom). Not built.

## Step 0b. The reuse sentence against PR 45 (reviewer B, open, not blocking)

Design r3 item 3: "a later problem reuses an old unit only by a NEW unit reading it (the PR 45
grown-reads-grown links)". Checked against PR 45's code at cd223d15 (branch claude/grown-cascade-design-1205,
open, base = PR 23's branch, NOT merged into PR 23):
- `growth/grown_cascade.py::check_links(unit, by_id)` resolves each link's source in `by_id`, documented as
  "the admitted segment"; it checks earlier id, active source, sign, nonzero weight, delay by the distance
  law, depth and chain (chain must fit inside the reader's window). Nothing in it names a problem id.
- So the sentence HOLDS IN CODE on one condition: on the port, `by_id` must be the WHOLE committed
  population (all problems), not the asking actor's segment. On today's per-actor segments a link can only
  name a unit of the same problem, so cross-problem reuse is impossible until the port exists.
- Consequence for the build: R-REUSE (r3 form: reuse through a link, old unit's outputs bit-identical) needs
  PR 45 stacked into PR 23 first. Until then R-REUSE is OWED and marked "waits on PR 45".

## Owed scale line (reviewer A)

Working out the frozen set at solve time ("any unit that fires on any taught text of the solved problem")
costs O(units x taught texts) once per solve. On the scale list with the design's 1e3 / 1e4 / 1e5 cost read.

## Step 0c. The `t_post_g` rule (merged by the coordinator from A and B, 2026-12-05; replaces the
## "Proposed port rule" paragraph of step 0a; A and B sign it on this fold's sha)

Both reviewers agree in kind: never re-timed once units are held; refusal is the only form that keeps P4b.
1. The port PINS `t_post_g = 15.0`, the value every existing posed caller uses (window 12 plus headroom).
   The first bind records it on the bind row (B's form; replaces "whatever the first bind's factory says").
2. A factory that brings a different value is REFUSED AT BIND, not at a later admission. One value per
   lake: a second bind row with a different value refuses the port. Changing the value needs a dated
   amendment and a new bind, never an in-place edit. The value must exceed every admitted window by at
   least 1 (A).
3. An admission whose window does not fit is refused and COUNTED; the count is reported in every port read
   and in result rows. A nonzero count is a finding: it goes on the scale list (longer windows from PR 45
   chains hit this first) and to a dated design amendment, never a silent ceiling on growth.
4. No cross-value carry (A): a unit grown or certified on the arm path at 13.0 is never admitted on that
   certificate; the admission assertion and the silence check run at the port's own value before any birth
   row. Red owed: a unit silent at 13 but firing at 15 on a held text is refused.
5. Arm-path readings (13.0) and port readings (15.0) are not comparable in timing; any sentence comparing
   them says so (B).
6. PR 45, for when it is stacked in (R-REUSE stays OWED until then): `by_id` holds only KEPT units, never
   provisional units of another still-open problem (B). A frozen unit counts as an active source for a link:
   the freeze stops deposits, not reads. Red owed: a link to a frozen unit is accepted and the frozen unit's
   outputs stay bit-identical (A).
7. Low (B): the 1e5 cost read says whether the held-set cost at solve grows with what is held.
Reds owed from this step, for the code steps: bind refuses a factory value other than 15.0; a second bind
row with another value refuses the port; a window that does not fit is refused and counted in the read;
the 13-vs-15 silence red (item 4); the frozen-source link red (item 6, after PR 45).
Signed by A and B at 14d097c9 as written. Notes kept for the PR 45 stack: frozen units are kept units, so
"KEPT only" excludes provisional units of open problems and retired units, not frozen ones (A). Low wording
pin (A), to fold when PR 45 is stacked: "exceed every admitted window by at least 1" also covers a chained
reader's effective window (the chain must fit too; item 3 already counts a misfit as a refusal).

## Step 1. The port object with default wiring (2026-12-05, PR 23)

Built (no Brain change, nothing live):
- `readout/posed_problem.py::GrownPopulation`: the units, the pool-by-unit feed and the return port in one
  object. `PosedActor.units/feed/port` are properties over `actor.population`, so every existing reader and
  writer (growth_loop, brain, joint_mask_search) works unchanged. Each actor still builds its own population;
  step 2 makes the Brain own one that every actor views.
- `growth/grown_code.py::GrownReturnPort(..., wiring=None)`: None = today's rule and adds no state key. A
  predicate `(source_id, unit) -> bool` is consulted once per attachment at row creation, never at a read;
  its identity (module:qualname) and the rows it refused are recorded in the port factory, so
  `load_state_dict` (which compares factories) refuses a carrier saved under another predicate. An
  all-refusing predicate is refused ("wiring refused every return row"). No posed caller passes a predicate.
Reds (tests/test_multi_problem_port.py): R-SINGLE-IDENTICAL green at golden 30ebdfec (unchanged);
R-WIRING-DEFAULT; R-WIRING-IDENTITY. Departure to flag: r2 asks "wiring=None and an always-true function
give byte-identical ports"; with the identity recorded (also r2), the always-true port equals None's except
those two recorded keys; the red states that form.
Step 1 folds (A+B confirmed a036f1ec, 2026-12-05 21:20Z; departure accepted): (1) R-WIRING-DEFAULT asserts every
port attribute and every factory key except `wiring` / `wiring_refused` byte-identical, and the context read
(neutered and not) identical. (2) A's form (a): a predicate must be a plain module-level function with no
bound parameters (no lambda, partial, closure, nested function or default); red
`test_r_wiring_refuses_a_predicate_its_name_does_not_identify`. (3) B: the recorded identity is the name only,
so a change to a predicate's body needs a NEW name (a renamed predicate is then refused at restore).

## Step 2 plan r0 (2026-12-05, for A+B before any step-2 code; read in code at PR 23 2b27ca3b)

Facts that the design's section 4 does not settle:
- F1. `GrownReturnPort` holds two kinds of state in one object: LEARNED (rows, weights) and EPISODE
  (pending arrivals, eligibility, pre/post spike times, clock, last_event_id, reset_count). Each actor's
  `_effect` drives the episode state on its own clock (`port.context(units, actor.clock)`, `reset_context` at
  `reset`). One shared port object would let actor A's episode state leak into actor B's read.
- F2. `PosedActor.__init__` builds its feed as pool x its OWN units from `factory["w_feed"]`, and the return
  port from `factory["attachments"]`; the factory is the bind row (immortal). A second bind's factory brings
  only its own segment.
- F3. R4's rollback red pins `reader.return_port is actor.port` (steps 6-8 note); `retired()` keeps the
  factory `t_post_g`, which is what keeps kept units' phi identical (steps 6-8 note).
- F4. The freeze at solve (r3 item 3) has no code yet: nothing today stops problem B's teaching from
  depositing on A's units, because no actor reads another's units.

Proposed sub-steps (each with the single-problem identity red green before it is committed):
- 2a. Split the port: LEARNED part (rows, weights, wiring record) moves to the population; EPISODE part stays
  per actor (a view object with pending/eligibility/pre/post/clock). `reader.return_port` keeps pointing at the
  actor's view; red: rollback keeps `reader.return_port is actor.port`.
- 2b. The Brain owns ONE GrownPopulation; a bind or admit APPENDS that problem's units, feed columns and
  return rows (guard 2 over the whole population: no old unit, column, row or weight moves); each actor's
  factory stays its own segment (bookkeeping). `t_post_g` pinned 15.0, refused at bind otherwise (step 0c).
  Before any second problem binds, the freeze row at solve: units firing on any taught text of the solved
  problem are listed on the solve row; the port refuses a deposit on their out synapses and return rows
  from any other problem's teaching.
- 2c. Chat: `_g9_publish_context` publishes the population (all units); chat deposits onto population
  units OFF by default (R-CHAT-OFF); `sync_actor_context` writes back to the population.
- 2d. Retire on the population: the transaction reads EVERY solved actor (the binding read), and the
  "another posed actor holds" refusal is lifted in the SAME commit (R-RETIRE-SHARED, R-NO-GAP). Until 2d,
  a second bind sharing units is refused, so there is no commit with neither guard.
Questions: (i) is the learned/episode split in 2a the right cut, or should each actor keep a whole port
copy whose LEARNED part is synced to the population after each committed event? (ii) does the freeze row
belong in 2b (before any second bind) as proposed? (iii) chat publication of ALL units changes what the
chat learner drives on even with deposits off (its drives read every unit's out weights): acceptable with
R-CHAT-OFF, or should the chat context stay the last-operated actor's segment until a separate decision?
Step 1 fold 2 (A, 21:22Z): `__kwdefaults__ is None` required and a callable object refused by the FunctionType
check (reds: module-level `_kw_defaulted`, a `__call__` object). DISCLOSED LIMIT (not fixed): a module-level
function that reads a mutable module global changes behaviour under one name; the recorded refused rows
(`wiring_refused`) are the only guard.

## Step 2 decided (A+B 2026-12-05 21:22Z) and step 2a build

Decided: (i) the learned/episode split (losing: whole port copy per actor); (ii) the freeze row in 2b before any
second bind (freeze set by a deterministic learning-off read on a fork with the admission assertion on, ids on the
solve row, read never recomputed, second bind refused while any solved problem lacks one; covers chat deposits);
(iii) chat stays on the last-operated actor's segment (losing: publish all units; that is its own opt-in row and
Luan's yes on live chat). Order 2a, 2b, 2d; a second bind sharing units refused until 2d.

2a built: `grown_code.ReturnLearned` (factory, rows, weights) = the learned half, `population.learned`;
`GrownReturnPort` = the actor's EPISODE view (eligibility, pre, post, pending, clock, last_event_id,
reset_count) with read-only `factory/rows/weights` over `_learned`; `view()` gives a second view on the same
learned half. `state_dict` writes the pre-split one-object tree (`PORT_STATE_KEYS`, same class name, same key
order), so R-SINGLE-IDENTICAL stays green at 30ebdfec; `load_state_dict` merges into that flat form, checks
provenance, then writes weights in place on the learned half and the episode fields on the view.
Reds: view holds no learned value (static) and `population.learned is port._learned`; carrier keys listed in
order; one view's episode does not reach another's read (port level, planted arrival; actor-level form with 2b);
the steps 6-8 rollback red (`reader.return_port is actor.port`) stays green.
NOT folded, for A+B: B's "episode view never persisted and reset on restore". Today the actor carrier persists
the port's episode state (pending arrivals across the events of one episode), the golden pins those bytes, and
`test_posed_checkpoint_and_pending_event_survive_real_restart` requires a pending event to survive a real
restart. Not persisting it would change restart behaviour mid-episode. Kept as today; asked.
A's "view sized only to the units the actor drives" lands with 2b (in 2a a view's rows are its own segment's).

## Step 2b build (A+B option P, 2026-12-05 21:36Z)

Built: `Brain(multi_problem_port=False)` (opt-in; P3 line in `Brain.__init__`, expiry 2026-12-31 with a static
check; census red: no src call passes the flag except False). Flag on: the bind row carries `population: true`
(flag-off rows unchanged); a second bind is refused until 2d; t_post_g pinned 15.0 at bind; the solve row carries
`frozen` = `PosedActor.freeze_set()` (units firing on any turn of the first teach epoch, learning off, no return
context), applied to `population.frozen` by the effect and read back from the row at a checkpoint boot (never
recomputed); the chat context is the operated actor's segment as today with the output mask all off (R-CHAT-OFF:
chat_grown_deposit honours the mask; drives do not read it). Boot refuses a mismatch both ways
(MULTI_PROBLEM_PORT_MISMATCH; the off-to-on message names the migration step, Luan's yes); a home with no bind row
takes the constructor's value. The explicit migration step is NOT built (refusal only).
Reds: tests/test_multi_problem_port_2b.py (flag-on R-SINGLE-IDENTICAL at the same golden; bind record + second
bind refused + t_post_g pin; freeze row + restart read-back; flag-off rows unchanged; mismatch both ways + no-row
control; chat drives unchanged and chat deposit moves nothing; episode carrier naming an absent row refused;
census; expiry). Flag off: the posed/grown/retire/one-grower/gate group passes unchanged.
Deferred to 2d with reasons (each needs two actors on one population, which 2b refuses): A's view sizing to the
units the actor drives, the two-actor isolation red, B's mid-episode-append red, A's keyed episode restore (today's
carriers are keyed by problem id in the registry; its red comes with the second actor). The freeze set has no
deposit consumer yet in 2b (no second problem; chat deposits are off); the consumer lands with 2d.
Single closing commit (P2): if Luan adopts, the commit that turns the flag on for live homes retires the per-actor
path and carries the real-lake migration; if declined or lapsed, the commit that removes the True path.

## Step 2d plan r0 (2026-12-05, for A+B before 2d code; read at PR 23 c4ef548f)

2d is where a second bind first shares the population, so it carries most of the port, not only the retire.
Proposed content (flag on only; flag off untouched):
1. Second bind APPENDS: its born units, feed columns (pool x new units) and return rows join the Brain-owned
   population under guard 2 over the whole population (no old unit, column, row, weight or trace moves); its
   factory stays its own segment (bookkeeping); refused while any solved problem lacks its freeze row; every new
   unit asserted silent on every held text of every solved problem before any birth row (r3 item 1), refusals
   counted.
2. Every actor reads EVERY committed unit (target property 1): its `_effect` latencies, PSPs and feed run over
   the population, summed in unit-id order (r2 item 8). The per-problem learner (9 label neurons) is still
   chosen by problem id (r2 item 1).
3. Deposits: a teach of problem P deposits on out synapses and return rows of units NOT in any other problem's
   recorded freeze set; a frozen unit's out weights and return rows take no deposit from P (the freeze row is
   read, never recomputed). Chat deposits stay off.
4. Episode view per actor (A's sizing): rows whose target is a unit the actor's reads cross? or its own segment
   plus linked sources? See Q1.
5. Retire on the population: the transaction reads every SOLVED actor (binding, item by item); the "another
   posed actor holds" refusal is lifted in the same commit (R-RETIRE-SHARED, R-NO-GAP).
6. Reds: R-ALL-DRIVE, R-ID-NEVER-SELECTS (static scan with a planted positive + relabel dynamic), R-GUARD-2-ALL,
   R-TRIAL-INVISIBLE where it applies, two-actor isolation, mid-episode append, keyed restore, R-RETIRE-SHARED,
   R-NO-GAP, the freeze red (teaching B leaves every frozen unit's out weights/rows bit-identical and A's held
   answers unchanged).
Questions:
Q1 (A's view sizing vs property 1). Every actor's read crosses every committed unit, and a unit's latency reads
   its return afferents, so a read of A needs the episode arrivals of rows targeting B's units too. Is the view
   sized to ALL rows (every unit drives), or to its own segment + linked sources, with B's units read with no
   return context in A's episode?
Q2 (B's mid-episode-append red vs property 1). If A saved mid-episode and B then appends units, A's later
   reads include B's units by design (property 1), so they are byte-identical to the no-append case only where
   B's units are silent on A's texts. Is the red "byte-identical on A's held/taught texts" (what the admission
   assertion guarantees), or something else?
Q3 Should the two-problem fixture reds (design build-order step 3) land in 2d as above, or should 2d stay
   "retire + lift" and the append be its own step between 2b and 2d?

Step 2b folds (A+B confirmed ccd72c32 from the record, 2026-12-05 21:52Z):
1. Freeze set and return context: pinned as a code fact, not changed: a held read resets the return context and
   `_effect` reads the afferents once per event before its turn loop, so every held read runs with empty
   arrivals. Red: the crossings recorded inside real `read_held` reads over the taught episodes equal
   `freeze_set()` (and every afferent seen there is empty), with a never-crossing unit left out ({0, 1} of 3).
   A's planted "fires only with return context" unit cannot fire inside a held read by that fact, so the red
   is stated on the held read itself; if A+B still want the union with teaching-time arrivals, say so.
2. Texts: every teach epoch is the same items reordered (only U_S's labels change), so epoch 1 holds every
   distinct taught text; red over 8 epochs of every registered problem.
3. ENTRY GATE FOR 2d (A+B): 2d does not land without these four reds: view sizing, two-actor isolation,
   mid-episode append, keyed restore.
- 2026-12-05 (found planning 2d): GrownReturnPort.apply's exception rollback assigned the read-only weights view since 2a (AttributeError instead of rollback); fixed in place on the learned half, red test_2a_a_failed_apply_restores_the_learned_weights_in_place. A's line: if the empty-afferents red inside read_held ever fails, the freeze definition is revisited before the red is touched.

## Step 2d-i: part 1 built, carrier/rollback plan r1 for A+B before part 2 (2026-12-05)

Part 1 built (53c9653d): sparse episode views. `grown_code.SparseRows` (one form for both reviewers: a map keyed
by ROW index holding only rows with activity this episode, missing = resting value, negative zero stored, cleared
at reset); the saved carrier stays the dense pre-split tree. Reds: sparse equals the dense form and holds no
resting entry, reset clears it; negative zero kept. Also fixed (c0f3f5b4): apply's rollback after 2a.

Part 2 (second bind joins the population) changes the posed carrier map and rollback. Read in code at 53c9653d:
- Each actor carrier (`PosedActor.state_dict`) holds units, feed and the port; `Brain._g9_restore_carriers`
  restores each carrier ALONE and refuses a damaged one by name, the others untouched (binding note item 1).
- `Brain._g9_snapshot/_g9_restore` snapshot and roll back each actor's units, feed and port separately.
- `actor_context` publishes `actor.units` and `sync_actor_context` writes `actor.units = updated`.
With one shared population each of these would copy, restore or overwrite the WHOLE population per actor.
Proposed (flag on only; flag off byte-identical):
P1. Carrier map: ONE population carrier under a reserved key (beside `~refused`, never inside an actor carrier):
    units, feed, the learned half (rows, weights, factory) and `frozen_by` {problem: ids}. An actor carrier keeps
    its factory (its segment), reader, its episode view (dense on save, over all rows), clock, counts; its units
    and feed fields hold its SEGMENT only (checked against the population at restore).
P2. Restore order: population first, then each actor attaches to it. A damaged POPULATION carrier refuses every
    actor (the port is refused whole, named). A damaged ACTOR carrier refuses that actor alone, as today; its
    segment stays in the population (its units keep driving the other actors' reads), and the refusal names it.
P3. Snapshot/rollback: the Brain snapshot takes the population once; an actor rollback restores its reader,
    view, clock and counts only. One writer to the population: the Brain's apply path.
P4. Chat stays on the operated actor's SEGMENT (A+B (iii)): `actor_context` publishes the segment's units and
    their afferents; `sync_actor_context` writes back per unit id into the population (chat deposits are off, so
    out weights do not move; the write-back keeps one writer).
P5. An append grows every existing view's row count (sparse: no memory), and guard 2 checks the population
    prefix (units, feed columns, rows, weights, frozen sets) unchanged. New unit ids must exceed every held id
    (append order = id order); otherwise refused.
P6. Retire under the port with two or more actors: every unit is read by every actor, so "another posed actor
    holds" refuses every retire until 2d-ii, as decided.
Question for A+B: is P2's refusal split right (population damaged = whole port refused; actor damaged = that actor
refused, its units still driving others), or should a damaged actor carrier also refuse the port?

## Step 2d-i part 2: built (2026-12-05; plan r1 + conditions 1-4 confirmed by A+B 22:09Z)

Flag on only; flag off is byte-identical (golden 30ebdfec, flag-on single actor too: nothing changes until a
second problem binds). Code: `Brain._g9_port_join`, `Brain.posed_port_report`, `GrownPopulation.state /
from_state / restore_in_place / freeze`, `population_prefix_holds`, `PosedActor(population=, attach=)`,
`GrownReturnPort.view_on / episode_state / load_episode_state`.
- Join: checks before any write (no actor refused; every solved problem has its freeze row; every new unit silent
  on every solved problem's epoch-1 taught texts by freeze_set's latency function, refusal counted); append
  (ids above every held id); every view grown; guard 2 over the population prefix (bit-exact weights); unsolved
  actors mid-episode at the bind recorded in the population carrier (`mid_episode_binds`).
- P1 carrier: `~population` (units, feed, learned half, frozen_by, mid_episode_binds) written only once a second
  problem has joined; actor carriers then use schema g9.posed.actor.shared.v1 (segment units/feed, episode view
  dense over all rows, no learned half). P2: population first (damaged = every actor refused, named), actors
  attach (damaged actor refused alone; its segment stays, frozen per frozen_by). P3: the Brain snapshot takes the
  population once, before the actors (also a lone flag-on actor's, since a join appends into it); a shared actor's
  rollback restores reader, view, clock and counts only. P4: chat publishes the operated actor's segment; sync
  writes back per unit id. P6 + condition 1: admit and retire refused on a shared population; every retire
  refused while any actor is refused (both in `_g9_apply_source` and as `retire_refused` rows in the transaction).
- Reds (tests/test_multi_problem_port_2di.py, 17): join + R-ALL-DRIVE; R-ID-NEVER-SELECTS static (planted
  positive) and relabel (ids 10,11 vs 20,21: every answer equal); R-GUARD-2-ALL (+ planted sign-of-zero change
  refused); freeze (frozen rows bit-identical and held answers unchanged; control with nothing frozen moves them);
  two-actor isolation; sparse == dense on the two-problem fixture; mid-episode append, solved (held reads
  identical, also after restart) and unsolved (old entries kept, new rows resting, counted, restart byte-equal);
  keyed restore (swapped carriers refused by name; an entry for an absent row refused); damaged population;
  split (conditions 1, 2, 4); condition 3 (failed event after a deposit: population bytes unchanged); a join failing
  after the append rolls back; non-silent join refused + counted; admit/retire refused; chat segment.
- 2b's "second bind refused" leg removed from its red (lifted by this decision); the t_post_g pin stays.
DEPARTURES / readings for A+B:
1. Admission onto a shared population is refused (not in plan r1; needs its own step: segment growth inside a
   shared population).
2. A second bind while an actor is refused: refused at apply. At REPLAY (refused at this boot, bind applied when it
   was not) the boot refuses whole (fail closed) rather than refusing the new actor alone.
3. "Counted in every port read" (condition 2) read as: `Brain.posed_port_report()` names every refused actor with
   its reason, and the boot's refusal lines; held reads themselves carry no count.
4. Unsolved mid-episode "next reads equal a fresh read with B's units" read as: the view keeps every old-row entry
   byte for byte, the new rows start resting, and the next read runs on the whole population (no separate fresh
   twin is compared). Say if a twin comparison is wanted.
5. The non-silent-join refusal count is session-only (refused before any append, so no row exists).
6. Scale: each shared actor's saved view is dense over all rows (O(actors x rows)), as P1 said; owed with delta
   reads.

## Step 2d-i part 2: A+B read (2026-12-05 22:33Z) and the fix of reading (2)

CONFIRMED except reading (2). Dispositions:
1. OWED STEP (dated 2026-12-05): admission onto a shared population is its own step, a named dependency of
   G10 Part 2(b). Until it lands, a bound problem on a shared population cannot grow: a stated limit of the port.
2. FIXED: boot replays what apply decided. A bind row exists only because apply accepted the bind, so replay
   applies it as recorded (`_g9_port_join(replay=True)`: the refused-actor and silence checks are not taken again;
   id order, one vocabulary and guard 2 still hold). An actor whose carrier is damaged NOW is refused alone (its
   units keep driving, frozen per frozen_by); the home does not lock. If the population the bind joined sits inside
   a carrier refused at this boot (one earlier actor, no population carrier yet), the new actor is refused alone,
   by name. The whole boot refuses only on the log's own order: a bind row after a refusal the checkpoint's
   ledger already recorded (`_g9_refused_logged`). Reds: healthy-then-damaged carrier + later valid bind row
   boots with that actor alone refused (and the population holds the new units); population in a damaged carrier
   = new actor refused alone, refused again at the next boot; bind row after a recorded refusal = whole boot
   refuses.
3. CONDITION (B): every instrument that reads the port (G3, G10) writes `posed_port_report()` into its result
   rows. No instrument reads the port yet; this line binds the first one.
4. Accepted; no fresh-twin comparison.
5. The report key is `bind_refused_not_silent_session_only` (A); the refusing call raises with the count in its
   message (B); a persisted count is listed with the port's live-adoption and migration questions (A).
6. ADOPTION GATE (dated 2026-12-05, on the adoption checklist and the scale list): a sparse saved form of each
   shared actor's view, or delta reads, is required before any scale run of the port and before the adoption ask.
   Accepted on fixtures only until then. (A's point 6 in full is on the checklist below.) The fix of (2) was
   CONFIRMED by A+B 22:39Z; 2d-i is closed.

ADOPTION CHECKLIST (port, flag on for a live home; each is Luan's own yes at the end):
- [ ] sparse saved view or delta reads (item 6 above). A's point 6 in full (22:39Z): shared-actor carriers have no
      golden pinning them, so a sparse saved form (only rows with non-resting episode state, or delta reads) costs
      no identity; only single-actor carriers (flag off, or flag on with one actor) stay dense, to keep
      R-SINGLE-IDENTICAL at golden 30ebdfec. Red owed with it: the sparse save restores byte-identical to the
      dense save on the two-problem fixture. B's note (no change): replay skips the silence check, so it relies on
      replay being deterministic; guard 2 still catches any old weight moving.
- [ ] admission onto a shared population (item 1)
- [ ] persisted refusal count decided (item 5), with the migration question
- [ ] 2d-ii retire on the population
- [ ] the migration step for homes bound without the port
- [ ] (2d-ii fold 2, dated 2026-12-05) before the first live retire on a shared population: a fixture where a
      NON-owner problem truly holds items (the G10 testbed learner, or G3's learner after G2's repair) and the
      retire of a unit it reads through is refused UNPLANTED

## Step 2d-ii: retire on the shared population, built (2026-12-05; A+B decision 21:56Z)

Flag on with a shared population only (flag off, and flag on with one actor, keep the per-actor retire unchanged).
- The transaction (`Brain.retire_posed_unit`, still the only route) stages the retire as NEW objects:
  `posed_problem._without` (the population without the unit: unit row, feed column, return rows and their
  weights, port-factory entries leave together; frozen_by stays as the solve rows wrote it) and
  `PosedActor.retired_onto` for EVERY actor (the owner's factory drops the unit as `retired` does; each actor
  keeps its reader and its episode entries for every kept row by (source, target)). A staging refusal is a
  `retire_refused` row ("retire cannot be staged").
- Binding read over EVERY SOLVED actor, item by item (epoch-1 texts at the factory seed, read_held on the live
  and on the staged actor); any held item lost on any solved problem = refused, row with lost {problem: items}.
  A judged problem whose held read holds no item = refused. Trial row = {judged: all solved, items: total,
  lost: 0}; RETIRE_UNTRIALED only when no actor is solved. The unit must be in the owner's segment.
- Same commit: the "another posed actor holds" refusal is lifted on the shared population (and P6's refusal).
  Condition 1 holds (a refused actor refuses every retire, before staging).
- R-NO-GAP: the staged registry the read judged is the one installed at commit (same lock; no restaging in
  apply); replay applies the retire row as recorded (`_g9_population_retire` on the replayed registry), and a
  restart after it gives the same population and carrier bytes.
- Reds (tests/test_multi_problem_port_2dii.py, 7): R-RETIRE-SHARED (unit gone from population and every view,
  kept weights bit-identical, solved owner-other's real held answers unchanged); a loss on a NON-owner solved
  problem refuses (planted read, disclosed as in test_retire_guard: the fixture learner holds no item after one
  teach); R-NO-GAP (identity of installed objects + restart replay byte-equal); owner segment; bare retire still
  refused; untrialed when nothing is solved; condition 1 after 2d-ii. 2d-i's retire refusal red became an
  admission-only red.
Readings for A+B: (a) the judged held reads are planted on fixtures (no fixture learner holds items); the
read path itself is the retire guard's, unchanged. (b) A retire whose unit belongs to an actor refused at a LATER
boot replays on the population and live actors; the refused carrier is kept as saved (it then names a unit the
population no longer holds and stays refused until re-solve). (c) Retiring an owner's last unit is refused by
staging (an actor on a shared population holds units).
- Chat leg on the shared path (asked 22:49Z): HOLDS. The published-context refusal runs before staging, on the
  published context, which under the port is the operated actor's SEGMENT (P4); a unit of another actor's
  segment is not in chat's context (and chat deposits are off). Red:
  test_the_chat_leg_rule_holds_on_the_shared_population.

2d-ii CONFIRMED by A+B (22:50Z; readings (a)-(c) accepted). Folds:
1. Chat leg red (A): test_the_chat_leg_rule_holds_on_the_shared_population retires ii.twin's unit 11 while ii.twin's
   segment is the published context: refused "unit in the published chat context", no row, population bytes
   unchanged. That is exactly the asked red.
2. Unplanted non-owner refusal fixture: on the adoption checklist above, dated.
3. (b) CORRECTED in reading: a retire row whose OWNER is refused at this boot is SKIPPED like every event of a
   refused actor (counted in skipped, kept in the lake for re-solve); the population keeps the unit. A retire
   whose owner is healthy replays as recorded even when another actor is refused; that refused actor's kept
   carrier predates it, and `posed_port_report()["refused_missing_units"]` names the unit
   (`GrownPopulation.retired_over`, in the population carrier). Red:
   test_a_retire_replayed_over_a_refused_non_owner_is_named_in_the_port_read (both cases). frozen_by may keep the
   id of a retired frozen unit (it is the solve row's record, never recomputed); harmless, because the deposit
   check tests row targets against the frozen set and a retired unit has no rows.
4. The chat probe-set trial that would allow retiring a PUBLISHED unit is not built; refusal is the stricter state
   and stands until it is.
Port step 2 is built end to end, flag off by default; first Brain use and any live use stay Luan's own yes.

2d-ii reading (b) CHALLENGED by A+B (22:51Z) and FIXED: population-changing rows ALWAYS replay as recorded,
whatever the owner's carrier state; only the refused actor's own state (reader, episode, teaching, the solve
stamp) is skipped and counted. In `_g9_replay_event`, with a shared population and a refused owner:
- retire: the unit leaves the population and every live actor (`_g9_population_retire`), retired_over names it
  for every refused actor, the refused owner's kept carrier predates it and stays refused until re-solve.
- freeze (solve row with `frozen`): frozen_by takes it; the actor-local half is skipped and counted.
Audit of the other population-changing kinds (A):
- bind: cannot name a refused problem after a checkpoint (its carrier exists, so the problem was bound before
  the checkpoint; a second bind of it is refused as a duplicate). A bind of a NEW problem while another is refused
  replays as recorded (fix of reading (2)).
- admission: refused at apply on a shared population, so no admit row exists for a shared actor; on a flag-on
  single actor (no shared population) the population is the actor's own and skipping it is actor-local.
Reds: test_a_retire_replayed_over_a_refused_carrier_is_applied_and_named_in_the_port_read (owner and non-owner
refused); test_a_solved_non_owner_taught_after_the_retire_reads_the_same_with_the_owner_refused (A: held answers
byte-identical, unit absent; B: population bytes equal before/after the boot apart from retired_over naming the
unit, no actor drives it); test_a_freeze_row_replays_into_the_population_with_its_owner_refused. The boot path is
driven directly (restore of a tampered checkpoint map + `_g9_replay_event` over the later rows), as in the 2d-i
replay reds.

Port step 2 CLOSED (A+B 22:57Z, fd580eea). Folds:
1. INVARIANT (A): every check that asks "which problems are solved" (the bind silence assertion, the retire's
   binding read) either reads solved status from the lake's solve rows or is refused while any actor is refused.
   Today the second holds: condition 1 refuses every retire, reading (2) refuses every bind at apply, admission on
   a shared population is refused. So a skipped solve stamp (actor-local half of a refused actor's solve row) can
   never make a solved problem look unsolved to a guard. Any new consumer of "solved" must honour this.
2. (B) The "population inside a damaged carrier" red now has a case with a unit ADMITTED before the second bind
   (test_replay_population_in_a_damaged_carrier_with_units_admitted_before_the_second_bind).

## Golden re-pin for the density adoption (2026-12-06)

R-SINGLE-IDENTICAL and the flag-on single-problem red went red on the PR 36 merge (1c1a0ef5), not on the
checkpoint-writer fix (316dacd4, merged at 08e0ba44: trace identical before and after it). Walked the trace:
the ONLY differing values are the birth rows' x_um / y_um (56 values, factor 0.495 = sqrt(2.7e4 / 1.1e5)).
GOLDEN re-pinned to 5ed887d4...; the old value is kept as GOLDEN_AT_FIXTURE_DENSITY and a new red
(test_the_golden_moved_only_by_the_density_adoption) puts the 2.7e4 fixture density back and requires the old
golden byte for byte. A cloud value: re-check on Luan's machine before relying on it there.

## Owed port rows (design, not build), dated 2026-12-06 (A+B ruling 00:54Z)

Motivating use: an ENGINE-SIDE version of G10 row 3's stream check (one learner carried over problems 0-16 on
stream B). A+B ruled that row 3 itself runs on the testbed's forward-read path, not on this port; these rows
record what the port lacks for an engine-side version. Nothing built.
- PORT-SHARED-LEARNER: the port shares grown units (GrownPopulation: units, feed, learned return weights,
  frozen_by); each bound problem still builds its OWN base learner (PosedActor -> OwnedPartDReader per bind,
  posed_problem.py ~1026). A shared base learner across actors needs its own design (freeze, isolation, carriers).
- PORT-GENERATED-PROBLEMS: binds, retire and held reads require a REGISTERED problem (tp.PROBLEMS); generated
  problems (readout/problem_generator, testbed-only ids) have no registration route, scratch homes included.
- PORT-READER-CELLS: actors read pool features through the Brain's reservoir; the G10 cells (`combined`, answers
  do not learn on always-on lines; protect.full) are switches on the instrument's own text-feature learner, with
  no equivalent reader option on OwnedPartDReader.
- PORT-ADMIT-SHARED: admission onto a shared population is refused (the owed step already listed); any
  extra-units or growth rung on the port needs it. Also check generated answers against the canonical
  _IXN_INTENTS vocabulary the actors require.

## Owed design row: the certificate reads the code the posed read uses (gate 10), dated 2026-12-06

Owner: this thread (capacity_certificate.py, CanonicalGrowthAdapter, the port's read path). A+B, 01:40Z.
Finding (code trace at d0b41eac / 9df4b061): CanonicalGrowthAdapter is bound to brain._ixn (growth_loop.py
`for_brain`) and certifies its keys over the chat context's units (the operated actor's own segment). The posed
read runs the actor's OWN Part D learner (OwnedPartDReader.learner = cells._learner(...), posed_problem.py ~230,
over the actor's reservoir fork) with EVERY population unit driving it. So (i) even with ONE actor the certified
learner is not the taught learner (PC-B unreadable until fixed), and (ii) with other problems' units on the port
the certificate can certify CAPACITY on the own segment while other units already separate the posed read,
licensing growth that is not needed (growth cannot be undone; B: a soundness gap).
Owed (design, not build): certified keys built from the code the posed read actually uses: every unit that
drives it, read through the actor's own reader, not brain._ixn; or a proof that the two are equal with the
conditions stated. Gate 10 ("the certificate reads the code the posed read uses") is in the capacity contract's
section 6 (RSI writes it) and covers BOTH the port screen and the judged multi-problem rung.
Red: tests/test_certificate_reads_the_posed_code.py, STRICT xfail (structural form: certified learner IS the
posed reader's learner; certified units ARE the driving units), expires 2026-12-31, then re-panelled. A literal
key comparison is only writable once both reads share one code space.
Addendum 2026-12-06 ~02:30Z (A+B folds, 01:48Z): (1) the certificate (capacity_certificate.py) is DERIVED for the
52-input text-feature code of the chat learner (current_keys: the frozen rank lift over text lines, plus grown
latencies). A Part D learner reading reservoir (pool) lines needs its OWN certificate, or a proof, with its
conditions, that this one transfers to it; the design row must give one or the other before any certificate
outcome on the posed path is read. (2) The red is rebuilt through the REAL adapter: built by `for_brain`,
`capacity_certificate.diagnose` wrapped to record the learner and units the adapter passes; preconditions are a
plain test; the one-actor variant of (i) is its own strict xfail; CanonicalGrowthAdapter.diagnosis_reason added
with a posed-path terminal-row red. As captured on the fixture: the adapter passed brain._ixn and units {10, 11}
(ii.twin's own segment) while ii.twin's read is driven by {0, 1, 2, 10, 11}. (3) Owed row L: a LITERAL key
equality red (certified keys == the posed read's keys, item by item), writable once both reads share one code
space. P8 FINDING: gate10-certificate-chat-learner-FINDING-1206.md.

## Amendment to step 2d-ii (dated 2026-12-06; A+B DECIDED F after three rounds, relay 04:16Z): frozen units are never retired

Losing position, recorded: Z (zero-loss judged read only, with the post-retire digest as the new
baseline). Tie rule: a retire cannot be undone, while a refusal can be lifted later.

1. **Refusal before the judged read.** `retire_posed_unit` refuses, by name and before the judged read,
   any retire of a unit in ANY solved actor's `frozen_by` list. The zero-loss judged read stays after
   it, for unfrozen units.
2. **Uniform (A).** Today a lone flag-on actor's OWN frozen unit can be retired after a zero-loss read
   (`test_a_solved_owner_with_zero_loss_retires_judged_and_stays_frozen`, test_retire_guard.py). The same
   refusal applies there: wherever a `frozen_by` list exists (any flag-on home, one actor or many).
   Flag-off homes record no freeze set (their solve rows carry no `frozen`), so C+D's guard Q is
   unchanged there, apart from point 3.
3. **Kept from the losing form (A), for every retire that passes, on every home.** Retention compares
   items to the SOLVE SNAPSHOT (the OR over the problem's snapshots, as `Grower._solve_snapshots`),
   never to a live read taken just before the retire and never to a post-retire digest. As built, the
   guard compares with a live `before` read; that changes to the snapshot. The grower docstring's
   planned "a retire of COMMITTED units resets by its own row kind" is withdrawn: there is no reset.
   Red: a retire that turns a snapshot-right item wrong is refused, even where the live read before it
   already had that item wrong.
4. **Any future lift (B)** of point 1 comes by its own dated amendment, with a MARGIN FLOOR per solved
   actor: a retire passes only if every solved actor's smallest held margin stays above a pinned floor,
   not merely zero items lost.
5. **Scale note for Luan (goes with the port's first-use ask).** Units in any solved actor's freeze set
   are never retired, so under never-forget the population only grows.

Red **R-RETIRE-FROZEN**:
- a frozen unit with zero measured loss is refused before the read, on a shared population AND on a lone
  flag-on actor;
- an unfrozen shared unit with zero loss against the snapshot retires.

The existing red `test_a_solved_owner_with_zero_loss_retires_judged_and_stays_frozen` is REWRITTEN by
this amendment (named in the build commit, never deleted silently): its fixture retires a unit that is
not in the freeze set, or it asserts the refusal.

### Additions to the 2d-ii amendment (A+B confirmed a713d4d3 on every home; relay 04:19Z; built with PORT-ADMIT-SHARED)

1. **Compare against the UNION (A; B accepts). This replaces point 3's snapshot-only comparison.** A retire
   is refused if, after it, any item reads wrong that was right EITHER in the OR over solve snapshots OR
   in the live held read taken just before the retire.
   - Snapshot-only would let a retire break an item learned after the solve. Live-only is what allowed
     re-baselining.
   - Stated consequence (intended): an actor that has already lost a snapshot item cannot retire anything
     until it re-solves.
2. **Finding line (B).** When the live read just before a retire already shows a snapshot-right item
   reading wrong, the retire is refused AND it is reported as a RETENTION LOSS FOUND (its own field on
   the refusal row and in the port read), not only as a refused retire.
3. **No-snapshot fallback DECIDED R (both; losing: A's L, a live-read rule with a "no snapshot baseline"
   label).** Any solved actor with no solve snapshot refuses the retire, naming the actor, with reason
   "no solve baseline". This covers a flag-off home, a solve before snapshots existed, and a snapshot
   fault. The baseline is never filled in from a live read; it comes only from a fresh solve. Red:
   R-RETIRE-NO-BASELINE.
   **This changes the live default (flag-off) path. It is named in the next live-restart ask to Luan.**

Reds added to R-RETIRE-FROZEN's set:
- **R-RETIRE-UNION:** a retire that breaks an item right only in the live read (learned after the solve)
  is refused; so is one that breaks an item right only in the snapshot.
- **R-RETIRE-LOSS-FOUND:** a snapshot-right item already wrong live gives a refusal with the
  loss-found field.
- **R-RETIRE-NO-BASELINE:** a solved actor with no snapshot refuses, on a flag-off home too.

## Byte pins moved by a ruling (dated 2026-12-06): ruling H (A+B 2026-12-06 02:35Z; merged into PR 23 at b79cb56f)

- Cause: the identity trace's read is now a cold judged read (read_v 2). It leaves the port (clock,
  pending, pre, post, last_event_id) and the actor clock as it found them. Every answer in the trace is
  unchanged; only those read-step values moved, carried into the later steps.
- `GOLDEN` (tests/test_multi_problem_port.py, also used by test_multi_problem_port_2b.py):
  5ed887d42c952f29429aca2dc1340e1b40ae6003d905520624a74c558f5a6809 (kept as `GOLDEN_PRE_H`) ->
  0aa08f9436c4bfdc2ef8895f7f037ee58d42a85eef1242a5b62fce238f38c2e9.
- `GOLDEN_AT_FIXTURE_DENSITY`:
  30ebdfec041cde8d71e58c29b7e0fd64501ebadd91ac2252d5ceb9672f4969f0 (kept as
  `GOLDEN_AT_FIXTURE_DENSITY_PRE_H`) ->
  e37c29f35ada16316b7dcacc39d071af42915be6308fc61a4d5b306645c5dfb2.
- Put-back red: `test_the_golden_moved_only_by_ruling_h`. With the pre-H read restored, the trace hashes
  to `GOLDEN_PRE_H`. `test_the_golden_moved_only_by_the_density_adoption` also reproduces
  `GOLDEN_AT_FIXTURE_DENSITY_PRE_H` under the pre-H read.
- Re-pinned at 2f14d64e. A and B confirmed b79cb56f without knowing these three pins had gone red: my H
  merge report wrongly listed them as failing before the merge too (see BATTERY-OWED-PR23.md). They then
  confirmed the re-pin and the put-back red as the proof (relay 05:06Z).
- Cloud values: re-check on Luan's machine (owed).

## Pin rule (dated 2026-12-06; A+B adopted 05:34Z, cross-platform reading signed 05:36Z)

- Cloud vs Luan's Windows machine on the port fixture trace (cloud 2bd0b9d1 = 2f14d64e in src and in
  every test `_trace` uses; Windows 2f14d64e, native 918dabe93a8c): no structural and no discrete leaf
  differs. 20 float leaves differ in the last bit (max relative 1.5e-16), all one decayed eligibility
  entry (input 156; 10 neurons and the `_last` mirror, from teach1). Files:
  /mnt/project-files/g3/port-trace-cloud-2bd0b9d1.json and /mnt/project-files/port-trace-windows-2f14d64e-off.json.
  Limit: one fixture trace; the discrete check stays per result.
- Byte pins are keyed by platform (`tests/trace_compare.py: platform_key()` = OS + native sha256 prefix +
  BLAS). Luan's machine is the authority; an unknown key fails. They are a per-platform regression
  tripwire only. The cloud key is recorded; the Windows key is added when the steps 6-8 owner records it
  with its full env on the machine.
- The identity claims are RELATIVE reds on one machine (no pin):
  - `test_relative_ruling_h_moved_only_the_named_leaves`: trace vs pre-H put-back trace differs only in
    `H_MOVES` (read and admit steps: actor clock, port clock, last_event_id, pending, pre, post; teach3:
    the clocks, pending, pre, post, eligibility[6..7] and weights[6..7] at float rounding). Why teach3's
    eligibility moves: the pre-H read was warm and left its spike-time records (port pre: rows 2-3 last
    pre spike 770 instead of 513; output post times; 6 pending arrivals instead of 4). teach3's R-STDP
    pairs its spikes with those records, each term decayed over the ~257-step gap, so rows 6-7 gain a
    ~4e-15 term and the reward step deposits it into weights 6-7. The cold read clears pre, post and
    pending, so the pairing is absent.
  - `test_every_moved_value_follows_the_density_law` (already relative): only the 56 birth-row x/y
    values move, each by the density law.
  - `test_flag_on_one_problem_is_byte_identical` now asserts flag-on trace == flag-off trace on this
    machine (passes on Windows too, byte-identical, steps 6-8 owner 05:34Z), then the keyed pin.
- Cross-platform compare: `python tests/trace_compare.py A.json B.json`. Structure and every discrete
  leaf (anything not a Python float) must be exactly equal; floats at relative 1e-9. A discrete
  difference is a finding to explain, never absorbed by the tolerance. Reds: tests/test_trace_compare.py.
- (A) Every recorded result carries its platform key. The G10 runs, the why-looks and the arm-path look
  were all computed on the cloud key. If a discrete check finds a difference, cloud results do not
  transfer to the live brain automatically.
- (B) "Replay equals live" is shown only on one platform. A cross-machine replay of a real lake is
  unproven until the discrete check passes on it.
- Owed before the one fork merge (union, A+B 05:36Z): the relative H and density reds and the relative
  2b red green on Luan's machine; the Windows keyed values recorded with the full env key; the fork's own
  new reds (door half and grower half) passing on Luan's machine too.
- Fold (A+B 05:40Z on c3e9f217): the relative H red names the exact rows (eligibility and weights rows
  6 and 7, teach3 only; every other weight and eligibility leaf bit-equal), an ABSOLUTE bound
  |d| <= 1e-13 (measured in the cloud: eligibility 4.1e-15, weights 2.5e-16; Windows to be read by the
  machine run), a weight moves only where its eligibility moved, and the trace ends at teach3 (asserted:
  nothing carries forward). Checked sensitive: with the bound at 1e-17 the red fails.
- DATED CORRECTION of "Byte pins moved by a ruling" above (A+B 05:40Z; the confirm wording was too
  strong): "only the read step's values moved" holds for the read step. H ALSO changes later teaching
  outcomes, by removing the spike records a pre-H judged read left behind; on the port fixture this
  moves weights 6-7 at teach3 by about 2.5e-16 (eligibility 6-7 by about 4e-15) and no answer.

### Owed line (dated 2026-12-06, reviewer B via relay 20:20Z): shared return weights vs solved actors' held reads

- FACT at 750a04c1: no solved actor's held read passes through a return row. `PosedActor.read_held` calls
  `port.reset_context()` and then reads one `read_v 2` event, which also clears pending/pre/post
  (`_effect`); return weights enter a read only through queued arrivals (`GrownReturnPort.context`), so a
  held read's drive has no return term. Every other `op: read` path (growth_loop.py ~1420, ~1871;
  brain.py ~7309) is also `read_v 2`. Arrivals act only on TEACH events after the first in an episode.
- Partial protection that exists today: `_pose` masks out return rows whose TARGET is in the population's
  freeze set (`population.frozen`), so a solved problem's frozen units' return rows are not trained.
  Rows onto unfrozen units are trained by any actor's teaching (`ReturnLearned` is shared, sources are bare
  label strings).
- OWED before any multi-event held read (any held read that carries arrivals, e.g. a rung C cross-event
  design): return weights need a freeze for solved actors (every row a solved actor's held read could pass
  through) or problem-keyed rows, by its own design + red, A+B confirm.

- LABEL (2026-12-06, eligibility row r1): pre-fix (stale return trace). This reading used return-row learning under the old port rule (no decay between abutting events). It stands as a reading of the code as it was, until re-read on the fixed port.


DATED 2026-12-15 (A+B joint, G3 thread): "first Brain use" of the multi-problem port in this document means its first use on a live home (Luan's yes; the live home refuses the port). Port Brains on test, scratch and instrument homes are not it. Items owed before the first Brain use stay owed; G10 served sittings that admit on a port Brain without them run on discarded exam copies only, and the G10 write-up says so.
