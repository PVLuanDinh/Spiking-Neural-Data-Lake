
## Amendment A7 (2026-11-07 09:55 CST, builder-2; reviewer-4 #9202 GO + A4-Q1 ruling, reviewer-2 #9206/#9208; before any probe, pilot or campaign data)

Append-only; the 72,159 B above (sha256[:12] 8008ceb581f7) is an exact prefix. Where A7 conflicts with A6 or
anything above, A7 governs. Both reviewers accepted A5.2's STRICT form of the read-VOID rule (#9202 C3, #9206):
any VOID read cell means the pilot is VOID. That voids the whole pilot, so the paired mean cannot be selective.
reviewer-4 asked for one form in the text, not both. Nothing has run.

### A7.1 A6 is withdrawn
- A6.1 (seed-level replacement on a read-VOID) and A6.2 (pilot.py item 15) are WITHDRAWN. A5.2 governs as
  written: a cell whose fixed-id reads still disagree is VOID; any VOID means no push decision is read, and D10
  does not ship in ARC7 (A4.8).
- A4.5's seed replacement stays for learning-assert drops ONLY.

### A7.2 A4-Q1 ruled by reviewer-4 (#9202): ZERO-BORN return rows
- **Fixture.** Every return row is born at weight 0.0, the 437-replacement form (tests/test_g9_posed_actor.py:516-527),
  on both WT and CTL. It replaces pilot.py:190 `"weight": 0.2`.
- **Why (reviewer-4 #9202).** With rows born at 0.2, A > 0 before any teach, so the fixture constant alone could
  make the intact-minus-neutered gap non-zero and A4.8 could read SHIP with nothing learned. Under zero-born,
  every gap is a learned gap. The 437 test is its runtime known positive: one `_teach` episode from all-zero rows
  gives `max(weights) > 0` (:546).
- **The learning assert.** Under zero-born, `max(actor.port.weights) > 0` and "some weight != born" (A4.5, A5.3)
  are the same assert; both bind, and neither is vacuous.
- **C1, pre-teach known negative.** Before teach, for each (seed, problem, tree), the intact answer must EQUAL the
  neutered answer on every on-target text (A = 0, so the coupling cannot act yet).
  - A mismatch VOIDs the pilot: the arms differ by something other than learned apical weight.
  - Selfcheck red: a planted non-zero born row shows the mismatch firing.

### A7.3 C2: the A5.1 equality bar (supersedes A5.1's "exact float64 equality")
- **One bar, stated now.** For each unit j on one tree, let v_j(x) = max_t B_j(t)/theta_j over the texts x in the
  set being compared. The relative spread is s_j = (max_x v_j - min_x v_j) / max_x |v_j|, with s_j = 0 when every
  v_j is 0. The columns are **all-equal** when s_j < 1e-9 for every unit.
- **Same bar on the known positive.** KP-a vs KP-b must give s_j >= 1e-9 on at least one unit, else the probe is
  blind and VOID.
- **Why.** Exact `==` would let a summation-order difference of about 1e-17 count as "columns differ", the
  direction that runs the pilot on a fixture carrying no text evidence (reviewer-4 #9202 C2).
- **Recorded per tree:** each unit's s_j over the on+off set, and the KP-a/KP-b s_j.

### A7.4 KP-b refusal (reviewer-2 #9208 note b)
If the B1 construction (or any probe assert) refuses the 3-word KP-b text, the probe is VOID. KP-b is never
substituted. A new KP needs a new amendment.

### A7.5 pilot.py changes owed (replaces A6.2; adds to A4 items 1-11 and A5 items 12-14)
15. A7.2: return rows born at 0.0 on both trees (pilot.py:190); the learning assert as above; the C1 pre-teach
    intact == neutered check, VOID on mismatch; selfcheck red: a planted 0.2 born row.
16. A7.3: the probe's all-equal bar is s_j < 1e-9 for every unit, and the known positive must clear it; per-tree
    s_j table in the output; selfcheck red: a constant-plus-1e-15 jitter column counts as all-equal.

### A7.6 Order (A5.5, updated)
1. builder-2 appends A7.
2. reviewer-4 re-checks A7's prefix and gives GO on the post-A7 sha; reviewer-2 gives AGREE on the same sha.
3. pilot.py gets a new sha (items 1-14, 15-16).
4. reviewer-4 gives code AGREE; reviewer-2 gives the enforcer read.
5. The selfcheck runs, with its reds shown firing.
6. A5.5 steps 7-9 follow: the probe, then the census and birth probe, then the pilot.
