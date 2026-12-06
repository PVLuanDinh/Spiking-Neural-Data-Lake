# G10 row 3 (distance half): criteria r1 DRAFT (Dec 6), written before anything is built or run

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
