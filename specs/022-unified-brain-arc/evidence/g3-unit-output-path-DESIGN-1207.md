# G3 unit-source row, part 2: the OUTPUT PATH of a grown unit + the judged FIXTURE (DESIGN r1, 2026-12-07, TEXT ONLY)

**Status:** draft r0 for A+B via the coordinator. Nothing built or run, no seed claimed. Branch
`claude/project-thread-9fzoz5` (PR 58). Follows the Step 0 STOP (unit-source-step0/README.md, 912c0ea2) and A+B's
09:19Z union. Part 1 (g3-unit-source-row-DESIGN-1207.md r1) stays in force for the INPUT side.

## 1. Settled first (A): the zero feed is the fixture's, the missing producer is src's

- In the (a) fixture, the zero is chosen by the test: `_bind` defaults to `feed=0.0` (tests/test_g9_posed_actor.py,
  `"w_feed": [[float(feed) * u.sign if feed else 0.0 ...]]`), and the forced admit appends `[row + [0.0] ...]`
  (tests/alpha_retention_port.py `_admit`).
- src has **no producer of a grown unit's feed column**. `CanonicalGrowthAdapter.bind_engine` says "No schedule or
  projection is generated here" (growth_loop.py) and requires caller-supplied `projections`, which the admit
  reads per ordinal (`G9_PROJECTION_REQUIRED`). Every test caller supplies `[0.0] * 256`. The population keeps ONE
  feed (`posed_problem._with_units` appends the admitting actor's column to `population.feed`), so whatever column
  a caller supplies reaches every actor's read.
- So: the earlier results get the label "grown units had zero feed (fixture)" (dated notes at 6fd81fb3), and
  **the missing feed rule is an engine-level gap**. It goes to Luan via the coordinator, and this row is the
  core fix for it.

## 2. The xor finding, recorded plainly (A+B)

ii.xor and ii.twin hold the same 4 texts, two of them with opposite labels. With one shared feed (F5) and the
door's exact held_out.v1, any unit that fires on those texts moves a solved problem's read or is refused at
silence. So **growth cannot teach a relabel of texts that a solved problem holds.** This follows directly from
P4b as built (never-forget by text silence over a shared output path). It is not a failure of the source. It
needs context (the cue/context rows) or owner scope (section 3, a2). It goes to Luan with the cue/context rows.

## 3. Output path: two forms (A asks for both, with a recommendation)

| | a1 SHARED pool lines (today's F5) | a2 OWNER-SCOPED |
|---|---|---|
| what a unit's column feeds | every actor's read (one population feed) | only the reads of actors in `scope(u)`; `scope(u) = {owner}` at birth |
| silence / held_out | global: every solved actor's texts, every admit (the door as built) | non-owners are unaffected by construction. Their silence and held_out checks stay as tripwires that must pass trivially (red) |
| xor / twin | conflict stands (section 2) | dissolves: a twin read never sees xor's units |
| reach filter (only lines a reader keys on) | must cover every reader's keyed lines | trivial: the owner reader's `reader.lines` only |
| cascade (PR 45, grown units reading grown units) | unchanged | an afferent from u counts only inside `scope(u)` |
| Luan's "pick the neuron sets" | every unit already drives every read, so selection is implicit and cannot be undone | selection = a judged **scope grant**: a reader adds u to its scope when its own certificate improves (S2's op). A solved reader's scope is frozen, so its read can never move (one-way, P4b). |
| scale (millions of units) | every read costs O(all units); every admit checks silence over all held texts | a read costs O(units in scope); an admit checks only the owner (plus the tripwires) |
| rules it changes | none | R-ALL-DRIVE (2d-i) and F5 become dated amendments to the multi-problem-port design; the door's step 2/3 for non-owners become tripwires |

**Recommendation: a2.** It is the only form where never-forget holds by construction rather than by refusal. It
makes "pick existing neurons, grow only if needed" an explicit, judged, one-way operation. And it is the only form
whose per-read cost does not grow with the whole brain. Its cost: a structural change to the shared population
(scope list per unit), and S2 must build the scope-grant op before any composition claim. Until then a2 units
help only their owner, and that is reported as such.

## 4. The column rule (B's pins)

1. **Target from the certificate, never from the label.** On a staged copy of the owner actor with the
   candidate driving (w_in from part 1's source):
   - for each line l the owner reader keys on (`reader.lines`), apply a probe column `f0 * e_l` and recompute the
     posed keys through the real feed;
   - take `d_l` = the change in the witness functional `y . A(keys)` (the certificate's own constraint rows,
     `capacity_certificate`'s cone build);
   - the column is `f0 * sign(d_l)` on the `L` lines with the largest `|d_l|`, and 0 elsewhere.
   A column wired from labels (for example "feed the GOAL lines") is the BYPASS arm and is refused (red).
2. **Inside the one source.** `grown_source` (the one call) returns the unit AND its column, computed in the
   same call from the same witness. There is no second mechanism and no learning of the column after birth. The
   column and the rule version are recorded on the birth row (`feed_column`, `feed_rule: "witness_lines_v1"`).
   That is a birth-row schema change (TAUGHT_BIRTH_FIELDS), Q3.
3. **SHAM** uses the same rule with a random line target: `L` lines drawn from the keyed lines by
   `crc32("sham-lines:" + stream_key)`, random signs from the same stream, the same `f0`, and part 1's SHAM input
   form. The door's step 3 (retention) judges every admit, SHAM included (red).
- `L = 8`, `f0 = 0.5`: **chosen, not derived**, fixed in the reds commit before any read. P0-2' (section 7)
  reports the judged lift at L in {4, 8, 16} beside, without choosing from it.

## 5. The bind unit (B, finding 5)

The bind unit is drawn before P has a certificate, so it cannot be gated. Recommendation: P binds with ONE
**silent seed unit** (w_in all 0, column all 0). It has provably no effect on any read, it passes silence
trivially, and every result names it as "ungated seed unit (silent)". The gate (part 1, 5.1) applies from the
first draw. Alternative: P binds with no units, if the port accepts that (it does not today). That would be a
port change.

## 6. The judged fixture (b), picked by a pre-written rule

**Candidate list, in this order** (registered on PR 23 at d61aea55; cap4r/cap4 ids are appended in their
generator's order only if the PR 28/PR 44 generator is merged into this branch before the pick):
`i.S1C0, i.S1C1, aii, U, U_S, ac1d, i.S0C1, i.S0C0`.

**Solved set:** as in the (a) fixture (ii.xor planted, ii.twin real, c1d as Q), so retention lines stay comparable.

**Rule:** the first candidate, in list order, for which all four hold. Each is read once on dev brain seed 0 and
recorded:
1. the in-code certificate (`diagnose_posed`, arm RSTDP_D, with the silent seed unit) reads CAPACITY_IN_CONE,
   CAPACITY_IN_BAND or CAPACITY_AT_RESOLUTION;
2. no text of its teach epoch equals, or has a rank code identical to, any held text of the solved set;
3. the bare reader fails it: its held read is not right on every item after 200 epochs (the (a) driver's cap);
4. part 1's P0-1 says EXISTS on every support item.
If no candidate passes, nothing is picked and the reading goes to A+B. The candidate list is not extended after
the read.

## 7. Step 0' (STOP point, before any rule code), in order

1. Apply the section 6 rule (record every candidate's four checks).
2. P0-1 on the picked P (part 1's tool).
3. P0-2': for the planted P0-1 detectors with **rule columns** (section 4) and with SHAM columns, both signs,
   under a2 (owner scope) and a1 (shared): judged lift (part 1, 13.1) and k\*.
4. P0-3: the k\* set through the shared-admit door on the (a) fixture (dev seed 0): silence + held_out.v1,
   under a1 and a2.
5. Report to A+B and stop.

## 8. Reds (written first)

1. R-SCOPE-DEFAULT: under a2, a new unit's column reaches only its owner's read; another actor's posed keys are
   byte-identical with and without it.
2. R-SCOPE-TRIPWIRE: under a2, the door's step 2/3 checks for non-owners run and pass; a planted scope leak
   (column applied to a non-owner) is refused.
3. R-SCOPE-FROZEN: a solved reader's scope cannot grow (scope grant refused while solved).
4. R-CASCADE-SCOPE: an afferent from u reaches a unit outside scope(u) as zero.
5. R-COLUMN-FROM-CERT: the column is a function of (staged keys, witness, L, f0) only. A planted label-wired
   column is refused as BYPASS.
6. R-COLUMN-ONE-SOURCE: `grown_source` returns (unit, column) from one call; no other src function writes a
   grown unit's feed column (static scan).
7. R-COLUMN-BIRTH-ROW: the birth row holds `feed_column` + `feed_rule`, and restore refuses a carrier whose
   column differs.
8. R-SHAM-COLUMN: SHAM's column uses the same L, f0 and sign law, with lines drawn by the keyed stream.
9. R-SEED-UNIT: the silent seed unit changes no key of any actor and is named in every result row.
10. R-FIXTURE-RULE: the pick function applies the four checks in list order and returns None when none passes.
11. R-NO-LABEL-LINES: no column line is chosen by reading a label neuron's index.

## 9. Not claimed

Not composition (that needs S2's scope grant), not the live brain (first live use = Luan's yes), and nothing at
2,048 lines.

## 10. Open questions for A+B

- Q1: a1 vs a2 (recommendation a2, section 3).
- Q2: the witness functional for the column (section 4, pin 1): `y . A(keys)` from the cone rows, or the
  re-certificate's margin per probe line (exact but 256 re-certificates per candidate)?
- Q3: the birth-row schema change (feed_column, feed_rule). Does G7/the ledger accept a new field, or does the
  column live in a separate immutable row keyed by unit id?
- Q4: silent seed unit (recommended) vs bind with no units (port change).
- Q5: the candidate list and its order (section 6). Is c1d as Q right for the solved set, given that the composite
  silence path differs?
- Q6: the engine-level gap (section 1). Does this row's column rule become THE src producer once confirmed, with
  the live use going to Luan?

## 11. r1: A+B union of 2026-12-07 09:24Z on r0 ffce994a (CONFIRM for r1). Where this section differs from sections 1-10, it governs.

### 11.1 Output path = a2 OWNER-SCOPED (both reviewers), with conditions

1. **Scope lives on the journal.** The birth row records `scope: [owner]`. Each later grant is its own journaled
   row behind a one-way door. Replay rebuilds every unit's scope exactly from birth + grant rows (red
   R-SCOPE-REPLAY). Nothing in a carrier can widen a scope.
2. **Non-owner tripwires stay.** The door's step 2 (silence) and step 3 (held items + held_out.v1) still run for
   every solved non-owner and must pass. They stay in code and are never deleted (R-SCOPE-TRIPWIRE).
3. **Grants (S2's design, not this row's).** A grant goes only to an UNSOLVED reader, judged by that reader's own
   certificate, and re-runs silence for that reader only. A solved reader's scope is frozen (R-SCOPE-FROZEN).
   This row builds no grant op. It only reserves the row kind and the refusal.
4. **Earlier results keep their a1 labels.** Dated amendments to R-ALL-DRIVE (2d-i) and F5 (shared feed) go into
   multi-problem-port-design-1205.md / its build record, naming the commit where a2 takes effect. Every earlier
   shared-population result is quoted with "a1 (shared feed), before <commit>".
5. **The cost, plainly:** under a2 a grown unit gives **no backward transfer to solved problems** (they can never
   read it). **Composition waits on S2's grant op**: until then a unit helps only the problem that grew it.

### 11.2 Fixture check 3 under the rule growth will use (MEDIUM, B)

"The bare reader fails at 200 epochs" is judged under the posed answer rule that growth will use: label_margin_v1
(PR 57) if it is landed on this branch at pick time, else RSTDP_D, and **never RSTDP_BRAIN**. At d61aea55 PR 57 is
not landed (`git grep label_margin_v1` in src: no hit), so the rule today is RSTDP_D. The pick record names the
rule and the commit.

### 11.3 Q2: the column target (answered)

- `y . A(keys)` is the **target choice only**, labelled "column by witness sensitivity (heuristic); L=8, f0=0.5
  chosen, not derived". The judged lift stays part 1's 13.1.
- y is taken **from the verdict that licensed the draw**: the bounded band multipliers when the licence is
  CAPACITY_IN_BAND (or CAPACITY_AT_RESOLUTION), the cone multipliers only when the licence is CAPACITY_IN_CONE.
  Never the knife-edge cone vertex alone.
- SHAM's random lines (section 4 pin 3) are the test of the heuristic.

### 11.4 Q3: birth-row field (answered)

`feed_column` + `feed_rule` are birth-row fields behind a one-way door. A build without the field refuses a lake
holding it (R-COLUMN-OLD-BUILD). Only if G7 cannot take the field: a separate immutable column row, written
FIRST in the same transaction, and replay refuses a birth whose column row is missing (R-COLUMN-ROW-MISSING).
Which branch applies is settled from G7's code at build time and recorded.

### 11.5 Q4: silent seed unit (answered)

The silent seed unit (w_in 0, column 0) is named in every result row. It is excluded from admitted counts, from
k\* and from over-growth (R-SEED-UNIT extended).

### 11.6 Q5: candidate list stands

c1d's silence is reported as "trivially held under a2" (it never reads P's units). The tripwire result is shown
beside it.

### 11.7 Q6: THE src producer (answered)

Once built and confirmed, this column rule is the only src producer of a grown unit's feed column.
`bind_engine`'s caller-supplied `projections` become test-only (red: a non-test caller passing projections is
refused). **Existing live grown units have zero columns. No migration happens without Luan.** That goes on the
first-restart ask, beside the legacy migration.

**Dated line 2026-12-15 (F5 lift, A+B route c; f5-feed-column-lift-DESIGN-1215.md):** the test-only clause
(`PROJECTIONS_TEST_ONLY`) is RETIRED. A non-zero caller table is now allowed on scratch, instrument and exam-copy
homes only when drawn by `join_law_ordinal.v1` and carrying its law block, recomputed at bind; the live home refuses
non-zero columns at bind, at the door and at boot (`FEED_COLUMN_LIVE`, `FEED_COLUMNS_LIVE_REFUSED`). The witness
column rule above is still unwired (route (a), its own design). Live grown units keep zero columns; the
first-restart sentence above stands. Red 15 is re-dated, not deleted (`test_r_projections_test_only`).

### 11.8 Reds added in r1

12. R-SCOPE-REPLAY (11.1.1). 13. R-GRANT-RESERVED: a grant row kind exists and every grant is refused until S2
builds it; a grant to a solved reader is refused by name. 14. R-COLUMN-OLD-BUILD / R-COLUMN-ROW-MISSING
(11.4, whichever branch applies). 15. R-PROJECTIONS-TEST-ONLY (11.7). 16. R-Y-FROM-LICENCE: the column's y is the
licensing verdict's multipliers (band when IN_BAND). 17. R-FIXTURE-RULE-ARM: pick check 3 refuses RSTDP_BRAIN and
records its rule.

### 11.9 Build order after r1 is confirmed

Reds (sections 8 + 11.8), then Step 0' (section 7, a2 only; a1 is reported beside only where cheap), STOP to A+B.
Then the src build.

## 12. Build record (r1 CONFIRMED FOR BUILD by A+B, 2026-12-07 09:25Z, at e962a18c)

Order: reds, then Step 0' (a STOP: results go to the coordinator for A+B), then src.
- (B) If label_margin_v1 (PR 57) lands before any growth run on the picked P, check 3 is re-run on that P under
  label_margin_v1. If P then solves on the bare reader, the pick is void and is redone by the same rule on the
  same list, and the redo is recorded.
- Live migration of zero-column units is on Luan's first-restart ask (coordinator, 09:25Z).
- (builder) The pick's checks 1 and 3 read P bound ALONE on dev brain seed 0 (fixture `_bind`, arm RSTDP_D, the
  silent seed unit as its only unit). Checks 2 and 4 read against the solved set's held texts. Every candidate's
  four checks are recorded, not only the first pass. The rows are crash-safe (one JSON line per candidate).

## 13. Step 0' step 1 reading (2026-12-07, STOP): PICK = None. See `unit-source-step0p/README.md`

No candidate passes c1. The in-code certificate reads 7 of 8 UNRESOLVED and i.S0C0 SEPARABLE_IN_CONE. Checks 2-4
pass for all 8. Step 0' steps 2-4 cannot run without a picked P. Asked A+B for (c), the in-code exact
certificate route, before the pick is re-run unchanged.

## 14. Layer 2 build record (A+B 2026-12-07 12:47Z: d_l agreed, "go build layer 2")

- d_l = L(y, c; probe keys) - L(y, c; base keys), L = sum_r y_r (delta_r + rows_r . c), y and c fixed from the
  licensing read (IN_BAND / AT_RESOLUTION: band multipliers and band primal; IN_CONE: cone multipliers and step-1
  primal). It sees the G column change and the delta change. Labelled heuristic, chosen, not derived; SHAM tests
  it; the judged lift still decides. Code: `growth_loop.witness_lagrangian`, `witness_sensitivity`,
  `licence_multipliers` (COLUMN_Y_UNAVAILABLE, fail closed), `witness_column` (THE src producer);
  `capacity_certificate.cone_system` (the cone build `_branch_k` certifies, as data) and `exact_cone_decide` now
  returns `cone_c` and `band_c`.
- Staging (builder's choice, disclosed): the probe unit is appended with a zero column on the owner actor; the key
  build reads the cold context `{unit_id: []}` for every unit (what `neutered=True` gives the held units; the
  staged unit has no return rows before admission). The actor is rolled back; the scale run checks its snapshot,
  pool fingerprint and population state are unchanged.
- Reds (written after the code in this commit, disclosed): A's three (G-only d != 0, delta-only d != 0, a
  two-line toy LP where d_l matches a finite-difference re-solve of the margin to first order and ranks the
  lines the same way), the fail-closed multiplier red, and A's dormancy red: until `scoped_afferents` is threaded,
  any scoped population with an attachment whose source is a grown unit id is refused (G9_SCOPED_CASCADE) at
  actor build and in the shared-admit judge. On this build every attachment source is a label string, so the
  refusal is a tripwire for when the PR 45 cascade lands here.
- SCALE LINE (dev seed 0, i.S1C0, RSTDP_D check-3 bind, a probe unit that fires on all items, kind
  CAPACITY_IN_BAND; `tests/unit_source_column_time.py`, `unit-source-column-time/i.S1C0-probe.json`): 14.3 s per
  candidate at 256 lines (one base exact read + 256 key rebuilds), 140 of 256 d_l nonzero, column = 8 lines.
  Worst case per checkpoint per arm is 4|S| draws x 14.3 s (|S| = 4 gives about 4 minutes; a GROWTH or SHAM
  run of 16 checkpoints is then at most about an hour). It binds on wall time only, not on correctness. It grows
  with lines x key cost; 2,048 lines is not measured (expected about 8x per candidate).
- (A's condition, 2026-12-07 12:59Z: reds written after the code must be shown to bite.) New red
  `test_r_witness_column_restores_actor` (snapshot with addresses masked, pool fingerprint, population state and
  port object unchanged after the producer). Mutants, one line each (`tests/unit_source_layer2_mutants.py`,
  `unit-source-column-time/layer2-mutants.jsonl`): drop the G term -> the G-only red fails; drop the delta term ->
  the delta-only red fails; flip the sign of y -> the finite-difference red fails; skip rollback -> the
  actor-restore red fails. 4 of 4 bite; every unmutated red passes. 23 layer reds in the file pass.
