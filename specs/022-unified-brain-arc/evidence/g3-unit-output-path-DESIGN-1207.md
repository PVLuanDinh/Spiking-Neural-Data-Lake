# G3 unit-source row, part 2: the OUTPUT PATH of a grown unit + the judged FIXTURE (DESIGN r0, 2026-12-07, TEXT ONLY)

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
