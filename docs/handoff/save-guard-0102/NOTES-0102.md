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
9. A kept save whose reader answers the probe otherwise counts as "lost there too" only if it was saved by today's code; else the code may be what changed, and the owner's word is
   needed (F). The same for its saved texts: the probe doesn't run the pool's and the grown units' code (E). A problem that was refused at a start and is set aside holds the kept save too, unasked: it may have the answers, and the row says so (A).
10. Cost on the practice brain with 25 solved problems: 0.05 to 0.06 s in a save that takes 17 to 20 s; the digests at a start 0.1 to 0.2 s; asking the kept save 11 s and 43 MB
    beside the brain's 4.3 GB, so no program of its own. What doesn't fit is older: `set_aside` reads the whole posed journal (5.6 GB there), and on a machine with 16 GB that ran
    out of memory. `_posed_rows` holds every decoded row at once; the relearn thread was asked to keep them as text and decode only what is needed, one repair for both
    callers. Until it is in and measured on that brain, `set_aside` isn't used on a home of that size: the process would be killed without a save (A, B).
11. After a put-back the published map (`_ixn._g9_carriers`) is made again: another problem's lesson may have published the damaged learner there, a sleep step makes its digest from it,
    and after a crash the start would redo that sleep to another digest and close learning (C). For the same reason the first sleep on a newly published map, a step or one in stages, has the guard look at that map first (F, C): damage is then
    put back, or learning closes, before the sleep's row is in the journal. That is one more look (0.05 s with 25 problems) a published map, not a sleep step.

Limits beside the design's: a group that broke by itself is not asked in the kept save (its steps already start from the last good save); `relearn_posed` may bring a problem
back too, where it can be learned again.
After a sleep `_answers_slept` keeps the map it was checked on until the next sleep, so while awake a brain with many problems can hold a second copy of the published state in memory (A).
