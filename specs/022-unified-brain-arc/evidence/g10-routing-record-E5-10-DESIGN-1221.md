# G10 E5.10: the per-EXAM-sitting routing record on the posed path (DESIGN r0, 2026-12-21)

Status: r0 DRAFT, text only, no code. For lens A (protocol) and lens B (code). G10 thread.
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
- The only silencing operation is `silence_units` (growth/candidate_lifecycle.py:~122), returning a silenced COPY
  (clears `active`). 13b uses it, so the record's definition must be stated through the same operation.
- FINDING F5-NULL-CARRY (G3, 2026-12-15, tests/test_g3_f5_feed_law.py): at join_law_ordinal.v1's amplitude a unit can
  cross, carry a non-zero feed column, and still leave the features BYTE-IDENTICAL (drive below the pool's
  threshold). So "spiked and has weight" does not mean "the answer depended on it".

## 2. Definition of "a grown unit the EXAM solve used"

### 2.1 Three nested sets per scored read r (all from one sitting, no score needed)

- `crossed(r)`: grown units with a non-None latency on the read's last turn (the `crossing` dict `_turn_features`
  already returns). Free.
- `path(r)`: units in `crossed(r)` whose in-scope feed column is non-zero (any row of `scoped_feed(rows, ...)` for
  this problem has a non-zero entry at the unit's column). Free.
- `touch(r)` (THE DEFINITION, proposed): units u in `path(r)` such that re-reading r on a deep-copied pool with
  `silence_units(segment, [u])` changes the read's features (any element, exact float compare). Cost: one extra
  read per unit in `path(r)`, on a discarded copy.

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

Beside (report-only, never part of `used`): per unit in `touch(r)`, `dlead` = the chosen label's lead with the unit
silenced minus without (from `margin_counted`'s drives). A+B can see whether named units mattered to the answer.

### 2.3 Which reads count

The examinee never knows which reads were right (scores are sealed). So:

- The examinee records `touch(r)` (and `path(r)`, `crossed(r)` counts) for EVERY scored read of the EXAM sitting,
  keyed by the read's id (its event index in the sitting's transcript).
- The scorer, after sealing, selects the reads of the solve: from the read at which its solve criterion is first met
  to the last read counted toward that criterion. `used = union of touch(r)` over them. Unsolved sitting: `used` is
  NOT DEFINED (13b reads no unsolved seed; censored rows carry no reused set).
- Open for lenses (Q1): union over the solve window (proposed) vs the solve read only vs the intersection over the
  window. The union is conservative for 13b's question (any unit the solve leaned on is "reused").

### 2.4 Composite actors (alpha route)

On a COMPOSITE_ANSWER actor a unit can also act through its `out` vote. `touch(r)` then also includes units whose
single silencing changes the composite answer's vote vector. Not needed for the N40 / cap4d stream; stated so the
record is not silently wrong if a composite actor sits.

### 2.5 Joint check (one extra read per scored read)

Re-read r with every unit of `path(r)` silenced at once. If the features are unchanged, `touch(r)` must be empty
(red). If they change but `touch(r)` is empty, the read carries `joint_only: true`: the solve leaned on the units
jointly but no single one is necessary. 13b then reads that seed NOT MEASURABLE ("reuse not separable at unit
level"), never a pass.

## 3. Where it is written, and the schema

- Written examinee-side, by the posed actor's read path, on the sitting's discarded copy (the copy N4 already uses),
  never on the carried home. The silencing re-reads use deep-copied pools (as `posed_keys` / R-F5-CARRY's
  `_features` do) and return nothing to the actor.
- Carried on the receipt as a new field `routing` (next to `units_admitted` in `served_receipt_fields`,
  instruments/engine_generation.py:572). The scorer copies it into the sitting row. It holds no answer, label or
  score: only unit ids, read ids and counts, so it leaks nothing the scorer does not already send.

```
"routing": {
  "schema": "g10.routing.v1",
  "definition": "touch.features.single_silence",      # sec 2.1; a change of definition = new schema id
  "units_present": <int>,          # grown units on the actor at the first scored read
  "units_admitted": <int>,         # = the receipt's units_admitted (N36.3), copied for the join check
  "reads": [ {"read": <int>, "crossed": <int>, "path": [<unit_id>...], "touch": [<unit_id>...],
              "joint_only": <bool>, "dlead": {<unit_id>: <float>}} ... ],
  "scope": {"problem": <pid>, "out_of_scope_crossed": <int>}   # O4: crossed units whose column is not in scope
}
```

- Join with `units_admitted` (N36.3): `units_present` = carried + admitted this sitting. A unit admitted this sitting
  may appear in `touch` (it grew inside the sitting and the solve used it). The scorer reports `used` split into
  CARRIED (born before the sitting; the ids the carried home holds) and IN-SITTING. 13b's reused set for the carry
  question is the CARRIED part; in-sitting units are reported beside it.
- O4: `scoped_feed` already zeroes out-of-scope columns, so an out-of-scope unit can never be in `path` or `touch`.
  `out_of_scope_crossed` counts crossed units it removed (report-only, makes the scope visible).
- Missing or malformed `routing` on a solved EXAM row: 13b and 13c read that seed NOT MEASURABLE (mirrors N36.3's
  missing-field rule), never FAIL or HALT.

## 4. The two-halved red (E5.10)

Built from helpers that exist on the stack:

- **Half 1, planted solve through named units.** Fixture as R-F5-CARRY (tests/test_g3_f5_feed_law.py, `_features`,
  `_bind_direct`) on c1d -> ii.twin with the feed amplitude x10 (the setting where G3 showed the features move),
  two grown units placed so they cross on the EXAM items and carry in-scope columns. Assert: the record's `touch`
  over the solve window = exactly those two ids; `path` contains them; `joint_only` false. A third grown unit that
  crosses but has a zero column is in `crossed` only. A fourth with a non-zero column but sub-threshold effect
  (amplitude x1, F5-NULL-CARRY setting) is in `path` and NOT in `touch`.
- **Half 2, planted solve through none.** Same actor with `posed_plant.planted` (tests/posed_plant.py) planting the
  answers, every grown unit silenced via `silence_units` (or the feed zeroed: the zero-column null arm of N40.8).
  Assert: `touch` empty on every read; `joint_only` false; the scorer's `used` empty.
- **Leak red.** The receipt's `routing` holds no label strings and no answer fields (key whitelist).
- **Copy red.** The carried home's actor digest (`reader_weights_digest`, feed, segment) is byte-identical before and
  after a sitting that wrote the record.
- **Redundancy red.** Two units each alone sufficient: both in `touch` (features move when either is silenced).
  Pins the choice in sec 2.2 against the answer-flip alternative.

## 5. What 13c prints, and NOT MEASURABLE

Per seed and generation of the FROZEN arm (pilot, no claim read):
- `reused` = |CARRIED part of `used`|; `not_reused` = carried grown units present minus `reused`; total grown beside.
- NOT MEASURABLE (printed instead of the counts) when: the EXAM sitting is unsolved; `routing` is missing/malformed;
  any solve-window read has `joint_only: true`; or the arm grew no units (v1 or no growth: by construction, as 13b).
- 13b's existing rules stand on top: a seed with no equal-count unused set is NOT MEASURABLE; more than half the seeds
  NOT MEASURABLE -> any reuse sentence reads INCONCLUSIVE ("reuse not separable").

## 6. Cost

Per scored read: `|path(r)| + 1` extra reads on a copied pool (one per path unit, one joint). With k path units and
R scored reads, (k+1) x R reads per sitting. At the pilot's G and the dense family's small unit counts this is small;
the pilot's price fields (E5.12 / PRICE) must include it. If k grows large (scale), the record may cap `path` at the
K highest-|column| units with a `capped` flag; not proposed for v1.

## 7. Open questions for lenses A and B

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
