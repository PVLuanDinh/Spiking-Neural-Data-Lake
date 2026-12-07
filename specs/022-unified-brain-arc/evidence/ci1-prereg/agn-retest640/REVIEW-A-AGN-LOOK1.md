# REVIEW A of RESULT-CI-IN-AGN-LOOK1-1203.md

2026-12-03. Reviewer A, design lens. Read only; nothing edited.

## VERDICT: the reading and the disposition are correct. Continuing (a) is allowed, but nothing requires it.

### The reading checks out against the frozen sec. 4
- n0 = 10 gives looks at 10, 15, 20, 25 and 30 (L = 5), so the per-look alpha is 0.01. The 98% two-sided bounds equal one-sided
  .01 bounds. Correct.
- (b) AGN - UNT is [-0.032, +0.029]. The upper bound is below MARGIN 0.05 and the lower bound is not above 0, so the futility
  rule decides it NULL. The mde of 0.040 is at or below MARGIN, so this is a powered null, not INCONCLUSIVE (P8 amendment
  item 4).
- (a) AGN - PROJ is [-0.024, +0.057]: undecided. Correct.
- Disposition: adoption is an intersection-union test, so a decided null on (b) settles NOT ADOPTED regardless of (a). CI1's
  front end is PROJ. Correct, and it matches sec. 4's "Otherwise CI1 uses PROJ".

### Stop or continue (a)?
- The frozen text says to stop "at the first look where (a) and (b) are both decided". Taken literally, (a) continues, so the
  build thread's reading is a valid one. It costs no error-rate control, because the Bonferroni alpha per look was fixed for
  all 5 looks.
- But (a) can no longer change any decision. Under intersection-union, adoption failed the moment (b) was decided. Every
  further look is report-only.
- Recommendation: let look 2 (seeds 9410-9414) finish, since it is already launched and cheap. Then stopping (a) is a valid
  choice, recorded as a disclosed, non-decision deviation: "(a) left undecided at n = 15; adoption was already settled by
  (b)". Continuing to n = 30 per the literal text is also valid. Neither path changes the disposition. Pick one, record it,
  and do not choose it after seeing look 2's number.

### Two things to fix in the result text
1. **Look 2 must not be used to redesign the re-test.** The result calls look 2 "input to the 10x re-test's design". P8
   amendment item 2 fixes the re-test as "same endpoint, bar and control" at 10x on the named axis (300 epochs). Look 2 may
   be reported, but it must not be used to change the re-test's design. Remove or reword that phrase.
2. **The NULL-RECORD must follow the P8 amendment's mechanics.** Item 1 asks for one NULL-RECORD line in an evidence file in
   the null_scale_gate format. Item 3 asks the method to leave the live path, with a dormancy EXEMPT `scale-retest` entry and
   `since=` if the per-step option lands on main, expiring before the next pushed arc. The result keeps the per-step option as
   "the method's trainer". That is fine on the branch, but if it reaches main it needs that entry or the gate reds. Name
   where the NULL-RECORD line lives.

### Notes
- AGN - ENC is reported at one-sided .05 while the decision contrasts used .01. That is fine for a report-only figure, but
  say the level beside the number (it does).
- UNT (0.4997) is above PROJ (0.4818) on the means: an untrained recurrent net reads slightly better than the projection.
  This was not a registered contrast, so it can't be claimed, but it is worth one line in the reading, because it bears on
  why (a) is close.
