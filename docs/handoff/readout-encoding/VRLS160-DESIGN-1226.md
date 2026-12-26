# The repaired vrls: the same reader, started at P = I/160 (`event.v3/vrls160`, design r1, T131, 2026-12-26)

r1 folds A's and B's reads of r0 (10:46Z): one form edited in place on a draft branch, no second class. **B signs with these changes in; A signs with these changes in**
(A 10:46Z, unless B preferred two forms; B moved to A's form, 10:46Z). No fresh seed is claimed. Order: the failing tests and the code on a draft branch, read by C and D; then
the fresh test's plan, signed; only then seeds. Parent design: `ONLINE-RIDGE-READ-R1-DESIGN-1221.md`; everything it says holds unless named here.

## The change: one constant
today's vrls starts its recursion at P = I, a ridge of 1 that 1,600 lessons drown, so it learns the taught texts by heart and slips on new ones
(`VRLS-C1D-LOOK-RESULT-1226.md`). The repaired reader starts at **P = I/160**, a ridge of 160. Same percept, statistics, recursion, answer rule, refusals and state.

## How 160 was chosen, disclosed
- The signed plan judged only 1,600 and allowed no second value. 1,600 lost 6 of 96 seeds on f16, and the reading was "to A and B" (`VRLS-START-KEEP-RESULT-1226.md`).
- **A and B then lifted their own "no second value" line and took 160 after seeing its scores.** Why: on c1d's 12 held texts, minus ticks4, today's start is at
  -0.026, 160 at +0.020 and 1,600 at +0.034, so 160 already closes the gap; and it loses no seed on f16. A also refitted 16 and 500, and B 400.
- **No other value is tried after this, whatever a fresh block says.**
- So the refits claim nothing for 160. Only a fresh block under its own signed plan counts.

## The known cost: it learns the hard problems more slowly
Seeds solved of 96, today's start / 160 / 1,600 (B's refits on spent seeds, `reviews-b/vrls-start-lessons-1226.*`, recounted here):

| Lessons | f16 | ii.xor |
|---|---|---|
| 100 | 22 / 13 / 4 | 96 / 91 / 91 |
| 200 | 94 / 50 / 19 | 96 / 92 / 91 |
| 400 | 96 / 90 / 54 | 96 / 96 / 91 |
| 800 | 96 / 96 / 79 | 96 / 96 / 94 |
| 1,600 | 96 / 96 / 90 | 96 / 96 / 96 |

The other five problems are at 96 for all three from 100 lessons on. **Any text that recommends this reader says that it learns f16 more slowly and, below 400 lessons, ii.xor too.**

The ridge is fixed, so its share fades as lessons grow. B's refit of c1d on the same spent seeds, share of the 20 new texts right, first half / second half
(`reviews-b/vrls-start160-c1d-lessons-1226.*`, recounted here; exploratory, it claims nothing):

| Lessons | today's start | start 160 |
|---|---|---|
| 64 | .897 / .925 | .956 / .964 |
| 160 | .897 / .921 | .955 / .967 |
| 400 | .897 / .916 | .948 / .960 |
| 1,600 | .896 / .916 | .943 / .951 |
| 12,800 | .897 / .915 | .938 / .947 |

So the gain shrinks slowly, and at c1d's cap of 12,800 lessons it is still there.

## The code: today's vrls, edited in place on a draft branch
One reader, one class, one code name. Main keeps today's vrls untouched until the fresh block's verdict; the block runs at the draft branch's pinned head.
- `readout/online_ridge.py`: a module constant `P0 = 1 / 160`, used in the two places that now say the identity (the start of `p`, and the zero-lesson check of a saved
  block), and `CODE_RULE = "event.v3/vrls160"`. 1/160 is not exact in binary; it is one fixed float64, and P stays exactly symmetric.
- `readout/posed_problem.py`: `READER_CODE_VRLS = "event.v3/vrls160"` and the one message that spells the name. Its six comparisons follow the constant.
- `readout/interaction_learning.py`: the name in `widen_lines`. `engine/brain.py`: the name in the message of `READER_CODE_LIVE`. No logic changes in either.
- The old name `event.v3/vrls` leaves the branch, so a bind row that carries it is refused as an unknown reader code.
- No default changes and no caller is added. The reader stays dormant (P3), expiry 2027-02-28.
- These files are in the posed source receipt, so when the change lands, posed carriers saved before it are a code crossing, as after every edit there.

## What a restart carries
The same block as today: P, W, mean, m2 and the lesson counts, 1.53 MB of JSON at 256 lines. The start is not saved, because after the first lesson it is inside P. The class
name does not change, so what tells an old saved vrls from the new one is **the reader code in its bind row**: a home bound with `event.v3/vrls` is refused (test 3):
its bind row fails its own check and the home's whole learner replay stops, writer closed, nothing overwritten (D tried it with a home saved by the old code). **A kept home under
the old name is read only with the old commit.** A saved block is checked too: a teach only lowers P's diagonal, so an entry above 1/160 is refused (D's change). That
second check fades: after some hundreds of lessons an old block can pass it (C). The bind row's code stays the guard.
State still grows with the square of the pool, and the parent design's bounded-pool limit stands.

## Failing tests first
In the suite (fast; fixture seeds only):
1. The learner equals a plain numpy ridge recursion started at I/160 (P and W within 1e-10), and the closed-form solve with ridge 160 gives the same scores.
2. A fresh learner's saved zero-lesson block carries P = I/160 and restores; the same block with P = I is refused, and so is a block taught from P = I (D).
3. A home bound with the old code `event.v3/vrls` is refused at restore, and a new bind with it is refused.
4. All of today's vrls tests (restart twin, bind refusals, mask, `reader_d1`, `widen_lines`, live refusal, digest, no caller) hold under the new name, with the pinned counts
   and numbers re-pinned by a dated line where the start or the name moves them.

Once by script, before the block, rows kept (about 20 minutes): **the real code gives the refit's answers at 160** on c1d and f16 for the spent seeds 261200-261207, every held answer.

## One form stays (P2)
- **Passes:** it replaces today's vrls. The small diff of the draft branch lands and the old start and name are gone from main. That landing adds a dated line to G5's
  leak row: it was read with `event.v3/vrls` at its own commit.
- **Shown worse:** the draft branch is closed; main never carried it.
- **Anything else** (INCONCLUSIVE, or the gain over today's vrls not shown): nothing is deleted (P8 item 4), and the choice goes back to A and B with a date.

## The fresh test, in outline (its own plan follows the code; nothing here is signed)
- Arms: the repaired vrls as real code on every judged job, ticks4, and today's vrls refitted from the repaired reader's own recorded percepts. The repaired reader's refit
  must agree with its real code on every job.
- All eight problems at 1,600 lessons, 20 texts a seed on c1d, the signed rule's bars ("no worse": at most 12 of 96 seeds lost; c1d margin 0.05). Every arm is also read at 200
  and 400 lessons, report only. No arm at 12,800.
- **To replace today's vrls it must also show the gain** (B): c1d minus today's vrls on the 20 texts, lower one-sided 95% bound above 0. If not shown, the choice comes to A and B
  before anything is deleted.
- First sizing, to be redone in the plan **for all bars together, not c1d alone** (A): with 96 seeds and 20 texts, the c1d test against ticks4 passes about 0.99 of the time if
  the two are equal and about 0.95 if the repaired reader is 0.01 behind (SD 0.09). On f16 it passes 0.99 of the time at a true loss of 6% of seeds.
- The choice of reader falls due 2027-02-28.
