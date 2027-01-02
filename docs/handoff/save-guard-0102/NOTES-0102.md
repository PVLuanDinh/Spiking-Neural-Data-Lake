# The save guard: what the build found, 2027-01-02

Design: DESIGN-r2.md (sha 9d07c2e119e1, signed by A and B). Built on batch 32's head 9b4c30470. Tests: tests/test_save_guard.py, written first and red.

Not in the design text:
1. **The owner may leave the kept save unused** (A, 23:56Z Jan 1; B yes, 23:59Z). `set_aside` was refused for as long as the kept save had the answers, so an owner
   who doesn't want the whole home back would have had a problem that holds up every new one for good. Now the refusal says what bringing the home back would lose (days,
   lessons, newly solved problems), and `set aside c1d: I know it may stay lost, and the kept save stays unused` goes through. The row records it, and from then on the
   clean-up keeps that save too, named with its problem (`held` in `kept_save.json`), until the problem is learned again. Deleting one is the owner's own yes.
2. **A shared unit can't be damaged unseen.** Each read checks a unit against its birth row (`frozen target semantics changed`), so a turned weight stops the night by that
   name before any answer is asked. Test 7 therefore turns the running pool's input weights, A's case. A pool record that such a brain saves is refused at the next start and
   the pool is built fresh, so the try builds its pool from the seed and the journal's join rows, not from `reservoir_pool.json`.
3. **Every path that solves a problem goes through one door.** The digest is taken there, at a start, after the three corrections' rows and after `relearn`; a solved problem
   without one closes learning by name, and no test file has such a case.
4. `tests/test_old_answer_seals.py` moved a weight by 1e-12 to break a seal. The guard put it back, as it should; the test now says that an act did it.
5. The kept save's record has its date, not a night's number: a brain counts its nights anew at each start.
6. **`set_aside` saves first when the problem is still here.** Else a learner damaged since the last save would be set aside as it is, and its save would replace the good one.
7. A put-back in a save while a problem is being taught lets that problem finish its night; the next one isn't begun (E). One in the save after the night's look ends the night
   before anything new is begun. A kept save that an older build's clean-up dropped counts as none, and the row says so (E).
8. `tests/test_damaged_old_problem.py` damaged learners to show other checks. Its helper now says that an act did it, so it stands for damage that the guard doesn't see.

Limits beside the design's: a group that broke by itself is not asked in the kept save (its steps already start from the last good save); `relearn_posed` may bring a problem
back too, where it can be learned again.
