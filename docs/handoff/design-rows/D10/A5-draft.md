
## Amendment A5 (2026-11-07 09:48 CST, builder-2; D-407; before any probe, pilot or campaign data)

Append-only; the 63,261 B above (sha256[:12] 5110b129362a) is an exact prefix. Where A5 conflicts with A4 or
anything above, A5 governs. Ruling read verbatim: `lanes\DELEGATED-DECISIONS-1028.md` D-407 (09:39:47 CST,
#9142). D-407 is itself under enforcer review (#9143); if reviewer-2 challenges it, a later amendment governs, and
nothing below runs before that review settles. No code edited, nothing run, no D10 probe or pilot data exists.
pilot.py stays adaa81fc123b.

### A5.1 Pre-pilot fixture probe (answers A4-Q2; supersedes the "measured inside the pilot" clause of A4.7)
- **Why before the pilot.** Uniform `w_in = (0.1,)*52` (pilot.py:165) is a property of the fixture, not an outcome.
  So it is measured before any arm is evaluated, and the pilot depends on the result.
- **What runs.** One process per tree (WT b2-d10-1106 and CTL 2f5a9c22). Each runs in a throwaway NORD_HOME as a
  LIGHTRUN, with HEAVY-RUN.lock checked before every python call (D-403 item 4).
  - It builds the pilot's own fixture (the same `GrownUnit` literal and the same bind path) at born weights, before
    any teach.
  - It records, for each grown unit j and each text, `max_t B_j(t) / theta_j`, where B_j is the unit's basal
    (feed-forward) drive.
  - The texts read are every `im.TEXTS` entry and every `OFF_TARGET_TEXTS` entry (A4.1).
- **What it never reads.** No arm, no neutering, no plant, no teach, no brain answer, no label. It reads no outcome.
  Under D-239 it is a fixture measurement before data, and it is disclosed in the D10 record.
- **Known positive first.** Two hand-made texts are built inside the probe, never taken from `im.TEXTS` or
  `OFF_TARGET_TEXTS`:
  - KP-a: a 4-word text built by the B1 construction;
  - KP-b: the same words with one word dropped, so the rank multiset differs.
  - If KP-a and KP-b give an equal column for every unit, the probe is blind. Its reading is then VOID, and the
    pilot does not run until the probe is fixed under a new code AGREE.
- **Equality test.** Two columns are equal when every unit's value is equal as float64 (exact equality, `==`, no
  tolerance), compared within the same tree only.
- **Disposition (D-407, fixed now):**
  - **All on- and off-target columns equal on a tree:** the fixture cannot carry text-specific evidence, and
    section 0's selectivity cannot act through B.
    - The pilot does NOT run on this fixture.
    - The fix (a text-specific `w_in`, e.g. from the canonical adapter's `column_source`) comes as a new amendment
      written before any pilot data. That amendment discloses the probe result and is not pilot-informed, because
      no pilot data exists.
  - **The columns differ:** the pilot runs as A4 states, and the probe's table (unit x text, both trees) goes into
    the D10 record. If one tree is all-equal and the other is not, that counts as all-equal: the pilot compares the
    two trees on one fixture (A5.3), so it does not run.
- **Selfcheck reds (shown firing before the probe runs):**
  - a planted probe that returns a constant column VOIDs on the known positive;
  - a planted text from `im.TEXTS` used as KP-b is refused (KP texts must be disjoint from both lists).

### A5.2 Paired event_id per read; read agreement (answers A4-Q3; supersedes A4.2's "Disposition: not ruled")
- **Defect as written.** pilot.py:286 increments one counter `k` across states, arms and splits, and :246 passes
  `event_id=f"d10-pilot-eval-{k}"`. So intact, neutered and plant never share an event_id on the same read, and the
  arms differ in event_id as well as coupling.
- **Pairing rule.** The event_id is a function of (seed, problem, split, text index, read index i) only, for
  example `f"d10-pilot-eval-{seed}-{pid}-{split}-{t}-{i}"`. It is identical in every arm, both states and both
  trees.
- **Agreement record.** For every (seed, problem, tree, state, arm, split, text), the pilot records whether the
  PASSES (= 4) reads give the same brain answer.
- **Control pass.** It runs only on cells that disagree, re-reading the cell 4 times with one fixed event_id
  `"d10-pilot-eval-fixed"`.
  - **Fixed-id reads agree:** the spread is by construction (event_id enters the answer). It is reported as such,
    and E2's per-cell rate keeps all 4 registered reads.
  - **Fixed-id reads still disagree:** the read is not a function of (state, text, event_id). That cell's E2 is
    VOID until the source is found, and the cell is reported. A VOID cell counts as a VOID under A4.8 ("any VOID
    means no push decision is read").
- **Selfcheck red:** a planted reader whose answer depends on a hidden counter disagrees under the fixed id, and
  the cell VOIDs.

### A5.3 A4-Q1 stays with reviewer-4; the bound is fixed now
- The return-row fixture for the learning assert is reviewer-4's choice: zero-born, or 0.2 with the delta assert.
- Whichever fixture is chosen:
  - the delta assert ("some weight != born" after teach, A4.5) binds on it;
  - the same fixture is used on both trees.
- The choice is written into this PREREG as an amendment before any pilot data. A board post alone does not count
  (D-239).

### A5.4 pilot.py changes owed (appended to A4's list; pilot.py stays adaa81fc123b until A4+A5 are agreed)
12. A5.1: a `--fixture-probe` mode (or a separate file under the same code AGREE) with the known positive KP-a/KP-b,
    the per-unit per-text `max_t B_j(t)/theta_j` table for `im.TEXTS` + `OFF_TARGET_TEXTS` on both trees, exact
    float64 equality, and the all-equal disposition printed. Selfcheck reds: constant-column plant; KP-overlap plant.
13. A5.2: the event_id is computed from (seed, pid, split, text index, read index), replacing the global `k` at
    :246/:286.
14. A5.2: the per-cell read-agreement record, plus the fixed-id control pass on disagreeing cells, with the two
    dispositions. Selfcheck red: hidden-counter reader.
- A4 item 6's first sentence ("record whether the PASSES reads ... agree") is now carried out by items 13-14.

### A5.5 Order after A5 (supersedes A4.9)
1. builder-2 appends A5.
2. On the A5 sha: reviewer-4 GO, and reviewer-2 AGREE (on A5 and on D-407, #9143).
3. reviewer-4's A4-Q1 choice is appended as an amendment.
4. pilot.py gets a new sha (A4 items 1-11 + A5 items 12-14).
5. reviewer-4 gives code AGREE on that sha.
6. The selfcheck runs, with its reds shown firing.
7. The fixture probe (A5.1) runs. All-equal: STOP, and a new amendment follows. Columns differ: continue.
8. The census re-run (A4.5) and the birth probe (A4.3), with reviewer-4's acceptance.
9. The pilot runs as a LIGHTRUN.
