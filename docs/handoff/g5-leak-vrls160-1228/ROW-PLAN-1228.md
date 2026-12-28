# The slow leak read again with the repaired reader: the counted row (G5, 2026-12-28)

r1. Text signed by B (05:08Z) and A (05:09Z) on r0 (6e57d5b1f); r1 holds only their edits. FROZEN r2: see the last section.
It answers row 3 of docs/handoff/G5-LEAK-MASK-OWED-1224.md. A pass does not turn the mask on; that needs row 2's refusals and
the owner's own yes.

## Question
With a quarter of the pool's units at decay 0.99, does `event.v3/vrls160` (the reader kept by the signed test) still gain at 64
fillers, and lose nothing at 16?

## What runs
`row.py.txt`: the practice look's script at 480 lessons. For each seed and arm the brain is killed and restarted, then taught.
Arms: base (no mask) and slow. 16 fresh seeds x 3 configs = 48 jobs, about 15 minutes in the cloud.

| Config | Problem | Role |
|---|---|---|
| gain.f64 | i.S1C0, 64 fillers | judged: gain |
| noharm.f16 | i.S1C0, 16 fillers | judged: no harm |
| shuf.f64 | i.S1C0, 64 fillers, shuffled answers | control |

## Bars (the signed row's, unchanged)
1. Slow mean at 64 fillers at least 0.90.
2. Mean gain at least 0.10.
3. One-sided sign test on the seeds that differ, p below 0.05.
4. No harm: slow mean at 16 fillers at least the lower of 0.95 and base minus 0.03. If base is below 0.90 there: NOT TESTED.
5. The control's mean is at most 0.625 in both arms, or the row is VOID.

The five come from the signed row's reader, `leak-live-pool-row/read.py.txt` under
specs/022-unified-brain-arc/evidence/g5-d1-cg-1215/ (blob e84f4f3d27c4, frozen at PR 25 commit bd4797600): SLOW_BAR, GAIN, ALPHA,
HARM with HARM_CAP, and SHUF.

Order: VOID, NOT MET (names every failing bar), UNINFORMATIVE (base at 64 fillers at 0.90 or more, fewer than 6 seeds differ, or
bar 4 not tested), MET. `read.py.txt` reads the block once. Its `--selftest` plants each fault and each verdict.

## What a verdict may say
MET: "the slow leak's gain and no-harm, on i.S1C0 with a 256-unit pool after a restart, hold for vrls160 at 480 lessons". Nothing
about other problems, larger pools, other readers or a live home. NOT MET: row 3 becomes a named failure for vrls160 and the mask
stays off wherever it is bound.

## Changes from the signed row, with the reason
- 480 lessons, not 240: PLAN-1228.md's rule, RESULT-1228.md's numbers.
- Only the reader in question runs. The other readers' reads stand as they were signed (or parked).
- No coverage script: it asks whether the row names every reader kind on main, and this row speaks for one reader.
- Item streams are compared between arms, not with the first fixture row's tree. That tie was proved once by the signed row, on
  the same problem code. Checked 2026-12-28 on this tree: all 32 streams of the signed block still hash to its pins.

## Sample size (P1)
n = 16 seeds. From the 8 practice seeds at 480 lessons: base 0.672, slow 0.965 (SD 0.054), gain 0.293 (SD 0.211), 7 up, 0 down.
With the signed row's floors (slow mean 0.949, sign share 0.9, 14 of 16 seeds differing) the chance to pass bars 1 to 3 together is
about 0.95. The chance of a false no-harm failure is below 0.001 (paired SD 0.016, times 1.353). No smaller n is proposed: 16
is the signed row's minimum. Boundary: one read, no early stop, no added seeds.

## If the run stops
- **A stop from outside** (signals 1, 2, 9 or 15, full memory or disk, a lost machine): all 48 jobs run again on the same seeds in
  a new OUT. The first folder stays unread, and the result names every start. The script's own planned kill of the child brain is
  not such a stop.
- **Anything else** (a job that ends without a row, a canary or repeat that differs) is our own error: the row is VOID and goes to
  A and B first, with no score looked at and no second start before they answer.
- No score is opened before the file DONE exists.

## Rehearsed
`row.py.txt` ran all three configs on the 8 used seeds (rows/rehearsal.jsonl): 24 of 24 ended clean, and every score at 64 and 16
fillers equals the practice look's at 480 lessons. The shuffled control read 0.504 (base) and 0.520 (slow), under its 0.625 bar.
canary/ holds the fixture seed's three rows; the run repeats them byte for byte before any block seed. `read.py.txt --selftest` passes.

## Order
1. A and B on this text. 2. The seed keeper claims 16 seeds (proposed: 261401-261416). 3. Freeze: BLOCK, SLOW_COUNT, SEEDS, PINS
and SRC_TREE filled and nothing else changed; this text names the commit beside SRC_TREE and says whether it is on main. 4. A and B sign the freeze. 5. One run, one read, both sign the result.

## Freeze (r2, 2026-12-28)
- **Block:** 261401-261416, held for this row at SEEDS.md line 270. Nothing is drawn before A and B sign this section.
- **Is the block free?** The keeper read main 0a63fdfd5, this branch, the lanes' ticket and research text files and the memory
  folders. This thread searched the heads of all 486 branches on GitHub on 2026-12-28: these seeds appear only in this plan,
  and no text or script names a range ending at 261400, 261440 to 261499 or 261500 to 261599.
  Not searched: the PC's other lanes, its binary files and its run outputs.
- **Filled:** BLOCK (row.py.txt, read.py.txt), SEEDS (run.sh.txt), SLOW_COUNT (from the mask's own seed; no brain made or taught;
  the same line gives the 8 rehearsal seeds' recorded counts), PINS and SRC_TREE.
- **SRC_TREE** e96954284f89 is `src/` at 4f9157675 (batch 14, PR 215). That commit is not on main.
- **One change beyond those five:** `read.py.txt --selftest` now empties PINS and SRC_TREE itself before it checks the "no freeze"
  refusal. Without that line it failed on the frozen file. The reading code is unchanged. Self-test passes.
