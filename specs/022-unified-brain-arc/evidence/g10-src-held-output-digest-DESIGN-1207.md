# SRC DIGEST ROW: held-read OUTPUT digest on a shared population (DESIGN r0, 2026-12-07, draft only)

Owner: G3 (PR 23). Asked by A+B 07:13Z. HIGH priority. It must land before any live port composite use and
before the shared-admit row. Until it lands, per-item held answers are the ground truth (the (a) re-run driver
reads them).

## 1. The defect (why-look, evidence g10-alpha-retention-partmoved-whylook/)

`PosedActor.held_digest` (posed_problem.py ~2308) hashes `reader.state_mark()` (learner, solved stamp, the
return port's FULL weights), `unit_rows(self.units)`, `self.feed`, and a reservoir fork fingerprint. On a
multi-problem port, `self.units`, `self.feed` and the port rows are the WHOLE shared population. So any
actor's join moves every actor's digest even when no answer moves. The three spent replays showed this:
0 answers moved; only other actors' rows, units and feed moved.

## 2. Consumers of the population-wide digest (A: complete list from `grep held_digest`, at 405575eb)

| site | use | fail-closed? |
|---|---|---|
| brain.py `composite_held_digest` (~6848) | Q digest + each part's digest | no src caller; tests (test_g10_alpha_route 514-627, test_g10_composite_port 185-193) |
| brain.py `_g9_composite_solved` (~7466) | each part's digest on Q's solve row (`composite_solved.parts[p].digest`) | recorded, shape-checked (posed_problem.py ~1097), never compared |
| brain.py composite teach fill (~7573) | `part_reads[i][2]` = part digest[:16] (live-home provenance) | recorded, shape-checked (~979), never compared |
| growth_loop.py `CanonicalGrowthAdapter.held_digest` (~1829) | passthrough | no src caller |
| grower.py `_off_loop_snapshot` (~1690) and `_solve_snapshot` (~1704-1706) | the attempt digest must equal the current digest; a read must not move it | FAIL-CLOSED (AdmissionRefused / RuntimeError), on Grower-driven learners (`learner.held_digest`), which can be a bound PosedActor through the adapter |
| instruments/growth_campaign.py (~575) | the attempt record's digest (fixture learners) | binds the grower's off-loop check above |

R-PART-CHANGE (brain.py ~6771) compares probe ANSWERS, not digests. It is out of scope and keeps its form.

## 3. Form (B's): digest the held read's OUTPUTS, not own state

`held_output_digest()`: for each episode of the problem's first teach epoch at its seed (the held-item probe
set, as `held_items`), take the held read's answer and the reader's per-label drives on that read, as exact
float bits (`struct.pack('d')`). Hash the list in teach order, under a version tag `"held_out.v1"`.

- Why outputs and not own state (B): a joined unit can change a part's read through the shared feed (its out
  term or its spikes into the reader) while every own-state field is unchanged. Outputs see that; own state
  does not.
- Drives are needed beside answers: a lead can shrink with no answer flip. Retention is answers; the margin
  move is the early warning.
- Capture: the read effect already computes the reader's drives. One src seam (`capture=` on `_effect` for
  `op == "read"`, filled only by the digest) exposes them, with a red that a normal read is byte-identical
  with and without it.
- Cost: one held read per probe item (4-8 here) per digest, the same as `held_items`. Scale line: linear in
  the probe set, independent of population size; at 1e6 units the per-read cost is the read itself.
- Composite: `composite_held_output_digest` = Q's outputs over its probe (`_g9_composite_probe`'s set) with
  the parts' CURRENT answers, plus each part's own output digest.

## 4. Consumers switch (one-way door)

- Q's solve row: `composite_solved.parts[p]` gains `"held_out"` (the new digest). The old `"digest"` is kept
  on rows written before the door. New rows carry `"held_out"` and the door field `"digest_v": "held_out.v1"`.
  A row with `held_out` refuses an older build by field set (git-show red, as step 3's marker).
- `part_reads[i][2]` takes the output digest under the same door.
- Grower snapshot checks: compare `held_output_digest` when the learner is a port actor. Non-port learners
  are unchanged, because their own state IS the population.
- `held_digest` stays (it is the right whole-state mark for a private actor), renamed in docs as
  "population state digest", and is never used as a retention signal on a port.

## 5. Reds (written first, own commit)

1. A silent join (fixture: twin's quiet units join after xor is solved) leaves xor's `held_output_digest`
   unchanged, while `held_digest` moves (documents the old defect).
2. A planted joined unit with non-zero drive on a held item of xor (out term into xor's reader, or a spike
   on the shared feed) moves xor's output digest. The same plant moves no own-state field (shows why outputs).
3. Drive-only move: a plant that shrinks a lead without flipping an answer moves the digest.
4. Byte-identity: a held read with the capture seam equals one without it, on every item.
5. One-way door: a composite solve row with `held_out` is refused by the last pre-row build (git show), and
   a pre-door row replays with its old `digest` field accepted.
6. Grower: on a port actor, an unrelated join between the solving attempt and the off-loop snapshot does NOT
   refuse; a real output move does.

## 6. Open for A+B

- Q1. Per-label drives at exact float bits (recommended), or answers plus leads rounded to a stated
  resolution? Exact bits make a no-op join a strict test; rounding would hide one-ulp moves.
- Q2. Probe set = the first teach epoch at the problem's seed (as `held_items`), or every taught epoch?
- Q3. Grower checks: switch only port actors (recommended) or all learners?

## 7. A+B answers (07:49Z) and build record

- Q1: exact bits plus a platform/BLAS key, never rounding. Same key: exact comparison. Across two known keys:
  answers exact, drives within relative 1e-9 (`HELD_OUT_CROSS_KEY_RTOL`). An unknown key fails.
- Q2: the probe set is the actor's held items. For a plain actor that is the problem's first teach epoch at
  the actor's seed. For a composite it is the compose_held_read episodes of `_g9_composite_probe`, with the
  parts' CURRENT answers.
- Q3: port actors only, with a red that a non-port actor's digest is byte-identical to today's.

BUILT (reds ad5103ca, tests/test_g10_held_output_digest.py, 11 reds):
- posed_problem: `HELD_OUT_V`, `platform_key()`, `held_out_digest`, `compare_held_out`, `retention_digest`,
  `PosedActor.held_output`.
- Validator door: the solve row accepts {parts, probe} or {parts, probe, digest_v, held_out_key}, with
  parts[p] carrying held_out under the door. part_reads rows accept 3 or 4 fields.
- brain: `held_output_record`. `_g9_composite_solved` adds the door fields on a shared actor. The part_reads 4th
  field (held_out digest prefix) is added for a shared part.
- growth_loop: `CanonicalGrowthAdapter.held_digest` -> `retention_digest`.
- interaction_learning: the `_g9_capture` seam in `_argmax_label` (a list copy of the drives, only while a
  held_out read sets it).

Disclosure: three reds were fixed for test plumbing after the build, with no assertion loosened.
- The part_reads red used malformed turns; it now uses `_episode()`.
- `_private_brain` yields a tuple.
- The solve-row red now reads the applied row from Q's factory, because the door adds composite_solved inside
  `_g9_door` after the wrapper saw the value.

Related tests: 620 pass. 1 fail, `test_grower.py::test_brain_five_arm_matches_t0` (STDLIB perception tier
launch fault). It fails identically on the pre-build tree, so it is pre-existing.

`composite_held_digest` (no src caller) is left as is. Its use in a retention check on a port is refused by
this record: use `retention_digest` or `held_output_record`.

## 8. Fold (A CONFIRMS, B CONFIRMS WITH CHANGES, 08:16Z)

- B MEDIUM (a): a port composite solve row keeps the FULL records as `held_out_records` {digest: {v, key,
  items}}. The validator checks each record against its digest and the row's key; parts[p].held_out must name
  one of them. part_reads keeps the 16-char prefix as provenance only.
- B MEDIUM (b), the rule: a digest compare across different keys is UNREAD, never "lost". The comparer is
  `posed_problem.held_out_check(brain, pid, stored_record, known_keys)`. It re-takes the record under the
  current key and runs `compare_held_out`, returning held / moved / unread. Red: a different-key record of the
  same read reads unread (unknown key) or held (both keys known), never moved. A mutant without the unread rule
  fails the red.
- B low 1: red that every recorded answer is the argmax of its captured drives (ties to the lowest index), on
  xor, twin, the composite and the 3-turn i.S0C0.
- B low 2: the held_out read runs under `threadpool_limits(1)`, and the key ends in `|blas1`.
- B low 3, scale: a record costs one held read per probe item. A composite record also re-reads each part per
  probe item (parts x epoch length extra reads, e.g. 2 x 32 for c1d). A solve row on a port takes one record per
  part. The cost is independent of population size.
- B low 4: `test_grower.py::test_brain_five_arm_matches_t0` (STDLIB perception tier launch fault) fails on the
  pre-build tree too. `snn_data_lake._native` was present (cpython-314t .so) when it failed. It belongs in
  ENGINE-BATTERY-OWED, which lives on PR 21, not on this branch; the coordinator was asked to add the line.
- Fixture finding: a reader whose `respond` is planted (test plant, no `_argmax_label`) gives the capture seam
  no drives, so held_out.v1 refuses ("produced no drives", fail-closed, kept). Drivers that plant a part must
  feed the seam before they run on this build. Check A used a test-side indicator for the planted xor part,
  labelled.

CHECK A (cloud, no seeds; tests/held_out_check_a.py; `g10-src-held-output-digest/check-a-50166-S0C1.json`):
- The spent run 50166 i.S0C1 replays BYTE-IDENTICAL to its stored line. The planted-indicator wrapper was
  installed for both replays.
- held_out.v1 is UNCHANGED across P's join and teaching for xor (planted indicator), twin (real) and Q (real).
- The old population held_digest MOVED for all three.
- Key `x86_64|py3.14|numpy2.5.5|scipy-openblas|blas1`.

CHECK B (owed, Luan's Windows, joined to the Windows GOLDEN item):
- the same fixture state reads "different key, answers equal, drives within tolerance", never a refusal;
- the same record across two process restarts there is byte-equal.
Until check B passes, fail-closed use stays within one platform key.

## 9. Small adds (A+B 08:28Z, confirmed 85ad7b89)

- A: a fail-closed UNREAD is visible. `held_out_check` counts it in `brain._g9_held_out_unread_session_only`
  {problem: n} and sets `brain._g9_held_out_status = "held_out UNREAD: platform key changed (<pid>: stored
  <key>, now <key>)"`. These are kept apart from `_g9_port_counts`, so spent drivers' rows still replay
  byte-identical. The red is extended.
- B: threadpoolctl is a declared core dependency (pyproject.toml `[project] dependencies`, "THE THREAD-POLICY
  INSTRUMENT"), not only present in the cloud venv.
- B, record size beside the scale line: a record holds items x labels hex floats. Each float is about 22 ASCII
  characters, so a record is about 22 x labels x items bytes plus the answers. Examples with 9 labels:
  - ii.xor or ii.twin (4 items): about 0.8 KB;
  - i.S0C0 (8 items): about 1.6 KB;
  - c1d (32 items): about 6.3 KB.
  A port composite solve row stores one record per part. The size is independent of population size.
- Every citation of Check A's xor case says PLANTED: xor's record there used a test-side indicator of the
  planted answer, not a real read.
