# T131 growth row: new lines per new task, pre-data DRAFT g0 (2026-12-06)

Status: DRAFT for reviewers C and D. Nothing is built or run. No seed is claimed. Draft branch only. Asked for by C and
D on signing the block 49968-49987 result (PR 46 ca48070b), with their union relayed at 19:34Z.

## 0. Why (dev, not evidence)

- On shared pool lines no reader in this family both learns a new task and keeps old ones. Block 49968-49987 shows it:
  E.S1 cannot learn task C even interleaved (capacity 0/20), and F2 and Fb learn C but lose A and B (three-task 0/20).
- With 256 new lines for task C (`threew`, report-only), E.S1 learns C and keeps A and B on 20 of 20 seeds. F2 and Fb
  do this on only 3 and 8 of 20.
- **Which C task `threew` used:** the noise C (labels from the ladder's random labels, both old planted blocks noise,
  pool lines carry no planted label signal). Its 256 new lines carry a planted C/D block (0.8 / 0.2), and A and B items
  read 0 there. So in `threew` task C's whole signal sits on lines that only C uses. That is the easiest case for
  growth. Section 3 adds the harder cases (C' structured, new lines that also fire on old items).
- D's reading, for the record: F2 and E.S1 pull opposite ways. F2 fixes the lopsided-B tail but leaves A's margin thin,
  so C takes over even on new lines. E.S1 keeps a large margin, so it keeps A but has the tail.

## 1. Mechanism (one, P2)

- **Reader side:** `EventCodeLearner.widen(k)` (readout/event_code.py, this row's file, gradient row NOT_A_RULE).
  It appends k lines of weight 0 to every label neuron, so no existing drive changes. Owner: T131 (this thread).
- **Where new lines come from on the live path:** new pool units. The project's existing path for adding units to the
  pool is the join path (T117a `join_fed_unit`, owner: the join-caller thread, PR 31), and the reader-side law for joins
  is the feed-column zero-pad law (named by C and D as the precedent). Joins are off the live brain today, until the
  answers re-read names a reader (PR 31). **So this row cannot run live until the join path is live.** It is not a
  second growth mechanism. It is the reader half of the join path: widen the reader by the joined units' lines.
- **Not chosen:** grown units inside the readout (G3 one-grower, PR 23). Those add separating units on the reader's own
  inputs, not new input lines. Coordinating the choice with G3 and with G10 rung C (composition: "pick the neuron sets
  that help, grow more if the existing neurons cannot solve it", Luan 19:18Z) is open for the coordinator. Both rows
  are the same capacity-on-shared-lines finding, and P2 asks for one mechanism. Open item O1.

## 2. Live trigger and the tail

- **Trigger:** a label taught for the first time widens the reader by w lines (w fixed in the text, proposed n/8 to
  match the fixture). The new lines are the ones fed by units joined for that task.
- **The tail stays open under growth.** A lopsided later task that reuses old labels never fires the trigger, so growth
  does not touch the original tail case. This row says so plainly. The tail is answered separately by part B (E.S1 as
  built, block 49568-49967, expiry 2026-12-31), or by a later reader-rule row. Growth is not claimed as a tail fix.
- **Pairing to test (D's item 4):** E.S1 + growth is the judged pairing (it holds new labels in `threew` and keeps the
  large margin). F2 + growth is reported beside it, for D's opposite-pull reading. Ladder, dose and per-seed share bars
  apply alongside the three-task bar, so the pairing's tail is measured, not hidden.

## 3. Cells (fresh 20-seed dev block; same 4-neuron reader; d0-4 twin)

All d0-2 cells (ladder, dose 0.65 / 0.75 / 0.90, volume) unchanged, plus:

- **G1 `threew` (judged):** task C on w new lines as built (noise C on shared lines, planted C/D block on new lines).
- **G2 `threesw` (judged):** C' (structured, its own planted block built like A and B) placed on the w new lines.
  C's condition if `threew` used the noise C.
- **G3 `threewx` (judged, the hard case):** the same as G1, but the new lines also fire on old items at read time
  (A and B items carry noise 0.5 on the new lines). In the live pool a joined unit responds to old percepts too, so
  silent-for-old new lines would flatter the result.
- **Capacity on the widened form (judged before the bar):** `interw`, all three tasks interleaved from scratch on the
  widened reader. If the interleaved widened reader cannot reach the bar, the three-task bar is VOID for that cell.
- **Three-task bar:** as in d0-2 (at least 18 of 20 seeds: C balanced at least 0.90, A and B each drop at most 0.05),
  judged on G1, G2 and G3. Held-out A reported before and after task C. Wording: "taught items" (d0-5 rule).

## 4. Width rule for everything held at the old width (with reds)

- **Weights:** `widen` gives new lines weight 0 on every neuron, so every old drive is unchanged. Red (owed): drives on
  every stored percept are bit-identical before and after `widen(k)`, with the percept padded by k silent lines.
- **Stored items (replay stores, Fa's crash):** padded with silence (0.0) on the new lines, never re-encoded. Re-encoding
  through the widened pool would invent percepts that never happened (D). Red: a replay reader replays a pre-widen item
  without error, and its drive equals the padded drive.
- **Carriers:** E.S1 has no carrier yet (`state_dict` refuses). At adoption the carrier records the width and each
  widen event (line count, task label, taught count). A carrier at an older width loads by padding with silence. Red:
  save at width n, widen, load the old carrier, and every drive on padded percepts is unchanged.
- **Earlier readers' weights** (other learners reading the same pool): unchanged; they read only their own n lines
  until they widen. Red: an un-widened reader is byte-identical after another reader widens.

## 5. Scale line

- **Growth budget:** w lines per new label, so the reader grows O(labels x w), linear in new tasks. At Luan's target of
  millions of units, 10^4 labels at w = 256 is about 2.6 x 10^6 lines per label neuron. Lines are never retired (P4b).
- **Read cost:** E.S1 reads only active lines (a silent line gives no drive term), so an answer costs O(active lines), not
  O(total lines). It is bounded by how many joined units fire on a percept, not by how many exist. Weights cost
  O(labels x total lines) memory. That memory is the real price, and the adoption text states it.
- **Pool side:** the join path's own scale notes (PR 31: batched rebuild, fingerprint v5) carry the pool cost.

## 6. Carried unchanged

d0-4 teeth (same texts, reversed labels; read only where B learned), balanced B accuracy, held-out A reported, "taught
items" wording, fresh seeds for any claim, own pin, own ladder mean result, PD-P1 gate, part B on a fresh block. The E.S1
live-use block stands. Nothing is adopted.

## 7. Open for C and D

- O1: mechanism choice with G3 and G10 rung C (coordinator).
- O2: w (proposed n/8 = 256 at 2,048).
- O3: whether G3 `threewx` noise level (0.5) is the right stand-in for joined units firing on old percepts, or whether
  the row waits for real joined units (PR 31) to be live.
- O4: the fresh dev block (coordinator) and whether F2 + growth stays report-only.

## g1 (2026-12-06 ~19:50Z; C and D's "confirm with changes" on g0, relayed 19:46Z). Where g1 and g0 differ, g1 stands.

**1. Trigger (replaces section 2's trigger).**
- **Live rule:** the join commit. One reader line is added per joined unit, widened in the same sleep transaction as the
  join (D). A first-seen label is never the live rule; in g0 it was only a dev cell label.
- **Dev cells:** joins fire at one pre-named cadence standing in for sleep reviews, the same in every cell (C). A review
  happens every 1,500 taught presentations. Each review joins w/8 units, and the reader widens by w/8 lines in the same
  step. With w = 256 at 2,048 lines, that is 32 lines per review, about 256 per 200-item task (8 reviews in 12,000
  presentations). The 160-item task C gets 6 reviews, 192 lines. The cadence runs in every cell (ladder, dose, volume,
  three-task, capacity), whether or not a new label arrived.
- **w is a dev stand-in.** On the live path, w per task is whatever joins produce. Reported beside it: w = 64 (8 lines per
  review).

**2. Judged pairings (replaces section 2's pairing).** Both pairings are named now and judged: **E.S1 + growth** and
**F2 + growth**. Each must pass every bar on its own cells, with no borrowing of cells between them. The fork counts in
the block-4 forking tally and is disclosed. Reason recorded: growth adds lines at the cadence and fixes nothing about a
lopsided old-label task, so E.S1 + growth alone would fail dose by construction. F2 alone stays "fails three-task" on the
record.

**3. What the new lines carry (replaces G3's noise 0.5; both stand-ins judged, C and D's stricter union).** Every new
line has a value on every item, old and new, computed from the item's own text at read time. A joined unit responds to
old percepts too.
- **(a) Combination stand-in `wa` (C):** new line j reads s = 16 distinct pool lines (never the planted blocks), chosen by
  `random.Random(seed + 70 + j)`. It fires (1.0) when at least theta_j of them are active, else 0.0.
  - theta_j is fixed at the review that adds the line: the smallest integer whose firing rate over the items taught so
    far is at most r. The rate target r is the mean firing rate of the pool lines over the same items (rate-matched).
  - A joined unit's drive is built from existing lines plus input (D conceded on code).
- **(b) Independent pool stand-in `wb` (D):** new lines are the lines of further pools from the same `make_pool` law,
  from `pools(seed, N/256 + E)`, taking pools N/256 onward in order, 32 lines per review in line order. These are new
  independent pool units, active on every item.
- Noise 0.5 on old items stays report-only.

**4. Cells (replaces section 3's G-cells).** For each pairing and each stand-in (a, b):
- three-task with the noise C, and with C' (the structured lesson built like A and B, from `ladder3_data`);
- capacity on the widened form (all tasks interleaved, the same cadence), judged before the three-task bar;
- every d0-2 cell (ladder with the d0-4 twin, dose 0.65 / 0.75 / 0.90, volume) with the cadence on.

The three-task bar, held-out A, balanced B, "taught items" wording and teeth are unchanged. g0's G1 `threew` (planted C/D
block on new lines, silent for old items) is kept as a report-only easiest case.

**5. Re-read sentence (in every result and any adoption text):** "Real joined units need their own re-read on this row's
bars on the live join path before any live claim. This row's results are dev results on fixture stand-ins; adoption
waits for joins being on and for that re-read."

**6. Seeds and size.** One fresh 20-seed dev block (asked of the coordinator). Dev reads choose; any claim needs a sized
part B on fresh seeds.

**7. Scale line in plain words (replaces section 5's first bullet).** Every label neuron holds a weight for every line.
When lines grow with labels, weight memory is labels x total lines, so it grows with the square of the label count. At
10^4 labels with 256 lines each, that is about 2.6 x 10^6 lines and about 2.6 x 10^10 weights. Read cost stays
O(active lines), because silent lines give no drive. Lines are never retired (P4b).

**8. O1 (D's view, for the coordinator):** whatever supplies the lines (joins now, G10 rung C's "grow more" later), the
reader half is this `widen`. G3 units inside the readout are a separate question. The coordinator is checking that with
the rung C author.

**Cost estimate:** 2 pairings x 2 stand-ins x (ladder, dose x 3, volume x 3, three, three C', capacity x 2) = 44 cells
x 20 seeds = 880 runs, plus 2 report cells. Widened readers read more lines, so expect about 6-8 h at 4 processes.

## g1 build and seeds (2026-12-06 ~20:00Z; C and D confirmed g1 at 61f6f0c2 with conditions, relayed 19:56-19:57Z; nothing run on the block)

- **Seeds:** block 50090-50109 (20 seeds), DEV, exposed, owner this thread, claimed by the coordinator on the board.
  Nothing runs on it before C and D review this build.
- **Both stand-ins judged, union as written (stated so nothing is picked after the read):** C and D each named the
  other's form as the judged one, so both (a) and (b) are judged. **A pairing passes only if it passes every bar on
  both (a) and (b), never on either one alone** (C). Noise 0.5 and the planted `threew` stay report-only.
- **Stand-in (a) threshold rule (both):** each new line's threshold is set once, at the review that creates it, from the
  distinct items taught up to then (never held-out or future items), and never changed afterwards. Rows record each
  line's threshold, the review, the count of items it was set from and the rate target (`growth.line_log`).
- **Red (both):** an item's code on a line created at review r is identical at every later read. Each line's code
  over every registered item is digested at creation and re-checked at the end of the cell (`growth.codes_stable_at_end`
  in every row). The red itself is t131-tail-fix/grow_red.py.txt: stable after reviews, and one flipped grown value is
  detected. It passed on the build.
- **Build:** `Grow` mixin in tail_fix.py.txt. Readers GEa, GEb (E.S1 + growth, stand-in a / b), GF2a, GF2b (F2 + growth);
  w = 64 report forms GEa64, GEb64, GF2a64, GF2b64 (8 lines per review). New lines are appended in place to every item
  the cell reads (A, B, C, held-out) and the reader widens by the same count in the same step (weights 0). Run with
  `T131_TWIN=same T131_HELDOUT=1`.
- **Cells (judged, per reader GEa, GEb, GF2a, GF2b):** ladder (d0-4 twin), dose 0.65 / 0.75 / 0.90, volume 200 / 300 /
  400, three (noise C), threes (C'), inter, inters: 11 cells x 4 readers x 20 seeds = 880 runs. **Report:** w = 64
  readers on ladder and three (160 runs); E0 and F2 on planted `threew` (40 runs).
- **Disclosed smoke (seed 7300 only, outside every block):** GEa and GEb on the noise-C three-task cell: 22 reviews,
  704 lines grown, codes stable. A and B kept (1.0), held-out A kept (1.0), but **task C not learned (0.0) under
  either stand-in**. On one seed, E.S1 + growth with lines that are not task-specific behaves like E.S1 on shared lines
  (it never learns C). The planted `threew` result (20/20) came from new lines that carried C's label signal alone.

## g1 dated line g1-1 (2026-12-06, before any seed of block 50090-50109; C and D confirmed the build, relayed 20:01Z)

- **Red (D), built:** `setup_growth` asserts that every registered item has the base width (`len(o) == N`), and every
  review asserts that at least one taught item exists. Both are in grow_red.py.txt, and both fire as written.
- **Report-only selected-lines cell (D), named here before the read:** readers GEs (E.S1 + selected lines) and GF2s
  (F2 + selected lines), 32 slots per review.
  - Candidates are drawn as in stand-in (a): 16 pool lines, rate-matched threshold set once. Their own rng stream is
    seed + 70 + 100,000 + candidate index.
  - A candidate is kept only if its rate on the newest label's taught items differs from its rate on the other taught
    items by at least **0.10**. That gap is computed only from items taught up to that review.
  - At most 64 candidates are tried per slot. A slot with no qualifying candidate is left empty and logged as skipped.
  - Cells: three, threes, inter and inters, on 20 seeds each, for 160 runs.
  - **This cell is report-only. It cannot rescue a fail of any judged pairing.**
- **Pre-written readings (C):**
  - If inters passes while GE learns no C, the limit is E.S1's surplus margin on old labels drowning a new label, not
    line capacity. In that case F2 + growth is the real candidate.
  - If inters fails, generic grown lines add no usable capacity on this fixture, and what makes a line task-specific is
    the join rule's job.
- **Result wording (D), carried into every result note:** "The judged stand-ins add lines without selection. A fail on
  (a) or (b) does not show that real, selected joins fail. That needs the live re-read."
