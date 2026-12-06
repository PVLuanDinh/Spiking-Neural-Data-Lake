# G10 row 3 (distance half): criteria r0 DRAFT (Dec 6), written before anything is built or run

Ordered by reviewers A+B with the form Z ruling (Dec 6 00:19Z): row 3 moves from design text
(g10-row3-distance-half-DESIGN-DRAFT-2026-12-06.md) to its own criteria now. It is drafted in parallel. It runs
only after the row 2 follow-up (form Z) has been read. Joint-arm baseline. It claims only the distance half.
Fixture-side only; fills no rung; nothing reaches the live chat learner or the live brain (Luan's own yes).
The units here are "extra units" admitted by the instrument: never named growth (amendment 5's ruling).

## What it asks

On a slowed sitting, with the step half already taken away (E/I trim and consolidation off for the sitting),
does adding usable free capacity shorten what is left: the distance from where the free lines start to the
nearest separating setting, and with it the cost? The step look found that distance 2.2-15.3x fresh's on every
slowed sitting; the cumulative read found the joint arm still 1.7-6x fresh.

## Sittings and arms (author's proposal)

The 24 screen sittings (fixture seeds 7 / world 0 and 8900 / world 1, positions 1-12 of stream B under
`combined`), the same as the step look and the cumulative read. Each arm starts from the same carried state
(rebuilt stream, changes in place):

- J (baseline): the cumulative read's `ei+cons.off` arm for the sitting.
- J+X (judged): J plus one batch of k extra units admitted for the sitting's problem before it starts, outputs
  learning. k = `column_batch.batch_size` read from code, one value, not tuned. Activity check at admission
  (Part 2(b)'s owed check): a unit counts as ACTIVE only if it fires on at least one of the problem's texts AND
  is silent on every held text and on filler-only text; inactive units are counted and left out.
- J+S (sham): the same admitted units with every output weight held at zero.
- J+O (report only, A's view; an ORACLE, never a candidate): J with the free lines moved, at sitting start,
  halfway (one fixed fraction, 0.5) along the straight line to the step look's nearest witness W2. It uses the
  answer's geometry, so it can only say whether the distance half explains the cost, never what fixes it.

## Readings (written before data)

- Per sitting: cost of each arm (presentations, cap 320 counted as 320); W2 distance at sitting start over the
  free lines (J+X includes the active units' output lines, by the step look's same unit L-inf); ACTIVE count.
- A sitting is READABLE if J+X has at least one ACTIVE unit.
- SHORTENS THE DISTANCE HALF (one sitting at a time): on at least 21 of 24 sittings (or 21 of the readable
  ones, if at least 21 are readable), cost(J+X) is at least 4 presentations (one pass) below both cost(J) and
  cost(J+S), with 0 earlier solved items lost.
- COULD NOT ADD USABLE UNITS: fewer than 21 sittings READABLE. This is a finding for the rung's design (units
  that fire on shared words need a combination source, e.g. PR 45 links, today gated off), not a null.
- NO SHORTENING SHOWN: readable, retention met, the 21/24 bar not met.
- HARMS RETENTION: any earlier solved item lost (end or worst epoch) in J+X on any sitting (P8 harm).
- CHECK FAILED (REFUSED): J does not reproduce the cumulative read's `ei+cons.off` costs on these sittings, or
  the sham's outputs move.
- J+O is reported beside every label and decides none.

## Claim limits

Only a one-sitting, marginal statement: per-sitting gains did not compose (row 2's signed finding), so a
stream claim needs its own read. Never "growth" (the loop as built does not admit on a merely slowed problem),
never "route" on its own, never "engine", never "never forgets".

## Open for A+B (not answered here)

1. Unit form: units on the problem's own words through the existing one-problem port (the extra-units look
   admitted 1-3 of 9 under the silence rule and one fired on 2 of 4 texts), or combination units (PR 45 links,
   refused by today's gates). The look's record suggests the first may read COULD NOT ADD USABLE UNITS.
2. Baseline: J as written, or a candidate from the form Z run if one reads LOWERS COST ON FIXTURES.
3. J+O in or out, and its fraction.
4. The 21/24 share and the 4-presentation pin (copied from the earlier reads).

## Sample size (P1)

A fixture look, not a measurement. measured SD: none. effect: 4 presentations (one pass) per sitting, any loss
for retention (zero bound). target: 24 fixture sittings. looks: one. spending: none. futility: COULD NOT ADD
USABLE UNITS or NO SHORTENING SHOWN closes row 3's extra-units form. cap: the 24 sittings.
