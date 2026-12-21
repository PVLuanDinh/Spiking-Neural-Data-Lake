# One-grower T6c, the pieces that do not wait on the taught retention read: design (r0, 2026-12-21)

Status: DESIGN r1 (r0 + the builder's own self-review in both lenses, section 7) for reviewers A (claim
integrity, never-forget / P4b first) and B (code as built). Base: d4829a963 (PR 102 head, contains main
b4480db3), branch b-t6c. Source of truth: one-grower-t6-fold-1205.md sections 8-15 and 19; BATTERY-OWED-PR23.md
rows of 2026-12-05; docs/handoff/GROWN-CASCADE-BATTERY-OWED.md (the SILENCING_SITES rows). Out of scope and
untouched: lifting `Grower._refuse_live_home` (the owner's yes and the retention read), the live home, piece C
(the code move, owner's machine), any seeded run. **No independent lens ran**: this session has no tool to
spawn a reviewer, so lens A and lens B on this design and on the build are OWED to the owner (section 7 is the
builder's own pass, not a review).

## 0. What is already built (read from the code at d4829a963), so it is not built again

- Piece A (fold record section 13-15): taught guard 2 after the learner's admit (`Grower._guard_taught`
  through `GrowthLoop(after_admit=)`) and its restart form at every pose (`_taught_mismatch`); the one count
  (`Grower.counts()`); the durable refusal (`taught_closed`).
- Piece B commit 1 (c03095d1c): `Brain.state()["taught_growth"]` = {`unposed_unsettled`, `closed`, `sleeps`}.
  `sleeps` is the engine's CURRENT sleep number, once, at the report level. No row carries its own age in
  sleeps, so the owed line of section 9 point 5 ("a sleep count or wall time goes beside" the row age) is
  not met: a reader sees a row age inflated by percept births and a sleep total, not how old the batch is.
- Piece B commit 2 + the retire guard (BATTERY-OWED-PR23 rows of 2026-12-05 ~16:20Z and 20:56Z-21:09Z): the
  journaled retire op, reachable only through `Brain.retire_posed_unit`.
- The taught analogue of percept's retention hook at commit: `Grower._guard_retention` (sections 18-35), on
  held poses. The Brain's binding call of it is the pending "taught retention read"; not touched here.

## 1. The map: each percept guard and its taught analogue

Percept guards as the T2/T3 record (one-grower-t2t3-admission-1205.md section 2) and `admit_percept` state them.

| # | Percept guard | Taught path at d4829a963 | This build |
|---|---|---|---|
| 0 | Ticket spent first; never reused | Minted by the CALLER's `admission` (`make_admission`), spent once at `grown_code.admit_rows` after the birth rows; the loop raises if unspent (or held, rule D). A refusal before the admit leaves it unspent but unreachable (local to `_grow`; `known_unit` then refuses its ids) | Mapped; no change (the order is the loop's write-ahead design) |
| 1a | One writer: the fit runs on a scratch instance (identity check against the live model) | No runtime check. Ruled at section 13 (A+B): "None is invented. The taught pre-install guard is the label gate plus G7's gate, as built in `make_admission`"; B's red `test_candidate_training_leaves_the_live_learner_byte_identical`. Static side exists: `GROWN_SEGMENTS["grown_code"]` names `admit_rows` as the one append point | The ruling's premise is made true on the grower's side by D1 (the grower runs the gate). No runtime digest check (Q1) |
| 1b | Adoption only after the earn-your-place prune (or a declared no-prune mode) | No per-unit prune: G3's law admits whole batches (2.7 composition); the held path judges a whole trial at its commit (zero loss), not per-unit utility | None applies: a prune is a learning-law choice of G3's plan, not a guard |
| 1c | The survivor mask describes the adopted rows | Built: the segment grew by exactly the batch, incumbents unchanged (`GrowthLoop._grow`, G7 finding 4; `_guard_taught` (b), (c)) | Mapped, built |
| 1d | No later prune retires a FINAL unit | Holds by construction: the grower's three taught retire sites retire only units born after the last commit (the batch under guard 2, the open trial, an unfinished trial). The Brain's retire op retires a committed posed unit, as an owner's judged op (rule Q), outside the grower | Mapped by construction; no runtime check (Q2) |
| 2 | Every active row is a journaled admitted row (adoption and restart) | Built (piece A) | Mapped, built |
| 3 | Write-ahead: births durable before the install | Built in `GrowthLoop._grow` (`record_units` before `learner.admit`); its move into grower.py is piece C | Mapped, built (loop body) |
| 4 | Candidate computation is counted (`candidates_drawn` must be an int, else refused) | The source's count is optional and is COERCED: `record_spend` writes `int(evals)` (4.5 -> 4, True -> 1, -1 kept) into an immortal spend row. A plain list means "evaluated nothing" (`random_source`, the RANDOM arm, truly evaluates none) | **D2**: a reported count must be a non-negative int |
| 5 | One named candidate-computation exemption (static) | Nothing to exempt: taught candidates are `GrownUnit` values; the taught segment grows only at `admit_rows` (`GROWN_SEGMENTS["grown_code"]`) | None applies |
| L | The label gate's percept path: the GROWER labels and calls `require_admissible` with its own resolver (`pid == PERCEPT_PROBLEM`) and `known_unit` over journal and ledger | The CALLER's `admission` calls the gate and mints the ticket the learner spends. `AdmissionTicket(records)` is constructible by anyone, so a caller's function that skips the gate (or gates under a looser resolver) is trusted by the grower | **D1**: the grower runs the gate itself on every taught batch and mints the ticket |
| R | Retention hook at commit (`engine.retention_probe`) | `_guard_retention` (held poses: arm path; posed path through the door's bracket) | Mapped, built; the Brain's binding call is the pending retention read |

## 2. Piece 1 decisions

**D1. The label gate's percept path for taught admissions.** In `pose_arm`'s admission wrapper (the one
wrapper every taught admission already passes, built at T6b/T6c A), after the caller's `admission` returns
`(labels, ticket)`, the grower calls `require_admissible(labels, resolve_problem=lambda pid: pid ==
problem_id, known_unit=ledger.known_unit)` itself and returns `(labels, its own ticket)`; the caller's ticket
is dropped unspent. Effects: (a) the grower's resolver is the posed id, whatever the caller passed (as percept's
is `PERCEPT_PROBLEM`); (b) the ticket the learner spends is minted by the grower over the labels it gated, so
a forged or ungated ticket from a caller's function never reaches `admit_rows`; (c) a refusal is the gate's
`UnitLabelRefused` (a ValueError) inside the loop's existing `try`, so the batch's search is paid and no birth
row is written, as for any refused batch today. For every src caller (`make_admission`, labels for the posed
id) the labels and the ticket's records are the same objects' values, so every row is byte-identical (the T6b
baseline red `test_run_arm_through_the_grower_writes_the_rows_a_bare_loop_writes` must still pass). Cost: one
more duplicate scan of the ledger's births per unit per batch (`known_unit` walks them; on the owed index list).

**D2. Guard 4's taught form.** `pose_arm` wraps the caller's source once: when the source returns a tuple, its
second member (the evaluation count) must be an int >= 0 and not a bool, else `TaughtRefused("guard 4: ...")`
before any birth or spend row (nothing is paid: there is no count to pay with). A plain list stays legal and
means zero evaluations (the RANDOM arm). Every src source already returns an int (`targeted_source`,
`silent_source`, the adapters' `grown_source`), so no row changes. r1: this is STRICTER than percept's guard 4
(`isinstance(candidates_drawn, int)` admits a bool and a negative); the taught count is summed into
`Grower.counts()`, so a negative would lower the one count. Percept's check is not touched (disclosed). Found
while writing the red: today a `None` count writes the batch's birth rows and then raises a TypeError at the
spend row, leaving an unsettled batch (that problem's growth refuses until the reconciler); D2 refuses it
before any row.

## 3. Piece 2 decision

**D3. A sleep age beside the row age, read-only.** On a grower WITH a percept engine (the Brain's), each
`unposed_unsettled()` row gains `sleep_marks_since_birth` (r1 name: it counts marks, not sleeps): the number
of `percept_sleep` rows (`neurogenesis_engine.SLEEP_MARK_KIND`, one per sleep begun with a ledger bound,
written before the sleep number advances; grower-restart-state-DESIGN-1211.md section 9.1) after the problem's
last birth row. Percept births raise `rows_since_birth`, never `sleep_marks_since_birth`. It is a LOWER BOUND,
stated in the docstring: a process whose growth is refused writes no mark, and homes older than the 1211 build
have no marks for older sleeps. r1 (Q7 folded by the builder): None when the lake holds no `percept_sleep` row
at all (no sleep is known; never 0). A ledger-only grower (no percept engine, no sleeps) gets no field; its
rows are unchanged. The Brain's report
carries the field through `unposed_unsettled()`; in brain.py only the comment on the `taught_growth` key
changes. **No wall time:** no ledger row and no lake frame carries a clock, and adding one changes immortal row
content (not read-only).

## 4. Piece 3: the closed-mask rule at the retire sites

**Where G6's work is.** The four commits (70ddf3706, 5cb315a36, 687fed4f7, 8cc021fb7) are on
origin/claude/project-thread-jfwspi only: not on origin/main, not in this base (they need
`instruments/g6_mask_binding.py`, added at a51673a7c on that lineage). On that branch every
`grown_cascade.SILENCING_SITES` row is True except `"growth/grower.py::taught trial unit_retire"` ("retires an
UNCOMMITTED trial batch; safe only if no trial unit is ever in the `kept` set or read by a unit outside its
trial; the T6c owner flips this with that red"). Nothing of G6's is needed to build this row; no merge.

**What the rule means at a retire.** Signed rule (GROWN-CASCADE-DESIGN-1205 section 7): a unit goes off only
with all of its active descendants. A retire REMOVES the unit from the carrier (it is not kept silenced), so
any unit left in the carrier that links to it, active or not, would leave a dangling link (the carrier's own
`check_snapshot` refuses an unknown source for every reader). The retire form is therefore: no unit left in the
carrier may link to a retired unit (leaf first).

**D4. The grower's taught retire rows (the open row).** One helper reads the learner's segment as it stands
when the retire rows would be written and names every unit outside the retired set that links to one inside
it. At each of the three sites that write taught `unit_retire` rows:
- guard 2's rollback (`_guard_taught` after `_install(before)`): an open set means the rows cannot say the
  batch is cleanly out: the refusal row says `rolled_back: false` (no retire row) and names the rule: VOID,
  the whole grower closes (the existing fail-closed for a learner that disagrees with the rows). r1: read only
  where the learner restored; a learner with no `_install` already writes `rolled_back: false`;
- a refused trial (`_guard_retention` after `trial_discard()`): the committed learner holds a reader of a trial
  unit, which the fork cannot produce: VOID through `_refuse_taught(..., False, "taught trial retire")`, before
  the trial row and any retire row;
- an unfinished trial at the next pose (`_finish_trials`): refused with no row written, like its existing
  "learner holds units of the trial" refusal.
Today every such set is closed by construction (a link names an EARLIER, admitted, active unit of the same
segment, `check_links`; links are immutable birth fields compared by guard 2; every unit born after a retired
unit and before its retire is in the same retired set), and no linked unit can reach the loop (`check_wiring`:
open sites, empty `MEASURED_PLACEMENT_SOURCES`, no `kept` caller). The check makes the rule enforced at the site
instead of argued. The row flips to True in the same commit, with the reds named in its comment.
**The `kept` clause** of the row's text is subsumed, not built: a trial unit in `kept` could be read only by a
later unit of its own trial, which the same retire takes out (a link to it from outside the trial is refused at
admission as an unknown source once the trial is discarded). Q4.

**D5. The Brain's retire op: an unlisted silencing site.** `retire_posed_unit` (the one transaction; posed
carriers hold linked units through `units_from_rows`) is not in `SILENCING_SITES`. Today a retire of a unit that
another kept unit links to fails only by accident: the restaged carrier refuses the dangling link, on the
shared path as "retire cannot be staged" (with a `retire_refused` row) and on the one-actor path as a bare
`PosedRefused` out of `actor.retired` (in the transaction for a solved owner, in the door before the append
for an unsolved one; observed on a private brain: "linked unit rows: unit 2: link source 0 is unknown") with
NO `retire_refused` row (against the retire guard's fold (2): "every refusal past the unit lookup writes a
retire_refused row"). Build: right after the shared-segment check and before the chat leg, a named refusal with
its row when any unit kept in the carrier (the actor's units, or the shared population's) links to the unit:
fixed reason "closed-mask rule: units link to it; retire them first (leaf first)" and a `readers` field (the
style of the other refusals: a fixed reason, values in fields). r1: a unit's links are read with a default of
none, because a test stub (tests/test_g3_generated_growth_admission.py `_actor`) carries units without the
field; every real carrier's units are `GrownUnit`s built by `units_from_rows` (Q8). New row
`"engine/brain.py::retire_posed_unit": True` with its red, which binds a real linked population through the
posed fixture (`_bind(population=...)`), no planted state.

**Merge consequences, disclosed (for the thread owner).** (1) My SILENCING_SITES edit and G6's conflict
textually (same dict): keep both. (2) After both land every row is True, so
`tests/test_grown_cascade.py::test_no_linked_admission_until_every_silencing_site_enforces` (asserts
`not all(...)`, "today: three owners have not enforced it") fails at that merge by construction; it must be
re-worded there with A+B (linked admission stays refused by the empty measured-placement set and the `kept`
reader). In this base three rows stay False and it passes unchanged. (3) jfwspi's
`sleep_pruner_census.PIN_BLOBS` pins grown_cascade.py's blob: re-pinned at that merge (A+B).

## 5. Reds (intents, committed before the build)

New file tests/test_one_grower_t6c_unbuilt.py, xfail(strict) where the build is needed:
1. D1: a caller admission that mints its own ticket over labels the gate refuses (a layer outside the
   cortical set) is refused by the grower before any birth row, the search paid; the grower's resolver
   refuses a label for another problem even when the caller's resolver accepts every id; the learner spends
   the grower's ticket.
2. D2: counts 4.5, True, -1 and None are each refused with no birth and no spend row; a plain list and
   `(units, 0)` pass.
3. D3: on a grower with a percept engine double over a throwaway ledger, `sleep_marks_since_birth` counts the
   `percept_sleep` rows after the last birth; a percept birth row raises `rows_since_birth` and not the sleep
   age; the Brain's `_taught_growth_state` carries it; a ledger-only grower's rows stay as they are.
4. D4: each of the three sites with a planted reader of a retired unit (a scripted learner) refuses as above,
   with no retire row; a healthy run writes the same rows as before.
5. D5: on a private Brain (the retire guard's two-actor fixture), a planted reader of unit N makes
   `retire_posed_unit(N)` write one `retire_refused` row naming the rule and append nothing; unplanted, the
   same retire goes through.
6. The two SILENCING_SITES rows are True; the T6c row's comment names its reds.

## 6. Questions for reviewers A and B

1. (A) Guard 1a: keep section 13's ruling ("none invented", B's red) with D1 making its premise the grower's
   own call, or promote B's red to a runtime check (learner digest before and after each source draw;
   two digests per batch; a read with a cache side effect would refuse G3's registered runner)? Recommended:
   keep the ruling.
2. (A) Guard 1d: by construction only, or a runtime refusal at the three sites of any retired unit named in a
   `taught_commit` row? Recommended: by construction (D4's check already pins what each site retires).
3. (B) D1 drops the caller's ticket unspent. Acceptable, or must the grower refuse when the caller's ticket
   does not equal the gated records (a forged ticket then raises instead of being replaced)?
4. (A) Is the row's `kept` clause rightly read as subsumed by D4's check, or must the grower also filter open-
   trial units out of a caller's `kept()`?
5. (B) D4's VOID outcomes at the first two sites (an open set there means the learner disagrees with what the
   rows would say), or a raise with no row (the crash rule then refuses the next pose)?
6. (A) D5 refuses any reader (active or not) because a retire removes the unit; the silence sites refuse
   active readers only. Agreed?
7. (A) D3: is a lower-bound sleep age (marks only) honest enough beside the row age, or should the field be
   None where the ledger holds no `percept_sleep` row at all? (r1: built as None there; A to confirm.)
8. (B) D5 reads a unit's links with a default of none (for a test stub); acceptable, or should the stub gain
   `pre=()` and the check read the field strictly?

## 7. The builder's own pass in both lenses (r1; NOT an independent review)

- A (claim integrity): no claim of retention, solvability or measurement is made or changed; no seed is read;
  `BETA` and `POSED_PATH_CHECK` stay None; the live home is untouched and `_refuse_live_home` stays (D1 and D2
  are the "guard routing" its docstring names; lifting it still needs the owner's yes and the retention read).
  Every refusal added is fail-closed and writes either no row or a row that says what is true (D4 never writes a
  retire row while a reader is held; D5 writes the row fold (2) owes). The sleep age is labelled a lower bound
  and is None when unknown. Flipping the taught retire row is backed by a runtime check at each of its sites,
  not by the by-construction argument alone.
- B (code as built): D1 keeps the caller's labels and only re-mints the ticket over them, so every src row is
  byte-identical (the T6b baseline red); the posed adapter's ticket rule D holds the ticket the loop received,
  which is now the grower's. D2 wraps the source once in `pose_arm`, so a source raising or returning a plain
  list behaves as before. D3 adds one pass over the rows on a grower with an engine only. D4 adds one helper
  and three call sites; D5 one check. The reds were run before the build: each fails for its own reason
  (recorded in the reds commit message).
