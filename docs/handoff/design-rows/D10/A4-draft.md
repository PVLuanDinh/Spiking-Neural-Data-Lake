## Amendment A4 (2026-11-07 06:40 CT, builder-2; D-400/D-400-addendum/D-393 correction; before any pilot data)

Append-only; the 37,813 B above (sha256[:12] 4fc3ff89c2e9) is an exact prefix.
Where A4 conflicts with anything above, A4 governs. Rulings read verbatim: `lanes\DELEGATED-DECISIONS-1028.md`
D-393 (:917-920), D-400 (:977-994), the D-400/D-401 addendum (:1018-1022), D-405 (:1043). Source read at the D10
worktree `b2-d10-1106` (head d2d2ae16) and the control `b2-d10ctl-1106` (2f5a9c22). No code edited, nothing run,
no pilot data exists (D-404/D-405 record no D10 pilot run). pilot.py stays at adaa81fc123b until A4 is agreed;
the changes it owes are listed at the end ("pilot.py changes owed").

### A4.1 Off-target query list (answers D-400 item 1)
- **Why E1 as pinned is VOID.** For kind "ii", `Problem._items` returns `im.UV` (taught_problems.py:80) and
  `Problem._episode` reads `im.TEXTS` (:88-89) on every split, so ii.xor and ii.twin pose the SAME four texts with
  different labels. pilot.py:21/:266 ("off-target = the OTHER pilot problem's") therefore re-reads the on-target
  texts; its E1 is E2 again. Void by construction, replaced here.
- **Selection rule (stated before any output; chosen by source, never by result).** The off-target list is the one
  in-tree text family that (a) is built by the same single-turn B1 construction as (ii)'s texts (one probe turn of
  4 words, <= T_POST = 6, words at ranks by position, fillers per `delayed_cue.check_b1`, delayed_cue.py:354-358),
  (b) uses words disjoint from `im.WORDS` with 52-buckets asserted disjoint from (ii)'s by B1
  (`check_b1_all`, delayed_cue.py:393-414, `disjoint_from_other_families`), and (c) belongs to a registered problem
  this pilot never binds, poses or teaches. Applied to the families at this tree: kind "i"/"u"/"us" fail (a)
  (multi-turn delayed-cue episodes, taught_problems.py:83-85); "c1d"/"ac1d" fail (a) (combo texts,
  taught_problems.py:86-87, a different construction); "aii" alone passes: `dc.TEXTS_AII`
  (delayed_cue.py:236-243, "(ii)'s construction on disjoint words").
- **The list, literal, in `im.UV` order:**
  `OFF_TARGET_TEXTS = ("ram cup emu cod", "ram cup cod emu", "cup ram emu cod", "cup ram cod emu")`.
  Off-target episodes: each text as one probe turn, `PASSES` (= 4) passes, the same text set for every seed,
  problem, tree, state and arm.
- **Asserts at load (any failure = VOID, never substituted):**
  `OFF_TARGET_TEXTS == tuple(dc.TEXTS_AII[uv] for uv in im.UV)`;
  `set(OFF_TARGET_TEXTS) & set(im.TEXTS.values()) == set()`; `set(dc.WORDS_AII) & set(im.WORDS) == set()`;
  every on-target probe text is in `im.TEXTS.values()`.
- **Red (selfcheck, shown firing):** a planted tuple with "cat dog sun sky" appended VOIDs; a planted one-word drift
  of one literal VOIDs.
- **Scope of A3 (conflict, PREREG.md:429-430).** A3 says the other registry ids "are NOT used". A4 narrows that:
  the problem "aii" is never bound, posed, taught or read as a Problem; only its four literal texts are read as
  unposed queries. PILOT_PROBLEMS stays ("ii.xor", "ii.twin").
- **Disclosure (P8 item 4).** E1 (flip rate) needs no label. A1.B3's off-target ACCURACY delta needs one; it uses
  `dc.label_aii` (delayed_cue.py:246-248), a labelling the brain was never taught. That column therefore reads
  "agreement with an untaught separable labelling, intact minus neutered", not accuracy on a learned task, and its
  harm bar (A2.B3) is read with that meaning.

### A4.2 E2's held-out set is held-out ORDER (answers D-400 item 2)
- `Problem._episodes` passes "teach" to `_items` for every non-combo kind (taught_problems.py:134), so a kind-"ii"
  "validation" read is the 4 taught texts in another order (`random.Random(seed + 7_777_777)`, :133). E2's
  "held-out" is held-out ORDER, not held-out items. E2 stays the registered endpoint
  (`specs/022-unified-brain-arc/evidence/g5-readout-variants.md:656`); A4 and the D10 record state this limit.
- **Stronger consequence (disclosed):** under A4.4 every read starts from the same restored state, so even the order
  is moot: E2 is a re-read of the 4 taught texts, PASSES = 4 times each. The per-cell rate has 4 distinct reads.
- **Record:** whether the PASSES reads of one text in one (seed, problem, tree, state, arm) cell give the same brain
  answer. pilot.py gives each read a distinct `event_id` (:246), so a disagreement may be by construction rather
  than noise; either way it bears on "the arms differ only in coupling". **Disposition: not ruled; owed (A4-Q3).**
  No disposition is set here.
- Conflicts: PREREG.md:152 ("dev split only") and :199 ("held-out dev queries") read "held-out" as items; A4 governs.

### A4.3 Organic theta: the birth probe, then the theta report (answers D-400 item 3 + addendum item 3)
- **Static reading (not the evidence, recorded to be tested):** `GrowthLoop.__init__` calls
  `CanonicalGrowthAdapter.require_ready` (growth_loop.py:465-466), which raises `LedgerError("G9_A_UNREADY: ...")`
  unconditionally (:947-949); `CanonicalGrowthAdapter.for_brain` binds (:691-695); a bound `admit()` installs
  CALLER-supplied units (:956-1004, "actual grown-source/admission binding" is in `_MISSING`, :636-641);
  `attempt()` teaches and reads, births nothing (:1006-1044). The in-tree source shape is named by
  `gates/dormancy_gate.py:1046-1051` (`GrowthLoop(source=column_source(..), batch=batch_size(..))`, row "wire",
  no live-root construction yet): `column_batch.column_source` (column_batch.py:75-84) only WRAPS an inner source,
  and the in-tree candidate source is `growth_loop.trace_train` (growth_loop.py:367-399), which takes `threshold`
  from its caller (A1.B1, PREREG.md:230). Grep known positive: `def make_admission` fired (growth_loop.py:413) in the
  same query that found `def batch_size` (column_batch.py:43) and `def column_source` (:75). If the reading holds, no
  in-tree path births ii.xor/ii.twin return-target units, and even a birth through `trace_train` would carry a
  caller-chosen theta. A grep cannot settle it (addendum item 3); the probe RUNS the path. The claim is scoped to the
  path the probe ran.
- **The probe** (a `--birth-probe` mode of the pilot harness, or a separate file under the same code AGREE; run on WT
  and on CTL, each in its own process and own `home.throwaway_home()` + `require_isolated_home()`):
  1. Instrument: counters (monkeypatched wrappers, call-through) on `growth_loop.Ledger.record_units`, the
     GrowthLoop `source` callable, `CanonicalGrowthAdapter.admit`, and `len(ledger.birth_records())` before/after.
  2. **Known positive for the counters:** the pilot's own `bind()` (pilot.py:155-199, `ledger.record_units` at :175)
     run once in the same process must move `record_units` to >= 1 and `birth_records()` by n = 2.
     **Red:** 0 there = VOID (instrument fault); fix the instrument, nothing is read.
  3. **Known positive for A3's citation:** the adapter built by the recipe of
     `tests/test_g9_growth_adapter.py:73` (`CanonicalGrowthAdapter.for_brain` with that test's factory, schedule and
     projections), changing only the problem, constructs for each pid in PILOT_PROBLEMS and `diagnose()` returns a
     kind (recorded); the same constructor with `tp.PROBLEMS["aii"]` raises
     "registered ii.xor/ii.twin problem required" (:666-669). **Red:** a refusal of ii.xor or ii.twin means A3's
     citation (PREREG.md:428-429) is false: stop, amend A3, nothing runs.
  4. **The canonical birth path, run:** `GrowthLoop(adapter, pid, ledger, source, batch=1,
     admission=make_admission(<pilot.py:169-171 fixture values>), resolve_problem=lambda p: p == pid).run()` for each
     pid, and again with the dormancy_gate shape `source=column_source(inner, k), batch=batch_size(arm, k)` for the
     "COL" arm at `column_batch.K_PRIMARY`; `inner` is a counting callable that builds units through
     `growth_loop.trace_train` (it exists only to be counted; any threshold it carries is caller-chosen and never
     reported as organic). Record per run: exception class and message (with `_MISSING` text), inner-source calls,
     `trace_train` calls, `record_units` calls, `admit` calls, birth-row delta.
  5. **Readings, fixed now:** (a) births = 0 with `G9_A_UNREADY` raised and the counters' known positive firing ->
     "no in-tree path births ii.xor/ii.twin return-target units at this tree" (structural limit, P8 item 4; the
     argument's own check is this run). (b) births > 0 through an in-tree source -> the "no path" claim is
     FALSE: the birth rows' thresholds are reported, labelled with who chose them; only a threshold the tree itself
     derives (not the probe's caller argument to `trace_train`) counts as the organic range (A1.N (i) measured). (c) Installation of
     caller-supplied units through a bound `admit()` is NOT a birth by an in-tree source and yields no organic theta;
     it is reported as such. (d) WT and CTL must agree; a disagreement is reported and the pilot does not run until
     it is explained.
- **On reading (a):** the organic range is recorded as **NOT MEASURED** at this tree. A1.N (i)/(ii) report the BOUND
  units' theta (pilot.py:165 gives 0.5 to every unit) and A/theta at crossing; **no graded-gain claim** is made (A2.T
  item 4's ~2x step disclosure stands). **A1.N (iii) still binds:** a live share of 0 probe queries with a return
  target whose max basal drive lies in [theta/2, theta) means the campaign does not run and the owner is told.
- **Acceptance:** reviewer-4 decides whether reading (a) meets D-400 item 3. Without that acceptance the pilot does
  not run.
- Conflicts: PREREG.md:108-109 ("read the range of theta from actual birth rows in the P3 throwaway run") and
  A1.N :335 ("theta over actual return targets"): on reading (a) these become "bound units' theta; organic NOT
  MEASURED".

### A4.4 Rollback per read and the un-rolled read (answers D-400 item 4)
- **Rolled-back reads (accepted):** every held-out read starts from the identical restored state and is rolled back
  (`actor.snapshot` / read / `actor.rollback`), so the arms differ query by query only in coupling.
- **Digest scope:** because the observable is the brain's answer (A4.6), the before/after digest covers
  `actor.state_dict()` AND the state `route_text` reads: the published chat52 context and the chat52 learner's state.
- **Regime 1 (A2.B2 as written, PREREG.md:387-388):** a before/after digest mismatch around the rolled-back reads
  VOIDS the look (rollback failed).
- **Regime 2 (new):** at least one UN-ROLLED `learn=False` read per arm per look (the pilot is one look; the harness
  does one per (seed, problem, tree, state, arm) cell, on the cell's first on-target text), digest before and after,
  both digests recorded. **A change is disclosed and filed as an opening (`lanes\tickets\`), never a void**, because
  rollback isolates it; that read's answer is not used in any endpoint.
- **Red (selfcheck):** a planted read that mutates one weight trips regime 1 (VOID) and is recorded as CHANGED in
  regime 2 (no void).

### A4.5 Seeds, TEACH_EPOCHS, the learning assert, the replacement rule, pairing (answers D-400 item 5)
- **Seed-use census (method).** Read-only text search, scoped ONLY to `lanes\tickets\DESIGN-ROWS-1106` and
  `lanes\tickets\SHOWCASE-EXP`, each query paired with a same-shape known positive:
  (1) exact tokens `\b90(4[89]|5[0-5])\b` (candidates 9048-9055); (2) range forms
  `\b9\d{3}\s*(-|\.\.|to|,)\s*9\d{3}\b|range\(\s*9\d{3}` (an en-dash separator variant also run); (3) base+offset
  forms `\b9\d{3}\s*\+\s*\w+|\w+\s*\+\s*9\d{3}\b` with every base checked for reach into 9048-9055, plus the
  targeted `\b90[0-5]\d\s*\+|\+\s*90[0-5]\d\b|\b90[0-5]\d\s*(-|\.\.|to)\s*9\d{3}` (bases 9000-9055); (4)
  `DEV_SEEDS|SEED_BLOCK`. Every hit is classified by reading
  its line (seed use / not a seed / D10's own proposal). **Known positives:** SHOWCASE-EXP `\b935[0-3]\b` (E3 pilot
  seeds 9350-9353: e3_pilot.py:16, PREREG-E3.md:115, 5 files); DESIGN-ROWS-1106 `\b900[0-7]\b` (D7 DEV_SEEDS
  9000-9007: D7\PREREG.md:140, :405; 6 files). A detector that misses its known positive voids the census.
- **Census result (drafting agent, 2026-11-07 between 06:33 and 06:40 CT by the clock, read-only Grep):** 9048-9055: no seed use in either folder.
  Hits, classified: `D10\pilot.py:44` (the proposal itself, not a use); SHOWCASE-EXP
  `e2\out\win_W2\win_queue.log:12` ("= 9054", RAM arithmetic, not a seed); `e2\out\W-RED_s0\diag.json:556`
  ("0.9053", matched after the decimal point, not a seed). Range forms: D7 9000-9007, D12 9506..9509, E3 9350-9353;
  none covers 9048-9055. Base+offset bases: 9300, 9301, 9303, 9312, 9400, 9500, 9700, 9702 (all > 9055, so no
  non-negative index reaches the candidates); the SHOWCASE-EXP base+offset listing was truncated at 30 lines, so
  "no base in 9000-9055" rests on the targeted query (SHOWCASE-EXP: no match), not on that listing; in
  DESIGN-ROWS-1106 the only base+offset hits are D12's 9500 + s. Replacement candidates
  9056-9063 (`\b90(5[6-9]|6[0-3])\b`): no match in either folder (same known positives).
  **Builder-2 re-runs this census on the day of the pilot** (files change) and records it with its known positives;
  a new hit on a candidate removes it. Disclosed limit: a text census cannot see a seed computed at run time from a
  base below 9048 with a large index, and it covers only the two ruled folders.
- **Seeds:** `PILOT_SEEDS = (9048, ..., 9055)` stand (census clean). `REPLACEMENT_SEEDS = (9056, 9057, 9058, 9059,
  9060, 9061, 9062, 9063)` (literal; D-400 item 5's "next 8 unused DEV seeds"), consumed in order only by the rule
  below.
- **TEACH_EPOCHS = 1, a one-shot pilot constant.** Basis: one `problem.teach_epochs(seed, 1)` epoch = one complete
  pass over the 4 teach items in `random.Random(seed).sample` order (taught_problems.py:103-114), the smallest
  complete exposure (P1 amendment item 3); the reviewed `_teach` (tests/test_g9_posed_actor.py:127-134) teaches ONE
  episode, and the canonical adapter's own construction epoch is exactly one (`teach_epochs(seed, 1)`,
  growth_loop.py:672-674). Not borrowed: `im.TEACH_EPOCHS = 400` (inseparable_mapping.py:99) is G1(c)'s schedule,
  a different job. One-shot power statement: none; the pilot measures SD only and is never a null (A4.8).
- **Learning assert, per (seed, problem, tree):** after teach, `max(actor.port.weights) > 0` (D-400 item 5).
  **Disclosed defect in the assert as the fixture stands:** pilot.py:190 births every return row at
  `"weight": 0.2`, so `max > 0` holds before any teach and is vacuous. A4 therefore asserts the non-vacuous form as
  well: **at least one port weight differs from its born value after teach** (born vector recorded at bind). The
  fixture choice (zero-born rows as in the 437 replacement, tests/test_g9_posed_actor.py:516-527, which makes
  `max > 0` itself meaningful; or the 0.2 rows with the delta assert) is put to reviewer-4 (open question A4-Q1); it
  is decided before data and applied to both trees.
- **Replacement rule for a non-learning cell (written before data):** the replication unit is the SEED. If any of a
  seed's 4 trained states (2 problems x 2 trees) fails the learning assert, the whole seed (both problems, both
  trees, all arms) is dropped, counted and reported (with which state failed), and the next unconsumed
  REPLACEMENT_SEEDS entry takes its slot; no re-teach, no change of TEACH_EPOCHS, no seed chosen by its result. If
  the replacement list is exhausted, the pilot stops and is reported as a structural limit ("the return does not
  learn in one pass on this fixture") to reviewer-4 and the owner; any change of TEACH_EPOCHS is a new amendment.
  Disclosed: dropping on learning conditions the SD on cells where the return learned on both trees.
- **Pairing (accepted):** seed varies `make_brain(seed=...)` and the factory `"seed"`, identical across arms; the
  `make_admission(seed=9000)` value (pilot.py:170) is the copied `_bind` site constant, identical in every cell,
  not a recording seed. Per-seed statistic = mean over the 2 problems, per-problem values reported beside.

### A4.6 Observable: the BRAIN's answer (answers D-400 item 5, last bullet)
- **Primary, for E1, E2, the floor, P0 and every reported rate:** `brain.brain._ixn.route_text(text)` after
  `brain._g9_publish_context(actor)`, the A2.T observable (tests/test_g9_posed_actor.py:547-559), with the
  transplanted state installed in a brain-held actor in the eval process. Neutered: `actor.return_neutered = True`
  then publish (as :557-559). Plant: `gc._apical_gain` forced to 1 (as :577-579, which shows it reaches
  `route_text`).
- **Install route:** owed: the in-tree route by which a restored (transplanted) actor state is installed in a
  brain-held actor slot on BOTH trees (WT and CTL 2f5a9c22), identified by builder-2 and accepted by reviewer-4 on
  the pilot.py sha; no private-attribute substitution of `brain._g9_actors` without that acceptance.
- **Known positive for the observable:** the gated 437 replacement
  (`tests/test_g9_posed_actor.py::test_apical_return_changes_brains_own_next_answer_untrained_and_random_do_not`,
  :547-560: intact == target, neutered == baseline) shows `route_text` moves intact vs neutered on its fixture.
  **Red:** in the pilot harness, the selfcheck runs that fixture through the harness's own install + publish +
  route_text code; if intact == neutered there, the harness observable is blind: VOID, nothing is read.
- **Secondary column, never a substitute:** the posed actor's own read answer (`actor._effect` op "read").
- Conflict: A1.B2 (PREREG.md:252-253) "evaluated READ-ONLY (read episodes, learn=False)"; A4 governs: the read-only
  observable is `route_text` after publish; read episodes are the secondary column and the un-rolled read of A4.4.

### A4.7 E1 owes its own known positive (answers the D-400/D-401 addendum item 2)
- **Rule:** the C-matched additive arm (state A, apical-trained, evaluated on the CTL 2f5a9c22 tree, intact vs
  neutered) must read an off-target flip rate > 0 in the pilot, i.e. at least one off-target flip across all pilot
  cells. **If it reads 0:** E1 cannot discriminate; it is reported as a structural limit and not read (same shape
  as A1.N (iii)); E1 is then not sized and not run in a campaign without a new amendment.
- **Disclosure owed with it (P8 item 4; not a ruling, put to reviewer-4 as A4-Q2):** pilot.py:165 gives every unit a
  uniform `w_in = (0.1,)*52`. By the B1 construction (delayed_cue.py:356-358, :367-368) every 4-word text, from
  `im.TEXTS` and `OFF_TARGET_TEXTS` alike, is expected to carry the same rank multiset (words at ranks 0-3, fillers
  at buckets 0..1, ranks 4-5). If so, B_j(t) is identical on every query, on- and off-target: the grown units carry
  no text-specific feed-forward evidence, apical gating acts identically on every query, section 0's selectivity
  mechanism cannot act through B, and A1.N (iii)'s share is all-or-nothing. **Measured, not assumed:** the pilot
  records per unit, per text, max_t B_j(t)/theta for the on and off sets. The disposition if all are equal is OWED
  (reviewer-4/orchestrator), not set here.

### A4.8 The pilot gates the ARC7 push only; it is never a null (answers D-393 as corrected by D-400 item 7)
- **Rule (verbatim-compatible with D-400 item 7):** an 8-seed pilot is never a null (P1 amendment item 3; P8
  amendment item 4: underpowered = INCONCLUSIVE), and section 5 excludes pilot data from the confirmatory reading.
  What D-393 gates is the ARC7 PUSH: **D10 ships only if the pilot's E2 floor reads a positive mean
  intact-minus-neutered gap on the apical arm while the P0 plant reads 0.** Otherwise D10 is reverted off int3 in its
  own gated commit before the push, not claimed, kept on its branch, and the owner decides (A1.B4). No NULL-RECORD
  and no deletion follow from the pilot.
- **Statistic, exact:** "positive mean gap" = the mean over the 8 per-seed values of (apical intact minus
  apical neutered on-target agreement), each per-seed value the mean over the 2 problems, > 0 as a point estimate.
  This is NOT A2.B3's floor test (PREREG.md:396-398, paired t against a Lan-DeMets boundary), which belongs to the
  confirmatory campaign only.
- **P0 reads 0, exact:** under apical, neutered gives A = 0 so D = B, and the plant gives gain 1 so D = B; the
  plant's brain answer must therefore EQUAL the neutered answer on every read. **Assert per read;** a mismatch means
  the plant does not reach the observable: the pilot is VOID (A1.B3 :264 shape), never a verdict and never a push
  decision.
- **Also gating, from above:** A4.3 (reviewer-4 acceptance; A1.N (iii) share > 0), A4.1 load asserts, A4.4 regime 1.
  Any VOID means no push decision is read; D10 then does not ship in ARC7 (the push requires the charge result,
  D-393/D-405 :1043).
- Conflicts: s5 (PREREG.md:166-168) names the pilot "used ONLY to measure the paired SD"; A4 adds the push gate and
  states it is a landing condition, not a confirmatory reading. A1.B4 (:279-281) writes a NULL-RECORD on an E1/E2
  null after landing; the pilot is not that null and writes none.

### A4.9 Order after A4 (answers D-400 item 6)
builder-2 appends A4 (append-only, this prefix sha, header time from the clock) -> reviewer-4 GO + enforcer
(reviewer-2) AGREE on A4's sha -> pilot.py on a new sha (the changes below) -> reviewer-4 code AGREE on that sha ->
selfcheck with its reds shown firing -> the census re-run (A4.5) and the birth probe (A4.3) with reviewer-4's
acceptance -> the pilot as a LIGHTRUN (HEAVY-RUN.lock checked before every python call, D-403 item 4).

### Open questions (reviewer-4 / orchestrator; answered before data)
- A4-Q1: return-row fixture for the learning assert: zero-born (437-replacement form) or 0.2 with the delta assert?
- A4-Q2: disposition if the per-text B/theta columns are identical on every on- and off-target text (A4.7).
- A4-Q3: disposition if the PASSES reads of one text within one cell disagree (A4.2).

### pilot.py changes owed (pilot.py stays adaa81fc123b until A4 is agreed)
1. Docstring header: PREREG sha -> the post-A4 sha; every "AMBIGUITY-n" marker replaced by its A4 item.
2. A4.1: add `OFF_TARGET_TEXTS` literal; load asserts (literal == `dc.TEXTS_AII` in `im.UV` order; disjoint from
   `im.TEXTS`; `WORDS_AII` disjoint from `im.WORDS`; on-target probes in `im.TEXTS`), each VOID on failure; build
   off-target episodes from the literal (PASSES passes, labels `dc.label_aii`); remove `other()` and the
   `off.episodes(...)` set (:151-152, :265-266). Selfcheck reds: planted overlap, planted literal drift.
3. **Bug:** `_eval` reads `original = gc._apical_gain` for EVERY arm (:279) before checking `gain1`; the CTL tree
   (2f5a9c22) has no `_apical_gain` (grep: 0 hits in CTL grown_code.py, 2 in WT), so `child_eval` on CTL raises
   AttributeError. Selfcheck cannot see it (`tree_head(WT)` only, :415). Fix: touch `_apical_gain` only on the plant
   arm; selfcheck gains a CTL-tree import check.
4. A4.6: the eval child builds `make_brain(seed=..., persist=True)` in its throwaway home, installs the transplanted
   state in a brain-held actor, and answers by `brain._g9_publish_context(actor)` + `brain.brain._ixn.route_text`;
   the actor `_effect` answer is kept as a secondary column. `summarize` computes every endpoint from the brain
   column.
5. A4.4: digest scope extended to the published chat52 context and the chat52 learner state; regime 1 VOID as now;
   regime 2: one un-rolled `learn=False` read per (seed, problem, tree, state, arm) with both digests recorded and a
   CHANGED flag (no void). Selfcheck red: planted mutating read.
6. A4.2: record whether the PASSES reads of one text agree within a cell (disposition per A4-Q3). A4.6: the
   install route accepted by reviewer-4 on both trees; selfcheck runs the 437-replacement fixture through the
   harness's own install + publish + route_text code and VOIDs if intact == neutered.
7. A4.5: `TEACH_EPOCHS = 1` comment carries its basis; record born port weights at bind; assert `max(weights) > 0`
   and "some weight != born" after teach per (seed, problem, tree); the A4-Q1 fixture applied to both trees;
   `REPLACEMENT_SEEDS` literal and the seed-drop rule in `run`; selfcheck asserts PILOT_SEEDS and REPLACEMENT_SEEDS
   are disjoint literal int tuples in the block, and a planted non-learning cell drops its whole seed.
8. A4.7: `summarize` reports `E1_known_positive = (any off-target flip in the C-matched additive arm)`; at False, E1
   is marked "structural limit, not read" and gets no `fixed_n`. Per unit, per text max B/theta columns for the on
   and off sets.
9. A4.8: per-read assert plant answer == neutered answer (VOID on mismatch); `push_gate` = mean per-seed apical gap
   > 0 and the plant assert held, output "SHIP" or "REVERT off int3 (own gated commit); owner decides"; the word
   "null" never appears in the pilot output; the A2.B3 t-floor fields are labelled confirmatory-only.
10. A4.3: theta reported as "bound units" with "organic: NOT MEASURED" unless the birth probe read (b);
    `a_over_theta` kept; no graded-gain field; A1.N (iii) share == 0 sets "campaign does not run".
11. A4.3: a `--birth-probe` mode (or a separate file under the same code AGREE) implementing steps 1-5, run on WT
    and CTL.
