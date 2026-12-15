# G10 amendment 5, Part 2(b): growth on reused words under `combined` — design text r1, CONFIRMED by both reviewers 20:31Z with three lines folded (2026-12-05)

UNCERTIFIED draft, not to merge. r1 = the reviewers' joint text after two rounds with sides swapped, both
signed (20:28Z, relayed by the coordinator), written out; r0 (ac73ef3) is kept in history. NO build and NO
run before precondition (a) reads. Fixture testbed, report-only; any sized rung comes later under its own
text. Nothing on the live brain without the owner's own yes.

## 0. Evidence this design stands on (fixture seeds 7 and 8900)

- Extra-units look + spike count: 4 of 18 drawn units admitted (input silence refused 14); 3 of the 4 never
  fired on the target; the one that fired moved its outputs by 0.773 with the cost unchanged (96).
- Screen: SEPARABLE on all 24 slowed sittings, by a witness that reads no protection and no current weights.
- Held margins (`g10-held-margins-2026-12-05.md`, aabc1c1): under `combined` a held item's margin is exactly
  frozen once held (largest later change 0.0 on both seeds); the smallest held margin fell from about 0.12-0.16
  to 0.006-0.009 over the first 5-6 problems and then did not move; the median fell to about 0.08 once new-
  answer problems were held.

## 1. Stage 0: the protected certificate decides whether any growth design runs on stream B

Precondition (a) (`g10-protected-certificate-CRITERIA-2026-12-05.md`) runs first.
- SEPARABLE UNDER PROTECTION: no growth design runs on stream B; the cost goes to a learning-side row or a
  "grow when slow" row.
- NOT SEPARABLE UNDER PROTECTION (Farkas-proven on at least 21 of 24): opens Stage 1.
- NOT RESOLVED: opens nothing.

## 2. Stage 1: P-R2 (readout-side margin slack) as the protection, on the fixture

P-R2 is the first build because it uses parts that exist. A new unit may fire on held texts; what is
protected is each held answer, by a slack on its margin. Conditions (all from the joint text):

a. Slack per held item: from deterministic learning-off reads (`held_margins`) minus a save margin, stored and
   updated incrementally; spent only by units that fire on that item.
   Save margin, PINNED NOW (before the build, from the read's numeric tolerance, not from the margin
   numbers): the weights and drives are Python floats (IEEE double, relative precision about 2.2e-16); a
   margin read sums at most 52 input-line terms plus the units' terms, so its rounding is below about 1e-14 of
   the drive scale; a factor 1e5 of headroom for later float-order changes gives save = 1e-9 x the output
   scale, where the output scale is the largest absolute label drive over the held items at the read. If two
   deterministic repeat reads ever differ, save = the larger of that and 10 x the largest repeat difference
   (it has been 0.0 on every repeat so far). Whatever is pinned, condition f's zero-slack count reports its
   effect (how many held items it alone takes to zero).
b. Allocation, pinned: each admission may take at most HALF of what remains on each held item it overlaps
   (fires on).
c. Enforcement: a clip on the unit's output weights at every later deposit (the port already clips outputs to
   Dale's sign; this adds the slack bound). Red: teach hard after admission; no held answer flips.
d. Two-sided bound: a unit may not raise a competitor and lower the held answer by more than the slack
   together. Red: a planted worst-case-sign set (all budgeted units against one held item, both sides) is
   clipped and the held answer stays.
e. The frozen-drive code fact pinned as a red FIRST, asserting exactly the measured fact: a held item's
   margin changes by exactly 0.0 after it is held, across every later deposit under `combined` (the ad hoc
   check in `g10-held-margins-2026-12-05.md` does not replace this red).
f. Zero-slack held items counted, with the units they refused or squeezed.
g. Each unit's bound reported beside its actual output change; and for each admitted unit: the slack of the
   held item that binds it, the number of held items it overlaps, and the quantiles of slack across the items
   it overlaps (not only the minimum). Plain question answered in the result: do target-relevant units on
   stream B land on the smallest-margin items (0.006-0.009 on the fixture seeds)? If most units are bound
   near the minimum, P-R2 is in practice the global-minimum rule, recorded as a finding against it.
h. Label and claim: "held answers kept, held outputs bounded, not bit-identical".

The four owed lines (both reviewers, 20:17Z), as they apply in Stage 1:
1. Activity check: a unit counts as admitted only if it spikes on at least one target teach text; refusals
   counted by rule (inactive on target; zero slack); ACTIVE admitted count reported; zero active = COULD NOT
   BE ADDED, not a growth result.
2. Shared words: under P-R2 a unit need not be silent on held texts; under P-S it can be silent only through a
   combination or order source (section 3).
3. Planted positive control before any board seed, two stages on the fixture seeds: PC-1 a hand-built unit
   firing on exactly the target items answered wrong, outputs PLANTED at the smallest value that corrects them
   inside the slack: the cost must fall, or the rung is REFUSED as blind; PC-2 the same unit learning its
   outputs from 0, reported.
4. Scale: section 4.

## 3. In parallel: the combination/order source, its own design row (for P-S)

Input silence on reused words needs a unit that responds to a combination or order the held texts lack
(candidates trained with held texts as negatives, `trace_train negatives=` on PR 23 at ecd5588e; or units
reading earlier grown units through PR 45's links, all refused today). That source is its own design row.
The Stage 1 build does not wait for it. If P-S later works on stream B and matches P-R2 on cost, P-S wins
under P2 (the stronger never-forget form: held outputs bit-identical), and P-R2 is retired or kept as a
fallback under a dormancy row.

## 4. Scale line

Per position: the output range and the slack per held item against the number of units firing on it, at
1e3, 1e4 and 1e5 held items, with the share of admitted units silent on held texts (the P-S part) on the same
rows. Units per item are reported beside the slack, so a fall from the halving rule (the n-th overlapping
unit gets at most 1/2^n) can be told from a fall in the margins themselves. Median slack falling toward zero
with what is held is recorded as a finding against P-R2 at the owner's scale (millions to billions of
neurons). How 1e3-1e5 held items are reached on the testbed is part of Stage 1's own text.

## 5. Not decided here

The trigger (the loop as built grows on neither SEPARABLE nor UNRESOLVED) stays a separate decision. Seeds,
sizes and labels of any sized run: its own amendment. Nothing on the live brain without the owner's own yes.

## 6. Losing positions and disclosed limits

Losing positions: P-R1 freeze-by-answer (on stream B's problems 1-12 the target's answers are the held
answers, so it freezes exactly the outputs needed); "neither yet"; P-S alone now (rests on an unbuilt source).

Disclosed limits: overlapping units keep held answers, not bit-identical held outputs. Readers of graded
outputs (confidence, the chooser, certificate margins) see drift on held items; owed as a named check.

## Sample size (P1)

A design text; nothing is measured here. measured SD: none. effect: none claimed. target: none. looks: none.
spending: none. futility: PC-1 failing = REFUSED as blind; Stage 0 SEPARABLE or NOT RESOLVED = nothing runs.
cap: fixture seeds only.
