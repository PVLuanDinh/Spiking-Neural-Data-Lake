# T131 tail row: reader fix design, draft d0 (2026-12-06)

Status: DRAFT for reviewers C and D. Nothing is built into `readout/event_code.py` (reader pin 2e123eeb stays). Dev
reads use spent seeds only, in a dev script under t131-tail-fix/ (a subclass in the script, never the pinned reader).
Inputs: part A result + dated lines 1-2 (PR 46 09096cba); C and D's choice (ii) conditions 1-7 (12:09Z) and their
union of 13:11Z (items 1-7).

## 1. What the code does (why lopsided B tilts the reader)

`SpikingInteractionLearner.interact` (inherited by E.S1) gives the taught label's neuron a +1 deposit on its active
lines on EVERY teaching presentation, right or wrong, and a -1 to the wrong answer only when wrong. Pool lines are shared
by A and B. On a B task where one label is 75% of items, that label's neuron gets about 3 times the +1 deposits on the
shared lines, epoch after epoch, with nothing to stop it once B is answered right. The dose read shows the end state: at
0.75 and 0.90 the reader answers B's majority label on everything, A included.

This also fits both controls passing: (a1) evens the +1 counts per label, (b) cuts the number of presentations (fewer
surplus deposits). It is a reading from the code plus dev rows, not a tested mechanism.

## 2. Candidates

**F1. Count-balanced deposit (C and D's form).** The +1 on the taught neuron is scaled by
g_y = min(1, N / (L x n_y)), where n_y = presentations taught label y so far, N = sum of n_y, L = labels seen so far.
- Counts only what the learner has seen; no label set given in advance. n_y is incremented before g_y is computed, so
  n_y >= 1 and there is no division by zero. g_y <= 1, so the step stays bounded; a label first seen late gets g = 1
  (red: a label first seen after 10,000 presentations takes a deposit of exactly lr x c, never more).
- Two count forms, both O(labels) state: F1L lifetime counts; F1E counts decayed by a factor (1 - 1/H) per
  presentation (H a named constant, proposed 2,000 = 10 epochs of a 200-item task). Lifetime counts dilute a lopsided
  late task (after a balanced A, B at 0.75 makes the lifetime ratio about 1.5, not 3), so F1L may under-correct; F1E
  follows the current task. Both are read; the -1 deposit is unchanged.
- Counts live in `state_mark` and the carrier and are restored at boot (owed at adoption, with the carrier; red: a
  save/restore round trip keeps the counts and the next deposit is identical).

**F2. Mistake-gated reinforcement.** The +1 on the taught neuron is given only when the answer was wrong or the
taught neuron's drive margin over the best other is below a threshold theta (proposed: theta = one deposit's worth,
lr x c x F for the percept's F active lines). No counts, O(1) state. This removes the surplus deposits whatever the label
mix, and also answers D's volume axis directly. Risk: it changes how A itself is learned (fewer deposits once right), so
the ladder mean and teeth must re-pass; it is the larger change to the frozen rule.

**F3. Balanced replay through the existing sleep replay path** (R2/T103, PR 55; the learner's own `replay`, no second
store). Before B ends, replay stored taught items with labels drawn to even the counts. Its stored items are memory
growth, O(items held), and count as stated growth. At Luan's scale (millions of lines, many tasks) the store grows with
everything taught, against F1's O(labels) and F2's O(1).

**Cost weighing (item 5).** F1: O(labels) counts, one multiply per deposit. F2: nothing stored, one margin compare (the
drives are already computed for the answer). F3: a growing store plus replay ticks per sleep. Recommendation: read F1E,
F1L and F2 on dev first; read F3 only if neither F1 nor F2 meets the bars, because it is the costliest at scale.

## 3. Dev reads (spent seeds only; every row carries balanced accuracy and per-label recall)

1. **Tail fix, rule 3 form** at 2,048: L (15) and Z (19), plain + twin. Bars: at least 12 of 15 losers with drop at most
   0.05 and B balanced at least 0.90; twin mean at least 0.30, lower bound above 0.05; every Z seed at most 0.05.
2. **No harm on the 16 imbalanced non-tail seeds** (B imbalance at least 0.055, drop at most 0.10 as found): each stays
   at most 0.05, B balanced at least 0.90.
3. **Dose** on the 20 pre-named seeds: at 0.65 and 0.75, B balanced at least 0.90 and A drop at most 0.05 on at least
   18 of 20 (the I2 bar's 12 of 15, scaled up); 0.90 report-only (collapse flag, A balanced).
4. **Volume axis (D)**: balanced B of 200, 300 and 400 items (items from 200-599 of a 600-text stream; the first 400
   texts, labels and blocks equal the ladder's), on the 20 dose seeds, E.S1 and each candidate. A candidate that holds
   on share but fails on volume does not explain the tail.
5. **All three rungs**: the ladder cell (plain + twin, B5/B25/B60) on all 244 spent ladder seeds at 256 and 2,048; at
   16,384 on the 34 named seeds plus every seed with drop above 0.10 there (cost: about 10 min per seed per candidate at
   16,384). A candidate must keep the ladder's three bars on these spent seeds (dev, not evidence).
6. **R** is not re-read (not readable on A).

## 4. After dev (unchanged carry, item 6)

The chosen candidate is a new reader version: its own class and pinned build, build review, its own ladder mean result
and the T4 re-cut gate (PD-P1) on fresh seeds, in one combined pre-data text with part B and the lopsided-B judged cell
(share 0.75, B learned = balanced accuracy at least 0.90). Expiry 2026-12-31: no fix pinned by then, part B runs on
E.S1 as built. Wording until then: "E.S1 forgets taught items when a later task's labels are lopsided" (dev finding at
2,048).

## 5. Open for C and D

- F2's theta, and whether F2 (a change to when the rule deposits) is in scope for this row or needs its own row.
- F1E's H = 2,000.
- The 18 of 20 dose bar (scaled from 12 of 15).
- The 16,384 subset in read 5 instead of all 244 (cost).
