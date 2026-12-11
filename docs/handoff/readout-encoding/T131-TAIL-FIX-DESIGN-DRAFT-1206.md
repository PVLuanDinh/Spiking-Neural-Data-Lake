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

## Dev result at 2,048 (2026-12-06; 950 rows, spent seeds, by dated line d0-1; dev, not evidence)

Rows t131-tail-fix/rows/, read by tail_fix_read.py.txt into fix_read.json (print in fix_read_full.txt). Forking paths:
five readers on the same spent seeds, so every pass here is optimistic.

| cell (bar) | E0 (E.S1) | F1L | F1E | F2 | F2z |
|---|---|---|---|---|---|
| rule 3: losers fixed of 15 (>= 12), twin mean, Z clean | 0, 0.66, yes | 7, 0.76, yes | 14, 0.86, yes | **15, 1.00, yes** | 12, 0.98, 5 Z fail |
| 16 lopsided non-tail seeds (all <= 0.05, B bal >= 0.90) | 11 fail | 3 fail | pass | **pass** | 2 fail |
| dose 0.65: seeds ok (>= 18 of 20) | 0 | 0 | 20 | **20** | 18 |
| dose 0.75: seeds ok (>= 18 of 20); B balanced | 0; 0.50 | 0; 0.54 | 0; 0.73 | **20; 1.00** | 17; 1.00 |
| dose 0.90 (report): collapsed seeds, A balanced after | 20, 0.50 | 20, 0.50 | 20, 0.50 | **0, 1.00** | 0, 0.95 |
| volume 200/300/400 balanced: mean drop, seeds > 0.10 | 0.00, 0 at every size | 0.01, 1 at 400 | 0.00, 0 | **0.00, 0** | 0.02-0.04, 1-3 |
| volume twin mean (teeth) | 0.997 | 1.00 | 1.00 | 1.00 | 0.98 |
| A balanced before B (ladder cells) | 0.996 | 1.000 | 1.000 | 1.000 | 1.000 |
| three-task: g stays 1 (F1 only) | - | 20 of 20 | 0 of 20 (min 0.50) | - | - |
| three-task (report): A, B after task 3; task 3 accuracy | 1.0, 1.0; **0.0** | 1.0, 1.0; **0.0** | 1.0, 1.0; **0.0** | **0.0, 0.0; 1.0** | 0.05, 0.08; 1.0 |

Reading by the written bars:
- **F2 is the only candidate that meets every bar at 2,048.** F1L fails rule 3, the lopsided seeds and both doses. F1E
  fails dose 0.75 (B balanced 0.73: it stops the collapse but B is not learned) and D's g check (g falls to 0.50). F2z
  fails rule 3 (5 Z seeds) and dose 0.75 (17 of 20). F2 does not pass by learning A less firmly: A balanced before B is
  1.000, and every teeth read is 1.00.
- **Volume axis:** E.S1 itself loses nothing on a balanced B of 200, 300 or about 394 items, so on these seeds the tail
  is not caused by B's volume when B is balanced. Control (b) in part A fixed 13 of 15 by cutting items, but it cut
  them from a lopsided B. Read together: the label mix is the active part here; volume adds to it only when B is lopsided.
- **The three-task cell is the large caveat (report-only by d0-1, but it decides adoption).** A third task with two
  new labels, carried on pool lines only:
  - E.S1, F1L and F1E never learn it in 60 epochs (accuracy 0.0 on 20 of 20 seeds) and keep A and B.
  - F2 learns it on 20 of 20 seeds and then answers C/D everywhere, so A and B fall to 0.0.
  - Reading (code plus rows, not a tested mechanism): E.S1's surplus +1 deposits are a large margin, and the same margin
    that makes the tail also blocks new labels. F2 keeps only a one-deposit margin, so a later task on shared lines
    takes over. Neither behaviour is acceptable for "grows and never forgets": one cannot learn new answers, the other
    forgets old ones when it does. The lopsided-B fix and the new-label cell pull in opposite directions.
- Next, by d0-1: F2 at 16,384 on the 38 named seeds (running). F1+F2 combinations or F3 only by a new dated line. The
  three-task cell needs C and D's ruling before any candidate is pinned: is it a bar, and in what form?

## Dated line d0-2 (2026-12-06 ~16:30Z; C and D's rulings of 16:02Z, as relayed; written before any read on the new block)

**Seeds.** SEEDS.md line 111: 49968-49987 (20 seeds), exposed, cloud dev only, never confirmatory or reserve; board
sha256 00b6a515... All reads below use these seeds and no ladder seed. The F2 16,384 read on the 38 named seeds
finishes as a report-only dev result (paused for CPU, resumable; F2 alone can never be pinned: it fails the keeping half).

**Three-task bar (both reviewers), alongside every d0-1 bar.** On at least 18 of 20 seeds: task C learned (balanced
accuracy over C/D at least 0.90), and A and B each drop by at most 0.05 from just before task C to just after it. Failing
either half fails the bar. In part B it becomes a judged cell on fresh seeds (tail = drop above 0.10 on A or B; C must
be learned).
- **Capacity control first (D), cell `inter`:** each reader trained from scratch on A, B and C/D interleaved (same
  items, same 4-neuron reader, 60 epochs over the union; for (a), one task-end replay after). The interleaved reader
  reaches the bar if, on at least 18 of 20 seeds, C balanced is at least 0.90 and A and B accuracy are each at least
  0.95. If it does not, the three-task bar is VOID for that reader, report-only, and returns to C and D.
- **Report-only (D), cell `threew`:** the same cell with task C given 256 widened lines (`widen(256)`; C items carry a
  planted C/D block there, A and B items read 0 on them). The judged form stays on shared lines.

**Combinations: two, both named here before any read (D's form, C's stop rule).**
- **(a) `Fa` = F2 + label-balanced replay of stored taught items, explicitly invoked at each task end**, never at sleep
  (Owner1039). It uses the learner's own buffer lists (`_replay`, `_replay_ids`) and its own deposit path. One stated
  departure: the buffer keeps every taught item instead of the 64-item cap. With the cap, the buffer at task end holds
  only the last 64 items of the current task, so no earlier task could be replayed. **Stated growth: O(items taught)**;
  560 distinct items at the end of the three-task cell. Replay at each task end: 10 x (distinct stored items) draws,
  label drawn uniformly over stored labels, then an item uniformly within that label.
- **(b) `Fb` = F2 with a margin floor of K = 4** (reinforce the taught neuron when wrong or its margin is below 4 x
  theta, theta as in d0-1). One value, set here: four deposits of headroom, between F2 (1) and E.S1's unbounded surplus.
  Losing position, recorded: C asked for a sweep over k = 1-16; one value means fewer forks.
- **Reference readers, not candidates:** E0 (E.S1) and F2 read on the same cells, so the block has baselines.
- **Cells per reader on the block:** ladder (task B as built; plain + twin), dose 0.65 / 0.75 / 0.90, volume 200 / 300
  / 400, three, inter, threew. Bars on the block replace rule 3 and the 16 named seeds (both are ladder seeds): ladder
  cell at least 18 of 20 seeds with drop at most 0.05 and B balanced at least 0.90, none above 0.10, twin mean at least
  0.30 with lower bound above 0.05; dose 0.65 and 0.75 at least 18 of 20 (B balanced at least 0.90, A drop at most
  0.05); 0.90 report; volume report (mean drop, seeds above 0.10, teeth); three-task bar as above.
- **Stop rule (C):** if neither (a) nor (b) passes every bar, the report says that this reader family on shared pool
  lines cannot both keep and learn on this fixture, and the row goes to the growth mechanism as a structural row.

**Code fit (D's note):** `RSTDPNeuron.reward` (plasticity/r_stdp.py) adds lr x d x e with no clip and no w_max, so E.S1's
surplus +1 deposits grow without bound. This fits the margin reading; it does not prove it.

**Disclosed smoke before this line** (contest smoke seed 7300 only, not a board seed): Fa three: A, B kept (1.0, 1.0),
C learned (1.0), buffer 560; Fb three: C learned, A and B lost (0.0); F2 threew: C learned on widened lines, A and B
still lost (0.0, 0.005); E0 inter: A and B 1.0 but C 0.0 even interleaved. **Found while smoking, a property of the
cell:** task C's labels come from the ladder's random labels and its planted blocks are noise, so C/D are carried only
by pool lines, which hold no planted label signal. Task C is memorizing 160 randomly labelled items on shared pool
lines. E0 cannot do that even interleaved (one seed), so the capacity control may VOID the bar for E0. For a
mistake-gated reader it is learnable.

## Dated line d0-3 (2026-12-06 ~16:45Z; the coordinator's rulings of 16:17Z on C and D's split, as relayed; before any read on the block)

- **C task.** The noise C (cell `three`, capacity `inter`) stays the judged three-task bar. **C' added, report-only:**
  cells `threes` (sequential) and `inters` (its capacity control). Both use `ladder3_data`: the ladder generator with a
  third planted block of n/8 lines. A carries its label on block 1, B on block 2, and C' (items 400-599, labels C/D by
  `Random(seed + 40)`, first 80 of each) on block 3, with the same 0.8/0.2 signal; every other block is noise. Same 20
  seeds, all four readers. A and B data differ from the judged cell (they now carry a third noise block), so C' is
  compared only with its own `inters`. If the noise bar goes VOID, C' becomes the named follow-up bar. Losing position,
  recorded (C's): the bar should be on C'. Running order: after the 800 judged runs (C' rows use a separate script copy,
  /tmp/tail_fix_s.py; the existing cells' code is unchanged).
- **Margin floor:** K = 4 only. Losing position, recorded again (C's): 2, 8 and 16. If Fb fails at K = 4 and Fa passes,
  there is no sweep; if both fail, the stop rule applies.
- **Fa caveats, carried into the result and any adoption text:**
  - An Fa pass uses an oracle task end (the cell calls the replay where a task ends), so it is a dev result only.
  - Any adoption text must name a live trigger for the replay: a count of teach events, a label first seen, or an
    explicit call from the problem owner. Never sleep (Owner1039).
  - Fa's store is O(everything taught), unbounded at Luan's scale. Any adoption text carries a bound design, or states
    the growth as the price of never-forget, which is Luan's call.
  - Why the 64 cap exists (interaction_learning.py, `_REPLAY_CAP` and its comment at the ring's construction): it was the
    ring for automatic sleep replay (T058 history), "a memory bound, not a behaviour threshold". Owner1039 retired that
    automatic path and kept the explicit replay primitive and the ring. So the cap bounds memory for a path that no
    longer runs automatically. It was never sized for replaying earlier tasks, and dropping it is a memory-growth
    decision, not a behaviour fix.
- **Smoke seed (D):** every smoke read so far used seed 7300, the contest smoke seed, which is outside the block
  49968-49987 and outside every board line read for evidence. C' smoke on 7300: E0 `inters` never learns C' (0.0) even
  with its own planted block, interleaved; Fa `threes` keeps A and B and learns C' (1.0 each).

## Dated line d0-4 (2026-12-06 ~18:10Z; C and D's rulings of 17:51Z as relayed, the coordinator's union where they crossed; before any read on the new block)

**Block 49968-49987 outcome, by the written rules (stop rule fires).** No combination passes every bar. Fb fails the
three-task bar (0 of 20). Fa's ladder cell is **NOT READ (no teeth)**, which is not a pass: its twin mean is 0.002
against 0.30. The stop rule as written therefore fires for this block. Full table in the block result section (added
when the reference rows finish).

**Teeth twin replaced, for every reader (dated line; disclosed).** The teeth form changed after the Fa read on
49968-49987. The reason is definitional: the old twin (distinct B texts, block-1 labels reversed) forces a loss only on a
reader that cannot tell items apart, and a reader that re-sees A can hold both. **New twin:** task B = the same 200 A
texts with reversed labels (env `T131_TWIN=same`; rows carry `twin_form`). Once B is learned, A's answers on those
texts must be wrong, so the loss is forced by construction. **Teeth hold only where B is learned** (mean twin B
balanced at least 0.90) **and** the mean drop on A is at least 0.30 with a one-sided 95% lower bound above 0.05. If B is
not learned, the ladder cell is NOT READ. On volume cells the twin uses all 200 A texts (volume shapes the plain B only).

**Fresh dev block:** SEEDS.md line for seeds 50050-50069 (20), DEV, exposed, PENDING-REVIEW, owner this thread; board
sha256 19f666de7eef3869bde8450d1d0c7d3e4d97992a93065dad7e61b6dbbb0a1b27. Nothing runs on it before C and D confirm this line.

**Reads on 50050-50069 (one pass, then one read):**
- **Fa, the only candidate:** every d0-2 cell (ladder, dose 0.65 / 0.75 / 0.90, volume 200 / 300 / 400, three, inter)
  with the new twin; all d0-2 bars unchanged otherwise.
- **Calibration on the new twin (C's and D's lists together):** E0 (E.S1 as pinned; "E0" and "E.S1" are the same
  reader), F2 and Fb, ladder cell only. Each should show teeth (drop about 1.0 where B is learned). If any fails teeth,
  the twin is suspect, and that goes in the record.
- **D's report-only addition:** Fa on the OLD conflict twin with 200 held-out A-form items (texts 400-599, block 1
  carries the label, never taught or replayed): accuracy before and after B (cell `ladderho`). It shows whether Fa holds
  a rule or memorises items.
- Forking tally: this is the third block of dev reads for this design (spent ladder seeds, 49968-49987, 50050-50069).

**Fa's caveats (stand; design work, not footnotes):**
- Oracle task end: an Fa pass stays fixture-only until a read with a live trigger.
- **Open for C, D and the coordinator, flagged not settled:** C's text names sleep as the live proxy, and the
  coordinator's 17:51Z note says "a read with sleep as the trigger". D's text (and the 16:17Z ruling) says the trigger
  must never be sleep, because Owner1039 (2026-10-13) retired automatic sleep-owned replay, and an F3 replaying at sleep
  "goes to Luan" (16:02Z). A sleep-triggered Fa read is therefore not built here until that is settled. The live trigger
  options already named are a teach-event count, a first-seen label, or an explicit owner call.
- Unbounded store: 560 here is every taught item of the fixture (an oracle store size). C asks for a bounded form,
  label-balanced k items per seen label, with the three-task, dose and ladder bars shown to hold, before any pin.
  Not in this block; named as the next read once the trigger question is settled.
- New reader version: own pin, own ladder mean result, the PD-P1 gate, and part B on 49568-49967. The 2026-12-31 expiry
  for running part B on E.S1 as built stands. Fb is out (no losing position recorded).

**Disclosed smoke before this line** (seed 7300, outside every block): E0 on the new twin: B learned (0.934 balanced),
A drop 0.90; Fa `ladderho`: held-out A accuracy 1.0 before B and 0.465 after B on the old twin (taught A kept at 1.0).
On one seed, this reads as memorised items rather than a kept rule.

## Dated line d0-5 (2026-12-06 ~18:30Z; live replay trigger for the read after 50050-50069, per C and D's 18:03Z settlement as relayed; nothing built or run yet)

C withdrew sleep. The oracle task-end Fa (unbounded store) stays the upper bound only.

- **Judged arm `FkK64`: teach-event count.** F2's rule plus a bounded, label-balanced store and a replay every K = 64
  taught presentations (K = the learner's existing buffer cap, D's value; C's 200 recorded as losing, because it lines up
  with the task length). Store: k = 16 items per seen label, kept by reservoir sampling within each label with its own
  `random.Random(seed + 60)` (so the teaching order rng is not perturbed); store size is O(k x labels seen), here at most
  64 items for 4 labels. At each trigger every stored item is replayed once, in an order drawn from the same store rng,
  through the learner's own deposit path. k = 16 is the author's single value (proposed here; C and D may change it
  before the read).
- **Sensitivity arms, report-only (C):** K/4 = 16 (`FkK16`) and 4K = 256 (`FkK256`), same store.
- **Second report arm (C):** first-seen-label trigger (`Fk1st`): the same store, replayed once each time a label is
  taught for the first time.
- **Report-only arm (D):** fixture sleep cadence (`FkS`): the same store replayed every 1,000 taught presentations, a
  fixture choice standing in for a sleep period. Dev evidence only; it does not reopen Owner1039. The question goes to
  Luan only if the adopted candidate needs sleep.
- **Cells and bars:** every d0-2 cell with the d0-4 twin and teeth rule; the bars of d0-2 for the judged arm only.
- **Held-out beside the bars (both reviewers):** every ladder and three-task row also reports accuracy on 200 held-out
  A-form items (never taught or replayed) before and after the later task.
- **Wording rule:** no text may say Fa or Fk "keeps what it learned" without "taught items". If the held-out read
  confirms the smoke, the sentence is "keeps the taught items it has seen, not the rule".
- **Seeds:** a fresh 20-seed dev block, to be claimed by the coordinator; never 50050-50069 or any earlier block.

**d0-5 folds (2026-12-06 ~18:20Z; C and D confirmed d0-5 with K = 64, k = 16; folds as relayed, before any build or read):**
- **Store bound (both):** no total cap. k = 16 per seen label, so the store grows as O(labels seen). The "at most 64"
  in d0-5 is only the count for this fixture's 4 labels. Any adoption text states this growth. D's floor(64 / L)
  alternative is recorded but not used (the reviewers' joint fold is per-label k without a total cap). Dev cells have at
  most 4 labels, so the fixture result is the same either way (D).
- **Distinct items (D):** the reservoir samples distinct taught items. An item enters at its first presentation and later
  presentations of it are skipped. Expected share after B in the ladder cell: each label holds about 100 A items and then
  about 100 B items, so about 8 of 16 slots per label still hold A items. Actual per-seed, per-label A counts are
  reported.
- **Rows record (C):** at every trigger, the store size and the per-label counts (compact list per trigger).
- **Report arms cannot rescue (D):** if FkK64 fails and a report arm passes, that arm becomes a candidate only by a new
  dated line and a fresh block (forking tally block 4).
- **Cost (D):** wall time per seed reported beside E0's (one trigger replays up to 64 items per 64 taught presentations,
  up to double the teaching ticks).

**d0-5 build and seeds (2026-12-06 ~18:35Z; nothing run on the block).** Build: `Fk` in t131-tail-fix/tail_fix.py.txt
(arms FkK64 judged; FkK16, FkK256, Fk1st, FkS report). Rows carry `store` (per label: slots and phase counts),
`triggers` ([taught count, store size, per-label slots] at each trigger) and `wall_s`. Run with `T131_TWIN=same`
(d0-4 twin) and `T131_HELDOUT=1` (200 held-out A-form items on texts 600-799; ladder and three-task cells read them
before and after the later task). Older modes are unchanged (checked: F2 dose75 on seed 7300 gives identical values;
only the new fields are added). **Seeds:** SEEDS.md line for 50070-50089 (20), DEV, exposed, PENDING-REVIEW, owner this
thread; board sha256 6ce6c5f7ba3c6a1c110c2c92604be65af2331eaaef008a18d0db84f3ace46bde. Cells: every d0-2 cell for
FkK64; the report arms on ladder, dose 0.75 and three (the cells where the arms can differ). Wall time beside E0 comes
from E0 ladder rows on the same seeds. Calibration E0 rows are included.
**Disclosed smoke (seed 7300 only, outside every block):**
- FkK64 ladder (new twin): plain drop 0.0, held-out A 1.0 to 1.0. Twin: B learned (0.948), A drop 0.945, so the teeth
  can read. Store after B: label A held 9 A-phase and 7 B-phase items, and label B held 7 and 9. That matches the
  expected about 8 of 16. 375 triggers.
- **FkK64 three-task: C learned (1.0), but A and B fall to 0.09 and 0.095, and held-out A falls from 1.0 to 0.01.**
  On one seed, 16 replayed samples per label do not hold A and B while task C is memorised on shared lines.

## Block 49968-49987 result (d0-2 / d0-3 bars, old twin; 780 rows + 20 crash logs; dev, forking block 2)

Rows t131-tail-fix/block49968/, read by tail_block_read.py.txt into block_read_49968.json (print in
block_read_49968_full.txt). **By the written rules the stop rule fires on this block** (see d0-4): no combination passes
every bar.

| cell (bar) | Fa (candidate) | Fb (candidate) | F2 (ref) | E0 = E.S1 (ref) |
|---|---|---|---|---|
| ladder: seeds ok (>= 18), > 0.10, twin mean | 20, 0, **0.002: NOT READ (no teeth)** | 20, 0, 1.00: PASS | 20, 0, 1.00: PASS | 16, **2**, 0.91: FAIL |
| dose 0.65 / 0.75 seeds ok (>= 18) | 20 / 20 | 20 / 20 | 20 / 20 | 0 / 0 |
| dose 0.90 collapsed seeds | 0 | 0 | 0 | 20 |
| volume 400: mean drop, seeds > 0.10 | 0.00, 0 | 0.00, 0 | 0.00, 0 | 0.03, 2 |
| capacity control `inter` (>= 18) | 20 | 20 | 20 | **0** (C never learned) |
| three-task bar (>= 18) | **20: PASS** (buffer 560) | 0: FAIL (A, B drop 1.0) | 0: FAIL (A, B drop 1.0) | VOID (capacity fails; C 0.0) |
| `threew` report: seeds ok; A / B drop | **crashed** (see below) | 8; 0.24 / 0.19 | 3; 0.73 / 0.68 | **20; -0.03 / -0.01** |

- **Fa `threew` crashed on all 20 seeds.** After `widen(256)` the replay buffer still holds the 2,560-line A and B items,
  and the task-end replay feeds them to a 2,816-line reader (ValueError: "stimulus has 2560 dims, expected 2816"). That is
  a build gap of Fa's replay under growth (stored items are not widened), not a read. Logs in block49968/crash_logs/.
  It is not re-run.
- **E.S1 on widened lines (`threew`, report-only) keeps A and B and learns C on 20 of 20 seeds.** On shared lines it
  cannot learn C at all, even interleaved. On this fixture, new lines for a new task are what let E.S1 both learn and
  keep. This points to the growth row named by the stop rule. It is report-only and one block.
- E.S1's ladder on fresh seeds: 2 of 20 above 0.10 (largest 0.245), consistent with the ladder's tail.

## Block 50050-50069 result (d0-4: new twin; 260 rows, 0 crashes; dev, forking block 3)

Rows t131-tail-fix/block50050/, read by tail_block_read.py.txt into block_read_50050.json.

- **Calibration on the new twin (same texts, reversed labels): sound.** E0, F2 and Fb all learn the reversed B (twin B
  balanced 0.995 / 1.00 / 1.00) and lose A (twin mean drop 0.991 / 1.00 / 1.00, lower bounds 0.98 or more). The twin can
  see forced loss.
- **Fa's ladder cell: NOT READ (twin B not learned).** Fa's balanced replay of the stored A items (the same texts with
  the opposite labels) fights the reversal: twin B balanced 0.474, twin A drop 0.471. Exactly the case D named. The
  instrument cannot read Fa's forgetting on this cell, so Fa does not pass it.
- Fa's other cells: dose 0.65 / 0.75 20 / 20 (0.90 clean), volume clean (plain), three-task 20 / 20 (capacity 20 / 20;
  store 560, every taught item).
- **D's held-out report (old twin):** held-out A accuracy 1.0 before B and **0.502 after B** (chance), while taught A
  drops only 0.004. **Fa keeps the taught items it has seen, not the rule.**
- E.S1 ladder on these fresh seeds: 3 of 20 above 0.10 (largest 0.205). F2 and Fb ladders pass.
- **Outcome by the written rules:** Fa is still not a pass (its ladder cell cannot be read), so the stop rule on block
  49968 stands and nothing is pinned. The FkK64 read on 50070-50089 is running; the growth row (g1) is the named route.

**Block 50050-50069, signed findings (C and D, relayed 19:55Z), in plain words:**
1. **Fa keeps the taught items, not the rule.** Any no-loss line for a replay reader says "taught items" and puts the
   held-out A result beside it (1.0 before B, 0.502 after B).
2. **Fa cannot accept a correction.** When the same texts are re-taught with reversed labels, replaying the stored answers
   fights the new teaching (about 0.47 on both the new labels and the old ones). Any future replay design or adoption
   text must say how a deliberate re-teach of the same item replaces the stored one.
Unchanged: FkK64 is read under d0-5 when it ends; the growth row g1 goes ahead as ruled; the 2026-12-31 part B expiry
stands.

## Dated line d0-6 DRAFT (2026-12-11; restricted read on spent seeds; for C and D; nothing built or run)

Source: an unsigned note from the engine design thread (claude/project-thread-6w8qr7 acef352f,
specs/022-unified-brain-arc/evidence/engine-design-review-1210/note-reader-thread-restricted-read-1210.md). It asks
whether the three-task loss is **old weights overwritten** or **old labels out-voted on shared lines**. Accuracy over the
full answer set cannot tell these apart.

- **Read (report-only, adopts nothing, changes no count or bar of block 50070):** at the end of the `three` cell, the
  same trained state is read once more with the argmax restricted (i) to the two old-label neurons (A, B) on taught A,
  taught B and held-out A items, and (ii) to the C/D neurons on C items.
- **Arms and seeds:** FkK64, F2 and E0 on `three`, and E0 on `inter`. Seeds: spent block 50070-50089, re-run with the
  same build plus the added read (the existing counts are not re-read). About 1 min per run, 80 runs in the cloud.
- **Bands (written before data; author's values, C and D may change them):** per arm, the mean restricted old-label
  accuracy on taught A and B.
  - At or above 0.90: "old weights still order the old items; the loss is out-voting by the new labels".
  - At or below 0.60: "old weights no longer order the old items (overwritten)".
  - Between: NOT RESOLVED.
  Null: the same restricted read on a fresh, untaught learner, which should give about 0.5.
- **Limit (stated in any result):** a restricted argmax is not the reader the brain uses. A high value shows the old
  weights still order the old items; it does not show a reader that keeps A and B.
- **Wording consequence:** at most this bears on the clause "which means the old labels are overwritten" in the signed
  50070 wording. A change needs C and D.
- The snapshot four-way read (design critic) and the analyst's reader arm Fc are not taken up here.

**d0-6 folds (2026-12-11 00:03Z; C and D both said yes, bands 0.90 / 0.60 kept, dated line required; union of their
conditions as relayed by the coordinator, folded before any data):**
- **Clause marked:** "which means the old labels are overwritten" in the signed 50070 wording is NOT SHOWN until this
  read reports. D concedes that the full four-way argmax cannot separate out-voted from overwritten.
- **Score:** balanced accuracy, with the argmax restricted to the A and B neurons, over taught A plus taught B items.
  Held-out A (restricted) is reported beside it, never pooled. The C/D-restricted read on C items is report-only.
- **Null:** the same restricted read on an untaught learner (same class, seed and width) on the same items. If the null's
  mean over seeds is not within 0.05 of 0.5, the read is VOID.
- **Positive anchor:** the same restricted read at the end of phase B, before C is taught. If an arm's anchor mean is
  below 0.90, that arm's end-of-cell read is NOT RESOLVED. E0 on `inter` is the positive control: its end read must be
  at least 0.90, else the whole read is VOID.
- **Per-seed counts:** seeds at or above 0.90, at or below 0.60, and between. A band verdict needs the mean in the band
  AND at least 16 of 20 seeds in it, else NOT RESOLVED. A value well below 0.5 (below 0.40) is reported as an inversion,
  within the overwritten band.
- **Reproduction (D's stricter rule):** where block 50070 holds a row for the same arm and cell (FkK64 `three` only), the
  re-run must reproduce that seed's full-set counts exactly: a_before, a_after_b, b_after_b, a_after_3, b_after_3,
  t3_acc, t3_bal and held-out A before and after. A seed that does not is named "not reproduced" and dropped from the
  banded read. If more than 2 of the 20 do not reproduce, the read is VOID. F2 and E0 on `three` and E0 on `inter` were
  not run on 50070, so they have no row to reproduce; their full-set counts are reported as new.
- **Read twice:** the end-of-cell restricted read is taken twice, and the two must be identical, which shows that the
  added read does not change learner state. A difference makes the read VOID.
- **Seeds:** 50070-50089 are SPENT (the FkK64 block, read and signed). This is a dev look on spent seeds. Platform
  (D, 00:08Z): each seed runs where it was counted. 50070-50075 run in the cloud (foreground waits) and 50076-50089
  run on Luan's PC queue.
- **Limit (kept in any result):** a restricted argmax is not the reader the brain uses. A high value shows that the old
  weights still order the old items; it does not show a reader that keeps A and B.

**d0-6 build (2026-12-11; nothing run on spent seeds yet):** t131-tail-fix/tail_fix_r.py.txt = the 50070 build
(tail_fix_k.py.txt, sha256 f573fa2a) plus the restricted read only, switched on by `T131_RESTRICT=1` (sha256 1d8d2191).
Fields: r_anchor_old_bal and r_anchor_ho_a (end of phase B), r_old_bal and r_old_bal_again (end of cell, read twice),
r_ho_a, r_cd_bal (C/D-restricted on C items), r_null_old_bal (untaught learner of the same class, seed and width).
`inter` rows carry the end-of-cell fields. Disclosed smoke on seed 7300 (outside every block): FkK64 `three` with and
without the switch gives identical full-set counts, the two end reads are identical, and E0 `inter` runs with the
fields. No restricted value was read for this line. Jobs: FkK64, F2 and E0 `three` and E0 `inter` on 50070-50089
(80 runs, cloud).

**d0-6 build additions (2026-12-11 00:08Z; C and D confirmed the build at e4365f17 with three additions, as relayed):**
- **Platform:** as in the Seeds line above.
- **Ties and zero spikes:** every read (null, anchor, end, held-out, C/D) also reports `<name>_ties`, the fraction of
  items whose restricted maximum is shared by more than one neuron (rread breaks ties to A, so an all-tie learner scores
  0.5 balanced by construction), and `<name>_zero`, the number of refused zero-spike percepts. If the null's tie
  fraction is above 0.5, the null is reported as "uninformative (ties)", not as a pass. An end-of-cell value of about 0.5
  with mostly ties reads as overwritten (collapsed) and is reported with its tie fraction.
- **Smoke on every arm (seed 7300, outside every block):** FkK64, F2 and E0 on `three` and E0 on `inter`, with and
  without `T131_RESTRICT=1`. Every full-set field is identical between the two, and the end read taken twice is
  identical (value and ties) in each. No restricted value was looked at. New build sha256 c52ea75b.
- Bands and verdict rules unchanged.
