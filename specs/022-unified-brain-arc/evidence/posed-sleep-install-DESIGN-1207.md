# Posed reader: sleep consolidation that installs the certificate's separator (step 3)

Dated 2026-12-07. Design r0, NOT BUILT, design only. Author: G3 thread (PR 23). A asked for it in parallel
with the PA-I dev gate (21:04Z, relayed). B's five conditions are in `posed-reader-pa1-DESIGN-1207.md`
sec 6. B records this as the losing option. It goes to Luan **framed as a choice**, never built without
both reviewers and Luan's yes.

## 1. Why

Step 0 (PA-I design sec 1) installed the certificate's separator into a reader copy at dev seed 0. The
held read was 8/8 right, 8/8 ahead by D1, min lead 0.37719 and max |w| 4.0. So for that problem the answer
weights exist and the online rules do not find them within the cap (bound about 41,800 steps against
3,200). The fallback is the brain's own sleep. It consolidates by **installing** the separator the
certificate already computed, instead of learning it. That is not learning, and it is labelled so
everywhere.

## 2. When it fires (all must hold, judged at sleep, per posed actor)

1. The reader is unsolved (`reader.solved is None`). Plain actors only: a composite is refused by name
   (`CONSOLIDATE_COMPOSITE`) until designed.
2. The learned path was tried first. The reader's teach count has reached its bind row's `teach_cap`
   (the POSED_TEACH_CAP state; Q1).
3. A fresh certificate on the current state, with the exact code kind **SEPARABLE_IN_CONE**:
   - after the perturbation reads (`sensitivity_split` all SEPARABLE_IN_CONE, and the 4-ulp
     `at_resolution` read not a CAPACITY kind);
   - margin >= T (= max(D1, floor));
   - separator max |w| <= w_max (the canonical band).
   **CAPACITY_IN_BAND, CAPACITY_AT_RESOLUTION, CAPACITY_IN_CONE, UNRESOLVED and every other kind never
   install**, each by a red.
4. A digest check: the certificate's digests (fork, units, feed, afferents, encoding) equal the current
   state. A stale certificate is refused.
5. Budget: one certificate per unsolved reader per night, up to a per-night cap. A reader over the budget
   stays unsolved, counted (`consolidate_over_budget`).

## 3. What it writes

- Only that reader's neuron weights, set to the separator rows. The rows pass through the band: they are
  already <= w_max (condition 3), and the ratchet check is asserted, not applied.
- No unit, feed, port row, other reader or population state is touched.
- **Staged and guarded** (as step 3 of the composite port does). The install is applied on a staged copy,
  and these are judged before commit:
  (a) the installing reader's held read on the staged copy: 8/8 right and ahead by D1, in band. Otherwise
      it is refused and counted (`consolidate_read_failed`). This is a guard against a certificate that does
      not reach the real read.
  (b) every other posed actor's held_out.v1 record is byte-equal on the staged copy (the same platform
      key; an unknown key is unread and refuses).
  (c) the composite probe (`_g9_composite_probe`) is unchanged for every composite that names this
      problem as a part.
  Any failure refuses the whole install. Nothing is written, and the reader stays unsolved.
- The reader's later solve row carries `provenance: "certificate-installed, not learned"`. That label rides
  in every report row that names the problem.

## 4. Journal and replay

- A new posed op `consolidate`, appended through the one posed door, holds:
  - `problem_id`;
  - the installed rows (exact floats);
  - the certificate record (kind, margin, T, digests, `sensitivity_split`, `at_resolution`);
  - the staged guard results;
  - the night id.
- Replay **applies the recorded rows and never re-solves**. It checks the recorded digests against the
  replayed state and refuses by name on a mismatch.
- Older builds refuse the op: it is an unknown typed posed operation, a one-way door.
- After an install, the reader takes no teach until its solve row. The normal solve op follows the next
  held read that solves.

## 5. Dormant

- `CONSOLIDATE_LIVE`: no live caller, and the live home refuses the op by name. Turning it on is Luan's
  choice, put to Luan as a choice: the brain may install what its certificate proves, labelled "not
  learned", or keep only learned solutions.
- It needs no PR 59 pinned function. The install writes `neuron.w` through a new unpinned helper. The
  guard uses `held_output_record` and `_g9_composite_probe`, which are read-only uses of pinned functions.

## 6. Reds (own commit, before any build)

1. Fires: an unsolved reader at its cap with a SEPARABLE_IN_CONE certificate, margin >= T and in band, is
   installed. Its held read is 8/8 ahead.
2. Never fires: one fixture per kind (CAPACITY_IN_BAND, CAPACITY_AT_RESOLUTION, CAPACITY_IN_CONE,
   UNRESOLVED); a perturbation split; margin < T; separator over band; a solved reader; below the cap; a
   composite.
3. Others guarded: a planted change to another actor's held output makes the staged guard refuse.
   Nothing is written.
4. A planted composite-probe change refuses.
5. Journal: replay in a fresh process gives byte-equal reader weights without calling the certificate (a
   raising certificate survives replay). An older build refuses the op.
6. Stale: a digest mismatch at replay refuses by name.
7. Budget: an over-budget reader stays unsolved and is counted.
8. Label: the solve row and the report rows carry "certificate-installed, not learned".
9. Dormant: the live home refuses (CONSOLIDATE_LIVE).

## 7. Scale line

There is one certificate LP per unsolved, capped reader per night. The dev seed 0 certificate is a
SEPARABLE_IN_CONE read with a 14-read sensitivity split; its seconds are recorded in the PR 58 rows. With
millions of problems the per-night cap bounds the cost, and the rest wait for a later night. The certificate
size grows with labels x lines; the n_in = 256 reader's LP is small. At 2,048 lines it is owed a timing row
before any live use.

## 8. Questions for A+B

- Q1: Should it fire only at the teach cap (learned path first), or for any unsolved reader with a
  licensing certificate? Recommended: at the cap.
- Q2: Should composites be refused until designed? Recommended: yes.
- Q3: Install the certificate's separator exactly, or its clipped copy? Recommended: exact. Condition 3
  already requires it inside the band, so they are equal.
- Q4: What per-night cap? Recommended: one install per night until a timing row sizes it.

## 9. r1: B's folds (2026-12-07 21:13Z, relayed by the coordinator). A has not reviewed yet.

B confirms r0 as a design, unbuilt until Luan chooses, with four folds. B still records it as the losing
option to learning.
- **F1 (MEDIUM), atomic install.** The install happens inside the night's single atomic commit point, with
  the `consolidate` row written ahead of the weights. Red: kill between staging, journal and install, then
  restore. The result is the full install or none, byte-equal to an unkilled twin.
- **F2 (MEDIUM), never counted as learning.** Installed solves never count toward learning or growth claims.
  GROWTH >= 6/8, SHAM/BARE, and the L1/L3 tallies count them apart, by name. Red on the reading.
- **F3 (LOW).** The row records the overwritten weights (or their digest) and the replay position.
- **F4 (LOW).** Installed readers have no band headroom: the separator sits at |w| = w_max (sec 1 step 0:
  max |w| 4.0), so any later teaching on them can only move inward.
- B's answers: Q1 at the cap; Q2 refuse composites; Q3 install the exact separator; Q4 one install per
  night until a timing row sizes it (all as recommended).

## 10. r2: A's review (2026-12-07 21:15Z, relayed). A confirms this as the version for Luan.

A agrees with Q1-Q4 as answered in sec 9, with these changes. Still design only.
- **F2 reworded.** Not "never counted as learning". The solve carries its own label, **SOLVED-INSTALLED**,
  kept apart from SOLVED-LEARNED and from growth. Every reading reports the two separately. Red on that
  split (it replaces sec 9's F2 red).
- **Red 10, exact or refused.** Q3's exact install is refused by name (`INSTALL_OUT_OF_BAND`) when any
  separator weight lies outside the band. It is never clipped.
- **Red 11, confirm before stamp.** After the install, a held read must show 8/8 ahead by D1 before the
  solved stamp is written. Otherwise the install is refused by name (`INSTALL_NOT_CONFIRMED`) and rolled
  back.
- **Red 12, capacity goes to growth.** No install on any CAPACITY certificate; that reader goes to growth.
  (This sharpens red 2 to name the routing.)
- **Replay condition, confirmed present.** Sec 4: the journaled `consolidate` op carries the installed
  weights. Replay applies them and never re-solves (red 5 plants a raising certificate). This is B's
  condition 3.

## 11. Build (PR 23; reds 0514d70f in their own commit first; Luan's yes to the build 21:46Z)

- `posed_problem`: `CONSOLIDATE_OPS = ("consolidate",)`, `CONSOLIDATE_V = "certificate_install_v1"`,
  `INSTALLED_PROVENANCE`, `SOLVED_INSTALLED` / `SOLVED_LEARNED`, `CONSOLIDATE_PER_NIGHT = 1`.
  `reader_weights_digest` (float.hex rows, F3), `cone_sensitivity` (branch K's float `cone_core` with
  every PSP entry 1 ulp up, 1 ulp down and four seeded random +-1 ulp patterns, as the a36b0c58 nudges),
  `consolidate_certificate(actor, episodes, labels)` (a FRESH `diagnose_posed` on the actor's own posed
  keys, digests, arm and rule, every label neuron taught; the record carries kind, margin, T, w_max,
  digests, `at_resolution`, `sensitivity_split`).
- `posed_source`: the `consolidate` row (fields op, problem_id, consolidate_v, night, rows, certificate
  with kind SEPARABLE_IN_CONE, guards, overwritten {digest, replay_position}); a solve row may carry
  `provenance` = INSTALLED_PROVENANCE only. Older builds refuse both (unknown op / field set).
- `PosedActor`: `consolidate_check` (CONSOLIDATE_COMPOSITE, _SOLVED, _INSTALLED, _BELOW_CAP);
  `validate_effect` on a consolidate row adds the shape, INSTALL_OUT_OF_BAND and CONSOLIDATE_STALE
  (the reader's weight digest and last event id must equal the row's `overwritten`, live and at replay);
  the router `effect` sends the op to `_consolidate`, which writes the rows and records
  `factory["installed"]` (night, provenance). No PR 59 pinned function is edited (`_effect` untouched).
- `Brain.consolidate_posed(problem_id, *, night)`: the one transaction (CONSOLIDATE_LIVE first; budget
  counted per night; CAPACITY kinds -> CONSOLIDATE_CAPACITY_TO_GROWTH, counted; CONSOLIDATE_KIND,
  _SPLIT, _MARGIN, INSTALL_OUT_OF_BAND). The separator is written on the live actor only to judge the
  guards, then the actor is rolled back (its own snapshot): composite probes (CONSOLIDATE_GUARD_PROBE),
  every other actor's held_out digest (CONSOLIDATE_GUARD_OTHERS), the installed held read right and
  ahead by D1 over all labels (INSTALL_NOT_CONFIRMED). A pass journals the row through the one door,
  whose effect writes the rows (F1: the row is appended before the weights; a crash after it replays
  whole). The door refuses a consolidate row on the live home and outside this method
  (CONSOLIDATE_ONE_TRANSACTION), and stamps `provenance` on an installed reader's solve row.
  `posed_port_report` lists `solved_installed` apart from `solved_learned`, and the `consolidate` counts.
- After the install the reader takes no teach (its count is at the cap: POSED_TEACH_CAP).
- Reds: tests/test_posed_sleep_install.py 28 pass. Related: 351 pass across the posed, gate 10, port, shared-admit, digest and alpha files; 1 pre-existing fail (form hash, already sent). One build fix to my own red, disclosed: red 11 compared
  `actor.snapshot()`, which holds the pool object by identity; it now compares `state_dict()`.
  Mutants (each restored after): others guard off fails red 3; confirm off fails red 11; stale check off
  fails red 6; split check off fails the split red.
- Not built here (owed to the dev gate and the amendment): the driver tallies (GROWTH >= 6/8, SHAM/BARE,
  L1/L3) counting SOLVED-INSTALLED apart by name; the sleep caller that runs `consolidate_posed` at a night
  (today it is called directly). The per-night budget counter is session-only.

## 12. Folds before the dev gate (A + B, 2026-12-07 22:10-22:11Z, relayed)

- **A: one licensing rule.** PR 58 (02f46ea5, the exact posed certificate with the signed 14-perturbation
  rule, `_cone_decision`) is merged into PR 23 at de8da74c. `consolidate_certificate` now records the
  certificate's own decision (`why`, `base_kind`, `sensitivity_verdict`, `sensitivity_split`,
  `sensitivity_reads_run`, `exact_seconds`); my six-read `cone_sensitivity` is removed. An
  UNRESOLVED-SENSITIVE decision refuses as `CONSOLIDATE_SENSITIVE`; a SEPARABLE decision must report
  verdict `licenses` on all 14 reads (`CONSOLIDATE_SPLIT` otherwise). Red: only the T+ read at 1e-9
  relative crosses sides while every PSP ulp read stays SEPARABLE; the install is refused.
- **B MEDIUM: guards on a copy, not cited as a lock.** The guards now run on a staged copy made by the
  trial fork's own codec copy (`_g9_copy_slice`), with the separator written into the copy only; the live
  actor is never written before the row. Red: every held read the guards make sees the live reader at its
  pre-install weights.
- **B LOW: the night's budget survives a restart.** It counts the night's journaled installs (each row sets
  `factory["installed"]["night"]` on replay) or this session's attempts, whichever is larger. Red: a
  restart after an install keeps the night spent.
- **Build fix, disclosed (fixture data moved by the merge).** With PR 58's exact core, real ii.xor on the red
  fixture reads CAPACITY_IN_BAND, not UNRESOLVED. The UNRESOLVED red is now planted; real ii.xor is a new
  red 12 (goes to growth); the budget red's first refusal is now CONSOLIDATE_CAPACITY_TO_GROWTH.
- Reds: 31 pass. Related 389 pass, with the same 1 pre-existing fail. Not run: the old build against the
  two new reds (387ed85c has no PR 58).
- Dev gate adds: A's second held read after a fresh-process restart (byte-equal), and B's items (rows vs
  step 0's w*, margin, sensitivity, each guard, certificate time, replay of the row gives the same digest).

## 13. Dev-gate finding, fixed before any read (2026-12-07 ~23:05Z)

The first dev-gate attempt stopped at the install step, before any install: `_g9_copy_slice` (the guards'
staged copy, sec 12) refused "factory fields" on the port Brain, because the slice holds the solved
composite c1d, whose carrier factory carries `composite_solved`, and every restore re-checks the bind
factory. The same check would have refused a checkpoint written AFTER an install (`installed` in the
factory); red 5 had only restarted from a checkpoint before it. Fix: `PosedActor.__init__` checks the bind
fields only, without `POST_BIND_MARKS = ("composite_solved", "installed")` (the marks later rows write);
the factory itself is kept whole. New red: a checkpoint after the install restores the installed reader
and its codec copy round-trips. 32 reds pass. Not covered by a fixture red: the codec copy of a solved
composite on a port Brain (the dev gate exercises it). Nothing was read from the stopped attempt.

## 14. Dev-gate second attempt: the guard refused for its own copy; fixed (2026-12-08 ~00:10Z)

- The second attempt (8e11efe1) taught the fresh reader to its cap (3,200 teaches; epoch 400: 5/8 right,
  4/8 ahead, max |w| 4.0) and then `consolidate_posed` refused with CONSOLIDATE_GUARD_OTHERS after 49 s.
  Nothing was installed.
- Check (report-only, the same staged state at its start, no weights changed): with EVERY actor of the
  shared slice staged as codec copies, the records of c1d and ii.xor already differ from the live ones;
  with only P's copy staged, every record is equal. ii.xor's answer is planted by the dev fixture on the
  LIVE learner's identity (unit_source_recut `respond`), so a copy reads xor's real answer, and c1d
  composes from it. The refusal measured the copy, not the install.
- Fix: only the installing actor is staged (its install changes its reader weights and nothing else), and
  a null check first: the staged registry, unchanged, must read exactly as the live actors (held_out digests
  and composite probes), else `CONSOLIDATE_GUARD_UNSOUND`. New red for it; reds 3 and 4 now plant their
  change keyed on the staged reader holding the installed weights (they keyed on call counts, which the
  null check shifts). 35 reds pass.
- The second attempt's rows are kept for the record beside the third (attempt 2 refused, not read as a
  result of the install).

## 15. A + B conditions on c9c86e92 (2026-12-08 00:05Z, relayed), answered before attempt 3 is read

- A (1), code: `consolidate_posed` builds `staged = {**live, P: copy}` and reads every other actor with
  `held_output_record(p, staged)`, which reads a composite's parts through `registry[part].read_held`
  on that staged registry, so a dependent of P reads the staged copy carrying the installed rows.
  `_g9_composite_probe(q, copies)` reads parts from `{**live, **copies}` the same way. GUARD_OTHERS is
  now judged before GUARD_PROBE (comment in brain.py), so the held_out red names the guard that fires.
- A (1), red `test_a_an_install_that_moves_a_dependent_composite_is_refused_by_the_others_guard`: a
  composite c1d over (ii.xor, ii.twin) on a private brain. The twin install is real (twin's held
  answers go GOAL GOAL GOAL GOAL -> GOAL GREET GREET GOAL). The composite's own held read is PLANTED as a
  join of its delivered part answers, because the fixture composite's unit reads nothing (its held_out
  did not move under the real install with the unit as built: found, disclosed). GUARD_OTHERS refuses;
  twin's weights, the source journal and c1d's held_out are unchanged. Mutant: reading others from the
  live registry instead of `staged` fails the red.
- A (2): owed row, a copy-invariant fixture plant. Until it lands, every guard result on this fixture
  carries the label "fixture plants by live identity".
- B HIGH (i), red `test_b_codec_copies_of_unplanted_really_taught_and_solved_actors_read_byte_equal`:
  on a port Brain, codec copies (`_g9_copy_slice`) of a really taught and solved ii.xor, a solved
  ii.twin and a solved composite read held_out byte-equal to the live actors, staged one at a time and
  all together. Nothing planted. So attempt 2's difference was the fixture's live-identity plant, not
  codec loss.
- 37 reds pass in tests/test_posed_sleep_install.py.
- A + B confirmed 809ff6745 (00:26-00:27Z, relayed). A: the dependent red proves routing, not a real
  composite's response; the owed copy-invariant fixture row also covers "a composite whose unit actually
  reads", so the guard is shown once on a computing composite. B: HIGH closed by (i); in the dev-gate
  record attempt 2's GUARD_OTHERS refusal is an instrument artefact (fixture plant on a copy, this
  section), listed as a stopped attempt with nothing read.

**Dated line 2027-01-02 (reviewers A and B, 2027-01-01; owner G3): REMOVED.** The sleep install was never switched on
outside tests. `Brain.consolidate_posed`, its certificate, its row and its guards left the code, and with them the night
phase of `tests/unit_source_recut.py`. Every solved reader has learned its answer. A home that holds a `consolidate` row,
an installed reader's solve row or a saved reader with the `installed` mark is refused by name (`POSED_INSTALL_RETIRED`);
the rows are kept.
