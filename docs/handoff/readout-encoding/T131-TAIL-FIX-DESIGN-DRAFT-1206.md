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

## Dated line d0-1 (2026-12-06 ~13:50Z; C and D's rulings and conditions of 13:29Z, as relayed; written before any dev read)

- **Candidates read:** F1L, F1E, F2 (theta = D's form: the drive gain one +1 deposit gives the taught neuron on the same
  percept, measured by a probe deposit through the reader's own `_deposit` with weights restored, so scale option and
  bias line are included), F2z (theta = 0, reported beside), and E0 (E.S1 as pinned, the baseline on every new cell).
  F2 lives only in the dev subclass; the parent `interact` that R and the live paths use is not touched.
- **H = 2,000**, one value. Losing position, recorded: C asked for 500 and 8,000 as sensitivity; not run (fewer forks
  on the same spent seeds).
- **F1E window (D):** L and N count only labels whose decayed count is at least 1. **Three-task cell** (`three`): A and
  B as built, then a balanced third task of 2 new labels (C, D: items 400-599 of the 600-text stream, labels A->C and
  B->D, both planted blocks noise, the first 80 of each label), a 4-neuron reader, g traced for C/D; F1L and F1E must
  keep g = 1 there. Every candidate reads it (A, B and task 3 accuracy reported).
- **Bars (dev):** rule 3 as in section 3 with B balanced; the 16 lopsided non-tail seeds (49152, 49158, 49160, 49161,
  49163, 49173, 49198, 49233, 49258, 49273, 49287, 49303, 49306, 49338, 49358, 49361) each at most 0.05; dose 0.65 and
  0.75: B balanced at least 0.90 and A drop at most 0.05 on at least 18 of 20, A balanced reported; 0.90 report-only;
  volume 200/300/400 balanced. Per candidate (D's condition 3): mean drop and teeth on the balanced cells (volume cells)
  and A's balanced accuracy before B beside E0's, so a candidate cannot pass by learning A less firmly.
- **16,384 subset, named before any candidate is read at 16,384 (D):** L (15) and Z (19) as in part A, plus the four
  other seeds above 0.10 at 16,384 in the ladder files: 49152, 49158, 49161, 49163. 38 seeds.
- **No combinations without a dated line (C).** If neither F1 nor F2 passes alone: F3 as written, or an F1+F2
  combination named by a dated line before it is read. **F3 (D):** automatic sleep-owned replay was retired
  (Owner1039, 2026-10-13), so an F3 replaying at sleep goes to Luan; an explicitly invoked replay at task end does not.
  If F3 is reached its text names its form, and `_remember`'s existing buffer size counts as stated memory.
- **Forking paths (C):** several candidates read on the same spent seeds make any dev pass optimistic. The evidence is
  part B's fresh seeds and the new reader's own ladder and PD-P1 gate; a dev pass only chooses what to pin.
- **Disclosed reads before this line** (script smoke, not counted): E0 and F1L `ladder` on spent seed 49143 (E0
  reproduced the ladder file, drop 0.24; F1L drop 0.03, twin 0.735); on the contest smoke seed 7300: F2 dose75, F2z
  vol300, and `three` for E0, F1L, F1E, F2. Seen on 7300: E0 and F1L do not learn task 3 at all (accuracy 0.0) and keep
  A and B; F2 learns task 3 (1.0) and loses A and B entirely (0.0); F1E's g for the new labels falls to 0.50 (it does
  not stay at 1: once A and B fade, the mean count over live labels falls). One smoke seed only; the cell is read on
  the 20 dose seeds.
