# G10 row 3 (distance half): criteria r2 (Dec 6), CONFIRMED FOR BUILD by A+B; written before anything is run

r1 folds the reviewers' first reads of r0 (Dec 6 00:27Z, no ruling yet): FULL is the judged baseline with J
beside it (both); the unit form is stated and argued below (A: activity check at admission; B: the staged P-R2
per-item budget, and the Stage 0 gate addressed directly); B's pins (k = 9 from code, sham outputs at 0, J+O
report-only, at least 4 below FULL and the sham, 21 of 24, 0 lost). The form Z read is signed (result PR
28 b84e6ba8: the row 2 line closes, no candidate; a consolidation step used as a commit is a P8 harm). r1 also
folds the coordinator's union of the reviewers' conditions after that read (Dec 6 00:32Z, items 2 and 4). Fixture-side only; fills no rung; nothing
reaches the live chat learner or the live brain (Luan's own yes). The units are "extra units" admitted by the
instrument: never named growth (amendment 5's ruling).

## What it asks

On a slowed sitting, does adding usable capacity shorten the distance half: the distance from where the free
lines start to the nearest separating setting, and with it the cost? The step look found that distance
2.2-15.3x fresh's on every slowed sitting; the cumulative read found the joint arm J (E/I trim and
consolidation off for the sitting) still 1.7-6x fresh.

Background, unexplained: in form Z the two halves of row 2 interacted on problems 13-16. Together (row 2) they
cost 50 and 49 there, against 41/35 for the E/I reset alone and 34/36 for the deferral alone (two fixture
seeds). Row 3 does not explain this interaction and claims nothing about it.

## Sittings and arms

The 24 screen sittings (fixture seeds 7 / world 0 and 8900 / world 1, positions 1-12 of stream B under
`combined`), as in the step look and the cumulative read. Each arm starts from the same carried state
(rebuilt stream, changes in place):

- FULL (judged baseline): the sitting under `combined` as it is.
- J (reported beside): the cumulative read's `ei+cons.off` arm. Not an adopted learner, and it does not carry
  over a stream (row 2's signed finding), so it is never the judged baseline.
- J+X (judged): J plus one batch of k = 9 extra units (`column_batch.batch_size`, read from code; one value)
  admitted for the sitting's problem before it starts, outputs learning, under the protection below.
- J+S (sham): the same admitted units with every output weight held at 0.
- J+O (report only, A's view, an ORACLE, never a candidate): J with the free lines moved at sitting start
  halfway (0.5) along the straight line to the step look's nearest witness W2.

## Unit form proposed: the staged P-R2 per-item budget with the activity check (B's form), and why

Proposed: the protection already decided for Part 2(b) Stage 1 (g10-part2b-growth-design-DRAFT-2026-12-05.md
section 2, conditions a-h unchanged): a unit may fire on held texts; each held item has a slack (its
learning-off margin minus the save margin, 1e-9 x output scale); an admission takes at most half of what
remains on each held item it fires on; a two-sided clip on the unit's outputs at every later deposit enforces
it; the frozen-drive red first. Activity check at admission (owed line 1, A's form too): a unit counts only if
it spikes on at least one of the problem's teach texts; refusals counted by rule (inactive on target; zero
slack).

Why not input silence (r0's form): on reused words the silence rule leaves units refused or inert. The
extra-units look admitted 1-3 of 9 per seed under it, and one unit fired, on 2 of 4 texts. Row 3 under silence
would almost surely read COULD NOT ADD USABLE UNITS. That would answer a question about admission, not about
the distance half. The run still reports how many of the admitted units would have passed the silence rule (a
count, deciding nothing).

The Stage 0 gate, directly: 2(b)'s Stage 0 opens Stage 1 only on a Farkas-proven NOT SEPARABLE UNDER
PROTECTION on 21 of 24. The protected certificate read SEPARABLE UNDER PROTECTION 24/24 (PR 28 054f838, signed:
"existence, not reachability"; "growth is not what this cost calls for"). So Stage 0's gate is NOT met, and
Stage 1 as a growth design on stream B stays closed; this row does not open it. Stage 0's own text sends a
SEPARABLE outcome to "a learning-side row or a 'grow when slow' row". Row 3 is that second row. It borrows
Stage 1's decided protection mechanism for a different and narrower claim: the distance half on one sitting,
not capacity. The certificate speaks to existence; the distance half is about reachability, which it cannot
see. This reading needs both reviewers' explicit yes: that borrowing the P-R2 mechanism is not opening Stage 1.
If they say it is, row 3 falls back to r0's silence form and the expected COULD NOT ADD is recorded as such.

Planted positive control first (owed line 3, before the judged read, on the same fixture seeds): PC-1, a
hand-built unit firing on exactly the sitting's items answered wrong at J's start, with its outputs PLANTED at
the smallest value that corrects them inside the slack. Cost must fall below J on at least 21 of 24, or row 3
is REFUSED as blind. PC-2, the same unit learning its outputs from 0, is reported.

## Retention (never-forget bar, P4b)

- Ordering rule (item 2 of the union): P-R2's slack and every held reference value are set from held margins
  and answers read at the solve event itself, before any commit, admission or other post-solve step. The
  instrument's `at_solve` hook (PR 44 78b6ea57) does this. Answers at solve are compared with answers after
  every post-solve step, and any change is a loss.

- 0 earlier solved items lost (answers), at the end and at the worst epoch of every sitting, in J+X and J+S.
- Held margins under P-R2 are not bit-identical. Each must stay at or above its save margin, and each unit's
  spend is reported against its bound (conditions f, g). The claim wording is fixed: "held answers kept, held
  outputs bounded, not bit-identical".
- Any loss reads HARMS RETENTION (P8 harm). A drift in graded outputs on held items is disclosed, not hidden.

## Readings (written before data)

- Per sitting: the cost of each arm (presentations; a capped sitting counts as 320); the W2 distance at sitting
  start over the free lines (J+X includes the active units' output lines, by the step look's same unit L-inf);
  the ACTIVE count; the silence-pass count; slack spent per unit against its bound.
- READABLE sitting: J+X has at least one ACTIVE unit.
- SHORTENS THE DISTANCE HALF (one sitting at a time): on at least 21 of the 24 sittings, cost(J+X) is at least
  4 presentations (one pass) below both cost(FULL) and cost(J+S), with 0 earlier items lost. Unreadable sittings
  count as not shortened.
- COULD NOT ADD USABLE UNITS: fewer than 21 sittings READABLE (a finding for the rung's design, not a null).
- NO SHORTENING SHOWN: readable, retention met, the bar not met.
- HARMS RETENTION: any earlier solved item lost in J+X or J+S on any sitting.
- CHECK FAILED (REFUSED): FULL or J does not reproduce the cumulative read's costs on these sittings; the sham's
  outputs move; the frozen-drive red fails; PC-1 fails (blind).
- J and J+O are reported beside every label and decide none. The J+X minus J gap is reported, so a gain owed to
  J alone (the step half) can be told from the units' share.

## Stream check (required; "per-sitting gains did not compose", row 2's signed finding)

A one-sitting effect may not be stated alone. If SHORTENS THE DISTANCE HALF is met, the same units under the
same protection are then admitted at each problem of amendment 4's stream B (problems 0-16, fixture seeds 7 /
world 0 and 8900 / world 1). The learner is the one as built (FULL+X: no part switched off, because J does not
carry over a stream). It is read against FULL with form Z's pin: mean cost over problems 1-16 at least 4 below
FULL's on both seeds, 0 earlier items lost, and the retention bar above on every sitting. The row's label is
then reported as the pair: one-sitting label plus stream label (HOLDS OVER THE STREAM / DOES NOT COMPOSE /
HARMS RETENTION). Only HOLDS OVER THE STREAM lets the row be put to A+B as a candidate, in its own round.

## Claim limits

Only the pair above. The one-sitting statement is marginal, and J's figure beside it is a one-sitting report
only. Never "growth" (the loop as built does not admit on a merely slowed problem), never
"route" on its own, never "engine", never "never forgets", never "capacity" (Stage 0 says the capacity exists).

## Open for A+B

1. The Stage 0 reading above (borrowing P-R2 is not opening Stage 1): yes or no.
2. J+O's fraction (0.5) or J+O out.
3. Whether a FULL+X arm (units without the step half) should also be reported per sitting, to split the
   units' effect from J's (the stream check uses FULL+X already).

## Sample size (P1)

A fixture look, not a measurement. measured SD: none. effect: 4 presentations (one pass) per sitting; any loss
for retention (zero bound). target: 24 fixture sittings. looks: one. spending: none. futility: COULD NOT ADD
USABLE UNITS or NO SHORTENING SHOWN closes row 3's extra-units form; PC-1 failing = REFUSED as blind. cap: the
24 sittings.

## r2: A+B's confirmation for build (Dec 6 00:37Z), union of conditions

Both confirmed r1 for build and both said YES to borrowing P-R2's mechanism with Stage 0 unmet (Stage 1 stays
closed). Folded:

1. Part 2(b) Stage 1 items 2a-2h apply to row 3's units as written: per-item slack; at most half of the remainder
   per admission; a clip at every deposit; the two-sided bound; the frozen-drive red; the zero-slack count; each
   unit's bound shown beside its actual change; label "held answers kept, held outputs bounded, not
   bit-identical".
2. The slack reference is read from the at-solve snapshot through the new hook (`held_watch` / `at_solve`, PR 44
   78b6ea57, kept at 1a359e70).
3. PC-1 (the planted positive control) passes before any judged arm is read.
4. The stream check over problems 0-16 is required beside the one-sitting label.
5. The claim is limited to the distance half.
6. The label names the mechanism: "P-R2 under the grow-when-slow trigger", so nobody reads it as Stage 1 opening.
7. Losing / fallback, recorded: silence, with COULD NOT ADD as the expected outcome (B's fallback; not needed).

## How the build reads these (author's, for A+B with the build sha; nothing is run before they confirm)

- Two-sided bound in numbers: a unit u that fires on held item h with PSP phi(u, h) changes h's margin by at
  least phi(u, h) x (out_u[y_h] - max over c != y_h of out_u[c]). Its harm is phi(u, h) x max(0, max_c out_u[c]
  - out_u[y_h]). This counts raising a competitor and lowering the answer together. The clip scales the unit's
  whole output vector by one factor (which keeps Dale's sign) until every harm is within its allotment. The sum
  of allotments on an item never exceeds its slack (halving), so the margin stays at or above the save margin.
  phi(u, h) is fixed at admission, because input weights are frozen.
- Slack of item h = its margin at solve (the at-solve snapshot) minus the save margin (1e-9 x the output scale
  at that read). Zero-slack refusal: a unit whose overlapped items include one with no slack left is refused and
  counted (2f).
- PC-1 construction: one hand-built unit whose input weights and threshold come from a small LP. It must reach
  threshold at one step on every item answered wrong at J's start, and stay below threshold at every step of the
  window on every other text: the problem's other items, every held text, and filler-only text. Its outputs are
  planted by a second LP, the smallest non-negative outputs that make every target item right, and they do not
  learn. If the first LP is infeasible on a sitting, PC-1 is not met on that sitting. PC-2 is the same unit with
  outputs from 0, learning, reported only.
- BUILD LIMIT 1 (flagged): W2 with the units' output lines is not built. The certificate's rows cover input
  lines only, so the W2 reported for J+X is over the free input lines, the same as J. The units' effect is read
  by cost, which is the judged quantity.
- BUILD LIMIT 2 (flagged, blocks the stream check as written): the one-problem port (`growth_campaign.ArmLearner`)
  holds one problem's units and refuses a second (amendment 5 blocker B1). The stream check needs units at
  every problem. It is NOT built. Options for A+B: (a) an instrument-side multi-problem segment (a new fixture
  mechanism, under P2 its own row); (b) the stream check waits for a multi-problem port. The one-sitting read can
  run first, but its label may not be stated without the stream check, so it reports "stream check owed".

## r3: A+B's rulings on the build reading and the two limits (Dec 6 00:43Z)

- Build reading CONFIRMED by both. Added: an infeasible PC-1 is a control not met, so the read is REFUSED as
  blind, never NO SHORTENING (A). A grown unit's input weights are frozen after admission (`GrownUnit.w_in`,
  "frozen after admission", growth/grown_code.py), so phi fixed at admission stays true. If they could move,
  phi would be re-read at each deposit's clip (B); the build re-checks w_in unchanged at every clip and fails
  the check if it moved.
- L1 ACCEPTED as a stated limit by both. W2 covers input lines only. It cannot show units shortening the
  distance. Cost is the judged quantity.
- L2: option (b) from both. There is no instrument-side multi-problem segment (it would be a second port; P2
  and the port record refuse it). The stream check runs on the multi-problem port built on PR 23 (2d-i, 2d-ii,
  flag on, scratch homes only), once G3 confirms the testbed learner can bind through it and PR 44's stack
  carries it. Meanwhile the one-sitting read MAY RUN, marked "stream check owed". It states no label and claims
  nothing. Its note repeats the dated finding that per-sitting gains did not compose.

## Build (PR 44 a9a307f7), not run; one change to PC-1's form for A+B

- Built: `pr2_admit` (activity check on the problem's teach texts, zero-slack refusal, half of the remainder per
  admission, the clip installed on the deposit), `pr2_clip` (one sign-preserving factor per unit, two-sided
  harm, w_in re-checked), `pr2_unit_report` (2f, 2g), `pc_units` / `install_pc` (PC-1 planted and held, PC-2
  learning from 0), J+O (`nearest_witness` now also returns its setting), `row3_row`, `row3_reading` (labels in
  the criteria's order; with the stream check owed it reports the shortening count and the label "stream check
  owed"). `held_watch` now also records the save margin at solve. CLI: `row3run OUT SEED WORLD` (the 12 screen
  sittings) and `readrow3 ROWS CUM_ROWS` (the cumulative read's rows, for the FULL/J reproduction check).
  GRADIENT_CLAIM: `pr2_clip` NOT_A_RULE, `_move_halfway` DIRECT_SOLVE.
- Reds on seed 11 (not a run seed): frozen-drive first (held margins equal their at-solve values exactly under
  `combined`); halving (allotments never exceed the slack, the remainder is exact); the planted worst-case sign
  set (all budgeted units against one held item, both sides; answer and margin kept; the red FAILS with the clip
  disabled, mutation-checked); PC units fire on exactly their item; planted PC-1 outputs make every target right
  and change no held answer; the label rule on planted rows. One sitting with all seven arms takes about 7.5 s
  (timed on seed 11, position 3; nothing printed).
- CHANGE FOR A+B (found while building, before any run): PC-1 as ONE hand-built unit is infeasible by
  construction on stream B. On seed 11, position 3, the items answered wrong are {bag bet, ear act} and the
  others {bag act, ear bet}: an XOR placement that no single threshold unit can single out. As written, the read
  would be REFUSED as blind on every such sitting because of the control's shape, not the instrument's
  sight. Built instead: ONE hand-built unit PER ITEM answered wrong. Each fires on exactly its item, with the
  same LP and the same silence on everything else. Its outputs are planted by the same smallest-output LP and
  held. PC-2 is the same units learning from 0. Nothing has been run. If A+B keep the single unit, the
  one-unit form goes back in and the expected outcome is REFUSED (blind) on XOR-placed sittings.

## Folds for the run (A+B, Dec 6 00:53Z: PC-1 per item = P from both; built at PR 44 742a5b0d)

1. Each row prints the number of PC units beside the judged arm's admission budget k (9) at that sitting; the
   reading lists them and the sittings where the control needs more units than k.
2. Where the control needs more units than the arm is allowed, the note says the control shows more capacity
   than the arm gets: a PC-1 pass there proves only that the read can see a gain, not that k is enough (A); a NO
   SHORTENING reading there is stated "at budget k, below the control's n units" (B).
3. PC units go through the same P-R2 admission and clip as judged units. A PC unit refused for zero slack, or
   clipped during the sitting, reads "bound too tight for the control", and the read is REFUSED as blind. The
   clip is never loosened for the control alone (A).
4. The exactness red covers silence on held texts AND on background-only (filler) text, not only on the
   problem's other items (B); it already did, and its docstring now says so.

## r4: L2 re-ruling, the one-sitting reading, and the stream check made moot (Dec 6)

- **L2 re-ruled (A+B, before the one-sitting result).** It replaces r3's option (b). The stream check would run
  on the existing forward-read driver, adding only row 3's arms and never forking the driver. Units go on the
  testbed instrument's own learner, admitted directly: one segment across problems, one make_admission ticket
  per batch. The scope is the testbed learner, never "the engine". Owed port rows, motivated by this use and not
  gating it: PORT-SHARED-LEARNER, PORT-GENERATED-PROBLEMS, PORT-READER-CELLS, PORT-ADMIT-SHARED (on PR 23).
  Losing positions: (b) on the port, R, Q.
- **Built for it (PR 44 1736fb51):** `direct_admit`, `_fresh_ids` and `_source_arm`, with four reds: parity
  with ArmLearner's port on one problem, same code, carry across two problems, and testbed-only refusal. The
  one-sitting arms (`pr2_admit`, `install_pc`) use it. The tolerance red is at 761e97a0 (1 + 8 eps).
- **One-sitting reading SIGNED (both): NO SHORTENING SHOWN, not blind.** Result:
  g10-row3-one-sitting-result-2026-12-06.md.
- **Stream check MOOT (M from both).** The futility clause (Sample size section) closes row 3's extra-units
  form. The stream arms are NOT built and no stream run happens.
- **Dispositions (P3), the author's proposal for A+B:**
  1. `direct_admit` and its parity, same-code and refusal reds: KEEP. It is `row3run`'s only admission path,
     so it reproduces the signed evidence.
  2. The cross-problem carry (`_fresh_ids` renumbering; earlier units' eligibility and return queue kept) and
     the carry red: built but unused, with no consumer beyond `row3run`, where the port is always empty and the
     carry does nothing. Proposed: KEEP, pinned by the red, as part of the row 3 reproduction code; retire it
     with the row 3 code whenever the testbed instrument is retired. Alternative: remove the carry branch and
     its red now (history at 761e97a0).
  3. The four PORT-* rows stay owed on PR 23 as rows for G10's next rung (growth with real binding), not for
     row 3.

- **Dispositions RULED (A+B, Dec 6 01:10Z):** 1 KEEP `direct_admit` and its parity, same-code and refusal reds.
  2 = X from both: the cross-problem carry and its red were REMOVED at PR 44 86bab948 (history at 761e97a0).
  `direct_admit` now refuses a port that already holds units (one batch per port), and a red pins that. 3 The
  PORT-* rows stay owed on PR 23. The tolerance red is accepted.
