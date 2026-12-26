# The repaired vrls: the same reader, started at P = I/160 (`event.v3/vrls160`, design r0, T131, 2026-12-26)

DRAFT for A and B, by their joint ruling of 10:44Z. No code is written and no fresh seed is claimed. Order: this design; then the code, off by default, read by
C and D; then the fresh test's plan, signed; only then seeds. Parent design: `ONLINE-RIDGE-READ-R1-DESIGN-1221.md`; everything it says holds unless named here.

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

The other five problems are at 96 for all three from 100 lessons on. **Any text that recommends this reader says that it learns f16 more slowly.** The other way round, the
ridge is fixed, so its share fades as lessons grow. At c1d's cap of 12,800 lessons it is an eighth of its share at 1,600; no refit of 160 has been made there.

## The code
- `readout/online_ridge.py`: a class constant `P0 = 1.0` on `VrlsLearner`, used in two places (the start of `p` and the zero-lesson check of a saved block), and
  `class Vrls160Learner(VrlsLearner)` with `CODE_RULE = "event.v3/vrls160"` and `P0 = 1 / 160`. Multiplying the identity by 1.0 changes no bit, so today's
  reader keeps its exact numbers. 1/160 is not exact in binary; it is one fixed float64, and P stays exactly symmetric.
- `readout/posed_problem.py`: the new code joins `READER_CODES` (one tick) and the class table in `_reader_learner`. The six places that compare with
  `READER_CODE_VRLS` (digest, bind, `reader_d1`, mask, percept, emission) ask for membership in one tuple, `VRLS_CODES`.
- `readout/interaction_learning.py`: `widen_lines` refuses both codes.
- `engine/brain.py`: no logic. The live refusal `READER_CODE_LIVE` already covers any `reader_code`; its message gains the new name.
- No default changes and no caller is added. The reader is dormant (P3): expiry 2027-02-28 or the fresh block's verdict, whichever comes first.
- `online_ridge.py`, `posed_problem.py` and `interaction_learning.py` are in the posed source receipt, so posed carriers saved before the landing are a code
  crossing, as after every edit there.

## What a restart carries
The same block as today: P, W, mean, m2 and the lesson counts, 1.53 MB of JSON at 256 lines. The start is not saved, because after the first lesson it is inside P. It is
bound by the reader's code in the bind row and by the class name in the saved learner, so one form's state must be refused by the other (red 4).
State still grows with the square of the pool, and the parent design's bounded-pool limit stands.

## Failing tests first
1. The learner equals a plain numpy ridge recursion started at I/160 (P and W within 1e-10), and the closed-form solve with ridge 160 gives the same answers.
2. Today's reader is bit-equal to its pins: the A/B script of r1 (`vrls-r1/ab.py.txt`), 0 differences.
3. A bound `event.v3/vrls160` actor reads, teaches and survives a real restart with bit-equal scores.
4. A saved vrls learner is refused by a vrls160 learner, and the reverse; a saved zero-lesson block with the wrong start is refused.
5. Bind refusals (`reader_teach`, band, arm, delay), partial mask, `reader_d1`, `widen_lines` and the live home refuse the new code as they refuse the old one.
6. The behaviour digest differs between the two codes, and an edited `P0` restores as `G9_BEHAVIOUR_CHANGED`.
7. The no-caller test (red 16) also sees the new name; its pinned counts are re-pinned with a dated line.
8. On spent seeds, the real code gives the refit's answers at 160: c1d and f16, seeds 261200-261207, all held answers.

## One form stays (P2)
The two forms exist side by side only until the fresh block's verdict. If vrls160 passes, it replaces today's vrls and the old form is deleted with its test forms, once no
plan row's result reads through it (today: G5's leak row). If it does not pass, vrls160 is deleted. Either way the tuple `VRLS_CODES` goes.

## The fresh test, in outline (its own plan follows the code; nothing here is signed)
- Arms: vrls160 as real code on every judged job, ticks4, and today's vrls, which may be refitted from vrls160's own recorded percepts. Vrls160's refit must agree with the
  real code on every job.
- All eight problems at 1,600 lessons, 20 texts a seed on c1d, the signed rule's bars ("no worse": at most 12 of 96 seeds lost; c1d margin 0.05). Every arm is also read at 200
  and 400 lessons, report only.
- First sizing, to be redone in the plan: with 96 seeds and 20 texts, the c1d test against ticks4 passes about 0.99 of the time if the two are equal and
  about 0.95 if vrls160 is 0.01 behind (SD 0.09). On f16 it passes 0.99 of the time at a true loss of 6% of seeds.
- The choice of reader falls due 2027-02-28.
