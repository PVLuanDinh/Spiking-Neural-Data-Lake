# G10: seeds for 84 exam starts (r2, 2026-12-28, for A and B)
Owed by `g10-grown-set-practice-PLAN-1224.md`, section 6: the exam needs about 85 to 101 brains, but growth places neurons only from seeds 9000 to 9999, 15 in a row for each run, so at most 66 runs fit. Text only, nothing run. r1's way (all starts place their neurons from the same used seeds) is now the way to fall back on, part B. A and B asked for this order at 10:23Z.

# Part A. The way to go

## 1. In short
**The exam takes 101 seeds from the new block for growth tests, 832000 to 879999, every 64th number.** That block is proposed in `g3-growth-seed-block-PROPOSAL-1228.md` (PR 266): 648 clean seeds, each with 64 placing numbers of its own. A and B said yes to it at 10:16Z, as long as the keeper's search of the PC folders finds nothing in the range.
- **Each start has one seed for everything,** as in the practice runs, and its own places. The starts share nothing.
- No new setting of ours, and no comparison run. 547 clean seeds stay for G3's tests.

## 2. How many batches a problem can need
The budget is 135 neurons for one problem, born nine at a time: **15 batches at most,** eleven at once and up to four later. The limit is 64. The count starts again for each problem, so the neurons of all problems in one brain are drawn at the same places. That is allowed only where no answer, wiring or choice reads a place, a depth or a layer (A, 10:16Z). The exam has none; part B, section 1, says what was read.

## 3. How many seeds
| Solved per try | Starts to claim for 84 full ones, chance .99 (nine tries) |
|---|---|
| .70 | 101 |
| .90 | 85 |

Ten of ten first tries were good on the ten practice seeds, a result that is still held, so no number is chosen from it here. Claim 101, open them in order, and stop at 84 full starts. The rest stay unopened and are given back.

**"Full" is settled before the new problem's first try,** from the five earlier problems alone. So the stop can't depend on a result (A).

## 4. Before the claim
1. The keeper's search closes with nothing found, and PR 266 is on main. It lands only after the growth confirmation's last seed. The exam waits for the set grant and the owner's budget anyway.
   **Dated line, 2026-12-30:** "on main" is dropped for the exam (A, B). It runs on tree 5db2dd819, whose block D confirmed as the same as PR 306's. The search is closed with nothing found.
2. G3's thread has agreed (11:22Z): the exam takes the last 101 clean seeds, 872640 to 879936, listed in `g3/growth-seed-block-1228/g10-last-101.txt` (a5607646d1b3). Its text names this exam as a user (PR 266, 300fdd5cd). Neither side takes from the other's share without a dated line there.
3. **The exam's program is shown to accept such a seed,** from the pose to a restart, on the block's own test seed 832000 (B). `teach` takes the block by name (draft PR 268), and a restart must name the same one.
4. The owner's yes to the exam's size and cost.

# Part B. If the search closes the block
Signed by A for that case (10:23Z). B's answers for that case are in, with two changes.

## 1. Why places don't matter here
Read in the code of 4f9157675:
- `make_admission` draws a label for each new unit: its place, its layer, its region. The label goes into the birth row of the record.
- What a reader and a trial copy hold of a unit is its input weights, threshold, window, sign, outputs and links. No place is among them. Wiring from the pool, the word places a unit hears and the lesson orders use the run seed.
- The code that does read a place is not in these runs: links between grown units, the brain map's drawing, and the percept grower's labels.

## 2. What would be done
- Each start gets its own run seed from 880000 to 880999, G10's block. All starts place their neurons from the used seeds 9000 to 9014, by a new setting of the shared home, `place_seed`, off by default.
- **Shown first, on grown sets:** 9030 with its second problem up to that problem's first growth (B), once as it is and once with the shared placing seed. Every row, weight and unit must be equal except the places, and the places must differ. If anything else differs, this way falls too.
- One brain is enough for that beside a pinned test: neither the saved reader nor the trial copy holds a field of the label (B).
