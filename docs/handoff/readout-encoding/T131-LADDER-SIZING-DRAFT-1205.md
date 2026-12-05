# T131 width ladder: dated sizing line, DRAFT d0 (2026-12-05), not frozen

UNCERTIFIED draft (PR 46, branch claude/project-thread-6ycc2d), not to merge. This is the "dated pre-data line" that
section 5 of T131-CONFIRMATORY-PREREG-DRAFT-1205.md (frozen at b34a8360) requires before the ladder runs. No fresh seed
has been read. Reviewers C and D expect different things, so each point below states both readings and the settlement
this draft proposes. They rule on the draft. Any live use of the event code stays Luan's own yes.

## 1. Rungs

- D: 256 (re-run as the paired anchor), 1,024 and 2,560 (the P8 10x size).
- C: measure R's cost at 16,384 first, and run 131,072 only if the cost fits.
- Frozen text: 256, 2,048 and 16,384 as the minimum, and 131,072 if the runner reaches it.
- **Settlement: 256, 2,048 and 16,384, as frozen.** 16,384 is 64 times 256, so it already covers D's 10x size, and
  dropping a frozen rung would need an amendment. 256 is re-run on the ladder's own seeds as the paired anchor (D).
- **131,072 does not run (C's cost test, measured).** On smoke seed 7300 (not exposed, not in any block), with 1,200
  presentations plus reads at 16,384, R took 41 s and E.S1 11 s. Scaled to the full cell (about 25,000 presentations
  plus reads), one seed costs about 7.3 minutes for R and 1.9 for E.S1 at 16,384, and about 10.5 minutes over all
  three rungs. 131,072 is about 8 times wider, which puts R near an hour per seed and about 60 hours or more for one
  block at 3 processes. By the frozen text, the claim then binds to 16,384.
- Features are cheap: 64 pools by 400 texts takes 9 s.

## 2. The cell: task data, which the frozen text leaves open

The frozen text says "split the fixture items into task A and task B (same labels, other items)". As built, this
draft defines that split as follows (`ladder_data` in instruments/readout_contest.py):

- Task A is the 400 pool items 0-199 and task B is items 200-399. Both use labels A/B.
- In front of the pool lines sit two planted blocks of n/8 lines each.
  - Block 1 carries the label for A items (0.8 / 0.2, as in the gate data) and is noise (0.5) for B items.
  - Block 2 is the reverse.
  - The pool lines are shared, so teaching B moves lines that A reads. Plain "other items with the same planted lines"
    would only re-teach A and could show no forgetting by construction.
- Teach A for 60 epochs, then read A on its taught items. The never-forget question (P4b) is about what was taught.
- Teach B, then read A after 5, 25 and 60 epochs of B. Drop = A before minus A after.
  - B is taught in nested steps on one learner. A red test (tests/test_event_code.py) shows this is bit-identical to
    deep copies taught each length from the same state. It saves a third of B's cost.
  - B's own accuracy is reported, because a reader that never learns B is not interfered with.
- C's ratio inputs are recorded per rung: the own-target drive change per lesson on the last A epoch, and the median
  winning margin on A's items.
- **Floor risk, named in advance.** A reader near chance on A has nothing to lose, so its drop sits near zero and the
  bar then compares E.S1 against a reader with no room to fall. On the smoke seed after 3 epochs, R read A at 0.585
  and E.S1 at 0.93-0.96. **Rule: if R's mean A-before at any rung in the pilot is below 0.70, this text returns to C
  and D before any block is asked.** The bar stays the raw drop as frozen.

## 3. Sizing basis

- D: per-bar power 0.9 at the largest primary SD, 0.187 times 1.25 = 0.234, giving about 190 seeds in one block of 192
  reused across rungs.
- C: the primary's SDs measure accuracy differences, not drop differences, so plan on 0.25 unless a pilot measures it.
  Nine bars (3 rungs by 3 B lengths) at joint power 0.80 need about 330 seeds, in one block reused across rungs.
- **Settlement: C's rule, because it is the primary's own rule** (section 4: joint power 0.80 over every bar,
  t-based, one-sided alpha 0.05, margin 0.05, true difference 0).
  - Planning SD = the larger of 0.25 and 1.25 times the largest pilot SD over the nine bars.
  - Per-bar power 0.8^(1/9) = 0.976. Computed n (t-based):

| planning SD | D's rule (per bar 0.9) | this draft (joint 0.80, 9 bars) |
|---|---|---|
| 0.234 | 189 | 288 |
| 0.25 | 216 | 329 |
| 0.30 | 310 | 473 |

- At SD 0.25 the block is **330 seeds**, about 19 hours at 3 processes. Each run is one seed per process, so no command
  nears the 2-hour limit.
- **Cap: if the pilot puts n above 480, the text returns to C and D** rather than growing the block.
- One block, reused across all rungs and both readers, read paired. One read after every seed has exited. Attempt
  markers as in the primary; a crash is VOID, and the read is VOID if more than 5% of seeds crash.

## 4. The trend rules: what they can decide (please confirm this reading)

Under the frozen claim binding ("bound to the largest rung passed; any wider live use needs its own rung"):

- Rule 1 (D) failing removes widths above the top rung, which the binding already removes.
- Rule 2 (C) failing removes widths above the largest rung passed, which is again the binding.
- So neither rule changes the decision at or below 16,384. **This draft sizes no seeds for them.** Both are read once
  with their pre-written statistics and reported.
- Rule 1 has very little power at this size. The per-seed slope over log2 widths 8, 11 and 14 has SD of about
  s / sqrt(18), which is 0.059 at s = 0.25 if the rungs were independent. An upper bound of 0.05 / 12 per doubling at
  power 0.9 would then need about 1,700 seeds.
- So a rule 1 pass at 330 seeds is unlikely, and in any case it could not license extrapolation. If C and D meant a
  trend pass to license widths above the top rung, that needs its own text, more rungs or about 1,700 seeds.

## 5. Dev pilot (both reviewers asked for one; it runs only on their ruling)

- Seeds: the 34 exposed seeds, 48282-48291 and 48689-48712, all already spent. No fresh seed is read. The runner
  refuses any other seed (red test).
- Cell: all three rungs and both readers, the full schedule (A 60 epochs, B 5/25/60). About 2 hours at 3 processes,
  in two waves.
- Reports, for planning only (no bar is judged on exposed seeds):
  - the SD of d = (E.S1 drop minus R drop) per bar;
  - the SD of the per-seed slope;
  - mean drops, R's and E.S1's A-before, and B accuracy;
  - seconds per cell.
- Commands: `python -m snn_data_lake.instruments.readout_contest ladderpilot OUTDIR SEED` per seed, then
  `ladderpilotread OUTDIR`.
- After the pilot, the dated line writes the planning SD and n into section 5. Then the coordinator claims the
  block, the runner's `ladder` mode is built with its own pin and goes to build review, and then the seeds run with
  one read.

## 6. Unchanged

- The bar per rung and length: the one-sided 95% upper bound of mean (E.S1 drop minus R drop) is at most 0.05.
- The claim binds to the largest rung passed.
- No live use until the ladder passes and Luan says yes.
- The runner hash moves with the pilot modes (the CONF-RUNNER-PIN rows keep their own hash in all 320 files).

## 7. Dated pre-data conditions (2026-12-05 21:00Z, reviewers C and D; written before the pilot runs)

C and D confirmed d0 as drafted, including both trend rules as report-only. Any extrapolation above the top rung
needs its own text, and any wider live width needs its own rung (C). Their conditions:

1. **(C) B must be learned.** A cell (rung, length) counts only if E.S1's B accuracy at that length is at least R's
   minus 0.05. Otherwise the cell reads "NOT READ (B not learned)" and that rung does not pass.
2. **(D) Teeth rule, beside the floor rule.** Each planted block is n/8 lines, which is 2,048 lines per task at
   16,384, disjoint between tasks. So wide rungs may show near-zero drops for both readers by construction.
   - In the pilot: if R's mean drop at B60 is below 0.05 at a rung, that rung has no teeth. The text then returns to
     C and D (a smaller planted block, or a k that does not grow with n) before any sizing.
   - In the block result: a passed rung where R's mean drop at B60 is below 0.05 is named "no teeth".
   - If the floor rule (section 2) or the teeth rule fires in the pilot, the pilot table goes to C and D and work
     stops there.
3. **(C) Running in pieces.**
   - One seed per process, with an attempt marker written before anything is computed.
   - A driver skips seeds that have exited, so each piece stays under 2 hours (cloud background commands are killed
     at 2 hours).
   - A seed cut off by the piece limit, or by the container, is re-run from the start, and its partial output is
     discarded. The cut-off is recorded beside the seed.
   - The 5% crash rule counts only real faults (a Python exception inside the seed), not cut-offs.
4. **(D) Pilot rows** record the reader sha256 beside REFUSED, and are written with mode "x" (no overwrite). Built
   in this commit; the pilot read also prints the floor, teeth and B-learned inputs per rung.
