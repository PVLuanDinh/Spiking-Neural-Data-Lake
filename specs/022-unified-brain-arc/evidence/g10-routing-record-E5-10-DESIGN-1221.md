# G10 E5.10: the per-EXAM-sitting routing record on the posed path (DESIGN r2, 2026-12-21)

Not a pre-registration (2026-12-23): this file is a design; it registers no run, seed or counted read. The reads that use the record (13b, 13c) are registered in g10-prereg-DRAFT.md.

Status: r1. r0 (cbfe6c85b) was read by lens A (CONFIRM WITH FOLDS, 8 folds) and lens B (CONFIRM WITH FOLDS, 8 folds);
every fold is applied below and listed in section 8. Sections 0-7 govern as written here. G10 thread.
Spec: G10 prereg (g10-prereg-DRAFT.md) E5 item 10 (claim-freeze condition, NOT a pilot start condition), 13b
(equal-count silencing, N29 item 1 (ii)), 13c (the pilot's two counts). Code read: the PR 112 stack
(claude/project-thread-47j6si-t6o4 2bd73b594, on PR 103 f04713278).

## 0. What E5.10 asks, in one line

Per EXAM sitting, a record that names the grown units the solve used, written before any score of the 13b read is
opened, with a two-halved red: a planted solve through named units names them; a planted solve through none names none.

## 1. How a grown unit reaches the posed answer today (code facts)

- `PosedActor._turn_features` (readout/posed_problem.py:2852) is THE posed read's feature path. For each turn:
  `phi = segment_psp(units, ranks, tau, t_post_g, afferents)` (growth/grown_code.py:141; a silenced or non-spiking
  unit gives 0.0; cascades go through `cascade_latencies`, so silencing a pre-unit also removes its downstream
  units' spikes), then `feed = rows @ phi`, rows narrowed by `scoped_feed` when the population has scopes (O4 a2: a
  column feeds only readers in its unit's scope), then `features = reader.lines(pool_features(pool, text, feed))`.
- The reader answers from those features (`margin_counted`, :1710: drives per label neuron; lead = target drive
  minus the best other).
- Second route, composite actors only: a unit's `out` row votes into the answer (alpha route, COMPOSITE_ANSWER,
  `_unit_credit` :2882). Not used by the cap4d / N40 stream; covered in sec 2.4 for completeness.
- The only silencing operation is `silence_units` (growth/candidate_lifecycle.py:126 at t6o4 2bd73b594; the prereg's
  "line 111" is older; the build commit pins the line), returning a silenced COPY (clears `active`). 13b uses it, so the record's definition must be stated through the same operation.
- FINDING F5-NULL-CARRY (G3, 2026-12-15, tests/test_g3_f5_feed_law.py): at join_law_ordinal.v1's amplitude a unit can
  cross, carry a non-zero feed column, and still leave the features BYTE-IDENTICAL (drive below the pool's
  threshold). So "spiked and has weight" does not mean "the answer depended on it".

## 2. Definition of "a grown unit the EXAM solve used"

### 2.1 Three nested sets per scored read r (all from one sitting, no score needed)

- `crossed(r)`: grown units with a non-None latency on the read's last turn (the `crossing` dict `_turn_features`
  already returns). Free.
- `path(r)`: units in `crossed(r)` whose in-scope feed column is non-zero (any row of `scoped_feed(rows, ...)` for
  this problem has a non-zero entry at the unit's column). Free.
- `touch(r)` (THE DEFINITION): units u in `path(r)` such that re-reading r on a deep-copied pool with
  `silence_units(segment, [u])` changes the read's features (any element, exact float compare). Cost: one extra
  read per unit in `path(r)`, on a discarded copy.
- **The re-read (B fold 2).** Deep-copy the actor's pool, `reset_carriers()`, `count = 0`, then replay EVERY turn of
  the read's event through `_turn_features(pool, turns, tau, afferents, units=...)` with the read's own recorded
  afferents (captured at the read; a cold v2 read's afferents are the cleared context). `_turn_features` gains a
  `units=None` keyword (None = `self.units`; changes no bytes). `actor.units` is NEVER swapped around the call (B fold
  1: a swap would be a new silencing site needing a `SILENCING_SITES` row).
- **Baseline (A fold 6, B Q3).** Each scored read first re-reads with nothing silenced on the same copied route under
  `threadpool_limits(1)`. The baseline must equal the live read's features exactly; otherwise the read carries
  `baseline_mismatch: true` and its seed is NOT MEASURABLE. Every compare is inside one process.
- **Linked units (B fold 4).** Silencing one linked unit while its readers stay active is the open-subtree mask that
  grown-cascade condition 7 forbids. v1 REFUSES linked units by name: any unit in `path(r)` that has link inputs
  (`pre`) or is a link source of another unit of the actor is listed in `linked`, the read carries `linked` non-empty
  and its seed is NOT MEASURABLE. No linked unit is silenced.
- **Scope of the counterfactual (A fold 7).** `touch` is a single-read counterfactual on the actor's state at read r.
  It is not 13b's "held at zero for the whole sitting"; 13b's re-sit is the costed operation, the record only names.

`used(sitting) = union of touch(r) over the reads the scorer selects (sec 2.3)`.

### 2.2 Why features-level single-unit silencing, not the alternatives

| Candidate | Cost per read | Problem |
|---|---|---|
| spike-and-weight (`path`) | 0 | F5-NULL-CARRY: names units that changed nothing; inflates the reused set, so 13b finds fewer equal-count unused units (more NOT MEASURABLE) and dilutes the cost |
| single-unit silence, ANSWER flips / margin sign | 1 read / path unit | misses redundant units (two each sufficient): a solve through two units would name none, failing the red's first half on a redundant plant |
| single-unit silence, FEATURES change (proposed) | 1 read / path unit | misses only units whose effect is exactly cancelled at feature level; the pool's feed is additive before the threshold, so this needs joint sub-threshold summation (sec 2.5 joint check) |
| full subset search | 2^k reads | unaffordable at scale |

Features-change matches what 13b does with the record: it silences the set and re-sits. A unit that moves no feature
cannot move the re-sit, so it does not belong in the set whose silencing is costed.

Beside (report-only, never part of `used`): per unit in `touch(r)`, `dlead` = the baseline's chosen label's lead
(its drive minus the best other, `learner.encode` + `_drive` as `margin_counted`) with the unit silenced minus
without. B fold 7: exact compare passes any one-bit change, so above threshold `touch` may be close to `path`; each
read prints |path|, |touch| and the count of touch units with `dlead == 0` beside the record.

### 2.3 Which reads count

The examinee never knows which reads were right (scores are sealed). So:

- The examinee records `touch(r)` (and `path(r)`, `crossed(r)` counts) for EVERY scored read of the EXAM sitting,
  keyed by the read's id (its event index in the sitting's transcript).
- The scorer, after sealing, selects the reads of the solve: from the read at which its solve criterion is first met
  to the last read counted toward that criterion. `used = union of touch(r)` over them. Unsolved sitting: `used` is
  NOT DEFINED (13b reads no unsolved seed; censored rows carry no reused set).
- Q1 RULED (A): the union over the solve window.
- **Order (A fold 1).** The window rule is a pure function of the sealed transcript and the frozen solve criterion.
  `used` (CARRIED and IN-SITTING) and its sha256 are logged before any 13b re-sit runs or is scored, and a red refuses
  a re-sit that has no logged `used`.

### 2.4 Composite actors (alpha route)

On a COMPOSITE_ANSWER actor a unit can also act through its `out` vote. `touch(r)` then also includes units whose
single silencing changes the composite answer's vote vector. Not needed for the N40 / cap4d stream; stated so the
record is not silently wrong if a composite actor sits.

### 2.5 Joint check (one extra read per scored read)

Re-read r with every unit of `path(r)` silenced at once. If the features are unchanged, `touch(r)` must be empty
(red). If they change but `touch(r)` is empty, the read carries `joint_only: true`: the solve leaned on the units
jointly but no single one is necessary. 13b then reads that seed NOT MEASURABLE ("reuse not separable at unit
level"), never a pass (Q2 RULED by A: keep NOT MEASURABLE; 13c prints the count of joint_only seeds beside).

B fold 3: when `touch(r)` is non-empty, also re-read with `path(r) \ touch(r)` silenced together. If the features
move, the read carries `joint_residual: true` (`used` would under-name units without saying so) and its seed is NOT
MEASURABLE. Per scored read the record costs `|path(r)| + 2` re-reads (baseline, one per path unit, the joint).

## 3. Where it is written, and the schema

- Written examinee-side, on the sitting's discarded copy (the copy N4 already uses), never on the carried home. The
  silencing re-reads use deep-copied pools (as `posed_keys` / R-F5-CARRY's `_features` do) and return nothing.
- **Where the hook lives (Q5 RULED, B).** Not inside `_turn_features`, `_pose` or `_effect`: `read_held` goes through
  `_effect` with op "read", and `posed_keys` (held_check), `held_output` and the leave judgment all call it. The read
  hands its (turns, afferents, features, crossing) out through a capture seam on the learner (`_g10_routing_capture`,
  as `_g9_key_capture`; absent = no write) and a separate `PosedActor.routing_record(capture)` is called ONLY by the
  served sitting's turn handler (`ServedGrowthAdapter._turn`, the main-thread side of `ServedFeed.route`) right after
  each scored "read". Units are admitted inside the sitting, so it runs at that moment. Teach, `posed_keys`,
  `held_output` and `held_digest` goldens cannot move.
- Carried on the receipt as a new field `routing` (next to `units_admitted` in `served_receipt_fields`,
  instruments/engine_generation.py:572). The scorer copies it into the sitting row. It holds no answer, label or
  score: only unit ids, read ids and counts, so it leaks nothing the scorer does not already send.

```
"routing": {
  "schema": "g10.routing.v1",
  "definition": "touch.features.single_silence",      # sec 2.1; a change of definition = new schema id
  "units_present": <int>,          # grown units on the actor at the first scored read
  "units_admitted": <int>,         # = the receipt's units_admitted (N36.3), copied for the join check
  "reads": [ {"read": <int>, "units_present": <int>, "crossed": <int>, "path": [<unit_id>...],
              "touch": [<unit_id>...], "linked": [<unit_id>...], "joint_only": <bool>,
              "joint_residual": <bool>, "baseline_mismatch": <bool>, "dlead": {<unit_id>: <float>},
              "dlead_zero": <int>} ... ],
  "scope": {"problem": <pid>, "out_of_scope_crossed": <int>}   # O4: crossed units whose column is not in scope
}
```

- Join with `units_admitted` (N36.3): `units_present` = carried + admitted this sitting. A unit admitted this sitting
  may appear in `touch` (it grew inside the sitting and the solve used it). The scorer reports `used` split into
  CARRIED (born before the sitting; the ids the carried home holds) and IN-SITTING. Q4 RULED (A): 13b's reused set
  is the CARRIED part only (in-sitting units do not exist at the start of a re-sit from the closed state); its draw
  pool is the carried grown units not in the reused set. In-sitting units are reported beside it.
- `read` = the 0-based index of the served turn in the sitting (teach and read turns counted alike, in the order the
  scorer sent them), so the scorer joins it to its own transcript.
- O4: `scoped_feed` already zeroes out-of-scope columns, so an out-of-scope unit can never be in `path` or `touch`.
  `out_of_scope_crossed` counts crossed units it removed (report-only, makes the scope visible).
- Missing or malformed `routing` on a solved EXAM row: 13b and 13c read that seed NOT MEASURABLE (mirrors N36.3's
  missing-field rule), never FAIL or HALT (red on the receipt-to-sitting-row path, A Q6).

## 4. The two-halved red (E5.10)

Built from helpers that exist on the stack:

- **Half 1, planted solve through named units (A fold 3, B fold 5).** Fixture ii.xor -> ii.twin (R-F5-CARRY's
  fixture; not c1d). No x10 helper exists and x1 is strict-xfail, so the planted columns use the per-column gain path
  (`ordinal_law_column` x gain, tests/test_g3_f5_feed_law.py) with `_unit` / `_value_and_ticket`
  (tests/test_g10_shared_admit.py). Assert first that the features move at the chosen gain. Then: the record's
  `touch` over the solve window = exactly the planted ids; `path` contains them; `joint_only` and `joint_residual`
  false; and silencing the planted units together on a copy changes the read's answer (the solve passes through them).
  A crossing unit with a zero column is in `crossed` only.
- **Half 2, planted solve through none (A fold 2, B fold 6).** Grown units stay ACTIVE and crossing (`crossed`
  non-empty) with non-zero in-scope columns below the pool threshold (F5-NULL-CARRY amplitude), so `path` is
  non-empty; the answers come from `posed_plant`. Assert: `path` non-empty, `touch` empty on every read, `joint_only`
  false, the scorer's `used` empty. (Silencing every unit would make `path` empty and the half vacuous.)
- **Observer-effect red (A fold 5).** The sitting's answers (transcript) are byte-identical with the record on and off.
- **Baseline red.** The no-silence re-read equals the live read's features exactly; a forced mismatch reads NOT
  MEASURABLE.
- **Missing-routing red (A Q6).** A solved row without `routing` (or with a malformed one) reads NOT MEASURABLE.
- **Linked-unit red (B fold 4).** A linked unit in `path` is named in `linked`, is never silenced, and its seed reads
  NOT MEASURABLE.
- **Leak red.** The receipt's `routing` holds no label strings and no answer fields (key whitelist).
- **Copy red (B fold 8).** `held_digest()` (posed_problem.py:3354) of the actor is byte-identical before and after
  writing the record.
- **Redundancy red.** Two units each alone sufficient: both in `touch` (features move when either is silenced).
  Pins the choice in sec 2.2 against the answer-flip alternative.

## 5. What 13c prints, and NOT MEASURABLE

Per seed and generation of the FROZEN arm (pilot, no claim read):
- `reused` = |CARRIED part of `used`|; `not_reused` = carried grown units present minus `reused`; total grown beside.
- NOT MEASURABLE (printed instead of the counts) when: the EXAM sitting is unsolved; `routing` is missing/malformed;
  any solve-window read has `joint_only`, `joint_residual`, `baseline_mismatch` or a non-empty `linked`; or the arm
  grew no units (v1 or no growth: by construction, as 13b). The count of joint_only seeds is printed beside (Q2).
- An empty CARRIED reused set: that seed is NOT MEASURABLE ("no reused unit named"); no sentence credits reuse. Before
  the F5 lift every column is zero, so 13b would otherwise silence an empty set against an empty set. 13c prints 0
  with the N40.8 label "units fire; read with zero feed weight" (A fold 4).
- These conditions are new to 13b/13c. They enter the prereg as dated pre-data amendment N41 (section 30, DRAFT,
  lenses owed) before the claim freeze (A fold 4).
- 13b's existing rules stand on top: a seed with no equal-count unused set is NOT MEASURABLE; more than half the seeds
  NOT MEASURABLE -> any reuse sentence reads INCONCLUSIVE ("reuse not separable").

## 6. Cost

Per scored read: `|path(r)| + 2` extra reads on a copied pool (baseline, one per path unit, the joint; plus one more
for the residual when `touch` is non-empty). Lens B measured on ii.twin after ii.xor grew (45 units, pool 256): pool
deepcopy 2.4 ms, `_turn_features` 7.3 ms per episode, so about 0.33 s per scored read at k = 45. A read costs time
roughly in proportion to the unit count, so the total grows with n^2: about 30 s per scored read at 450 units. The
pilot's price fields (E5.12 / PRICE) must include it.

DEFERRED (not in v1): B's cost fix (for unlinked units silencing u is exactly `phi[u] = 0.0`: compute the latencies
once and redo only the feed and percept). It lands only with a red that it is byte-equal to the full re-read.

## 7. Open questions of r0 (all ruled in r1; kept for the record)

1. Q1, the solve window: union (proposed) vs solve read only vs intersection.
2. Q2, `joint_only` -> NOT MEASURABLE (proposed) vs naming all of `path(r)` on such reads.
3. Q3, the feature compare: exact float equality (proposed; the read is deterministic on a copied pool) vs a
   tolerance. Lens B: confirm determinism of `_turn_features` on a deep-copied pool across processes.
4. Q4, whether 13b's reused set should be the CARRIED part only (proposed) or all of `used`.
5. Q5, where the per-read hook lives: inside `_turn_features` callers on the scored-read path only (proposed), so the
   teach path and `posed_keys` (gate 10) are untouched and their goldens do not move.
6. Q6, does E5.10 now become buildable before T6b's in-sitting growth carries units on the engine path? The record
   can be built and red-tested on fixtures now; on the real stream it reads NOT MEASURABLE until grown units exist
   there (13b's input note).

## 8. r1 folds (lens A and lens B on r0 cbfe6c85b, 2026-12-21; both CONFIRM WITH FOLDS)

- A1 (HIGH) window rule pure, `used` + sha256 logged before any 13b re-sit, red refuses a re-sit without it: sec 2.3.
- A2 (HIGH) half 2 keeps units active and crossing with sub-threshold columns: sec 4. Same as B6.
- A3 (HIGH) half 1 asserts the planted units carry the solve: sec 4.
- A4 (HIGH) the new NOT MEASURABLE conditions + empty CARRIED reused set enter the prereg as N41: sec 5, prereg sec 30.
- A5 (MED) observer-effect red; A6 (MED) baseline per read; A7 (LOW) single-read counterfactual disclosed; A8 (LOW)
  silence_units line pinned at build.
- Q1 union; Q2 NOT MEASURABLE + count beside; Q3 exact + baseline; Q4 CARRIED only; Q5 served turn handler only; Q6
  buildable now on fixtures, NOT MEASURABLE on the stream until T6b and the F5 lift.
- B1 (HIGH) `_turn_features(units=None)`, no swap; B2 (HIGH) the re-read = deepcopy, reset, count 0, replay all turns
  with recorded afferents; B3 (MED) joint residual; B4 (MED) linked units refused by name in v1; B5 (MED) fixture
  ii.xor -> ii.twin at a per-column gain; B6 (MED) as A2; B7 (LOW) |path|, |touch|, dlead_zero printed; B8 (LOW)
  copy red via held_digest. B's cost fix deferred (sec 6).

## 9. r2 notes (lens A and lens B on the PR 138 build 27e293b30, 2026-12-21; both CONFIRM WITH FOLDS; folded at 42d650763)

- **Composite actors (A fold 1).** Sec 2.4 said `touch` should include out-votes on a composite-answer actor. The v1
  build does NOT read the out-vote route: on an actor whose factory answer is `COMPOSITE_ANSWER` the read row is
  `{"read", "units_present", "composite": true}` and names nothing, so the seed reads NOT MEASURABLE (N41 item 2).
  Reading out-votes is owed with the composite route's own design (G3 alpha route), not here.
- **Flags the build adds to sec 5 (A fold 1).** `joint_cancel` (all of path silenced leaves the read unchanged yet a
  single unit moved it), `composite`, and `no_capture` (the scored read handed out not exactly one start state;
  B fold 1: a second op-"read" inside the window would otherwise be described). All read NOT MEASURABLE. N41 item 2
  lists them.
- **Schema (A fold 2, B fold 5).** The record's top level now carries `units_present` (the first scored read's) and
  `scope {problem, out_of_scope_crossed}` (sum over reads of crossed units whose column O4's scope removed;
  report-only). Each unflagged row carries `read, units_present, baseline_mismatch, crossed, path, linked, touch`
  (+ `joint_only, joint_residual, joint_cancel, dlead, dlead_zero, out_of_scope_crossed`); `routing_used` reads a
  row missing any of the first seven as malformed. The record's and rows' keys are whitelisted by a red (B fold 6).
- **What half 1 does not assert (B fold 2).** The unsilenced answers' correctness: ii.twin is bound unsolved and its
  reader untaught; the fixture's solve is the `planted` marker. The red shows the answers DEPEND on the named units.
  Nor `used` == every planted unit: a path unit whose single silencing leaves the features byte-equal is not used
  by definition; the red checks `used` lies inside the planted ids and each left-out path unit moves nothing.
- **silence_units** is at `growth/candidate_lifecycle.py` line 126 at the build commit (A fold 3).

**Reviewer D folds on PR 138 (2026-12-21).** (1) The re-read runs on a deep copy of the captured start state AS IT
IS (the capture is taken after `_pose`'s reset, so `_pose` is matched exactly; a second reset would move a start
state with a non-zero count or live carriers). Red: a warmed start state (count 1, features differ from a reset
pool's) keeps its baseline; the old reset form reads baseline_mismatch on it. (2) `cpu_s` on a served sitting
includes the routing re-reads (1 + |path| + up to 2 per scored read), which run inside the examinee: instrument
overhead, not the learner's own cost (matters to any G9 C-COST read that shares the path).
