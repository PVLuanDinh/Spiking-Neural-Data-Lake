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
