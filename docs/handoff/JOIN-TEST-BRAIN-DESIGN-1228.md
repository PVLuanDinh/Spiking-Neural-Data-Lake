# Joining grown neurons to the shared pool in test brains (T117a design, r1, 2026-12-28)

For reviewers A and B. Not signed. Test brains (scratch homes) only: nothing here joins in the live brain, and the first
live join stays Luan's own yes after a sized comparison (closing note of 2026-12-23, `JOIN-CONTRAST-PREREG-DRAFT-1205.md`).
All figures below are looks on practice seeds, never evidence. Scripts and logs: `/mnt/project-files/join-1228/`.

## 1. The four blockers of December 17, checked again

| Blocker | Today |
|---|---|
| No sleep review keeps a taught unit, so nothing says when to join | Stands for live use. For test brains section 3.2 gives a moment that needs no review. |
| A join waits while any posed reader is unsolved | Stands (`R2_LIVE` is off). A problem that ended unsolved keeps its reader open, so in that brain joins wait for good. |
| No taught unit solves anything | **Out of date.** Practice seed 9968: a problem learned with 99 grown units has 0 of 96 kept questions wrong, and 40 of 96 when the units' feed is set to zero. (I do not lean on G3's 80-brain pass: its driver gave units a zero feed.) |
| Growth refused on the live home; feed columns zero | The first half stands and is right. The second is out of date (law v3, scratch homes). |

## 2. Three new findings

I joined nine units in a small test brain through `change_reservoir`. It worked, the solved problem's 24 answers stayed the
same, and all of it survived a restart. But:

1. **The unit that joins is not the unit that was grown.** The encoder row rule (`inherited_encoder_row`: scale to the born rows'
   mean length) drops the unit's threshold and the pool's input gain of 4. A grown unit fires when two certain words are both
   there. The joined one also fires for either word alone. Over 99 units and 80 sentences: grown units fire on 8.8% of them, joined ones on
   58.9%, and none of the 99 matches. With the row `w x THR / (threshold x g)` all 99 match on every sentence. The
   same row matched all 9 units on all 704 sentences on each of the seeds 9900, 9901 and 9902 (real units, scripted exams).
2. **No new problem can be posed on a pool that has grown.** `bind` and the factory want exactly 256 rows
   (`G9_POOL256_WIDTH`), and a reader has exactly 256 lines. So today a joined unit has no listener at all: re-pointing is off,
   solved readers keep their lines, and new readers are refused.
3. **The planned handover would break the solved problem.** The join returns a feed without the unit's column. Nobody
   carries that back to the actor, so the unit now works in two places. If it were carried back, 40 of 96 answers go wrong.

## 3. The design

1. **Exact row.** Replace the row rule by `w_in x THR / (threshold x g)`, padded with zeros as now. The old rule is deleted (P2).
   Closed harm and dose reads used other rows, so they do not cover this one; section 4 reads harm again.
2. **When and which.** Right after a problem is solved and the brain saved, before the next pose, as one `change_reservoir`
   step with `join_sleep_batch`. One unit per distinct input (same `w_in / threshold`), the lowest unit id. The 99 units above hold
   only 12 distinct inputs, and equal inputs give equal lines. An input that already has a live joined unit does not
   join again. Skipped units are named in the result. A brain with an unsolved reader joins nothing and says so.
3. **The feed column stays** with the solved problem. This replaces "one identity, one path" for test brains: the unit is one
   record in the lake, heard by its own problem through its column and by later problems through its pool line. Its own
   problem never gets the line (already so: R1, R3).
4. **A new reader is born with the pool's lines:** the 256 born ones, then each live joined unit, by unit id, fixed at the pose and
   written in the bind row. An open reader still never widens (`R2_LIVE` untouched). Feed columns are drawn on the born 256 rows and drive only
   those, so a brain with and without joins gives its later units the same columns.
5. **Checks at admission.**
   - *A grown unit enters its problem* (the owed line of 2026-12-05): the feed law's stored size and fingerprint must be the
     pool's at that moment, not only at the bind. Else `FEED_LAW_POOL`, before any birth is installed.
   - *A unit enters the pool:* on the staged copy, from rest, (a) the joined unit fires on exactly the taught sentences the
     grown unit fires on, (b) every born line is unchanged on them, (c) every solved reader keeps every right answer (built).
     Any miss writes a `join_hold` row with its reason and changes nothing.
6. **Limits kept:** 1,024 units, coin off, no leave in this test, one turn per question. Joining is an argument, off by default,
   refused on the live home, with an expiry of 2027-02-28.

## 4. The test

**Why expect anything.** A look at seed 9968 with a stand-in reader (a plain perceptron, not the brain's), trained on 128 sentences of a
second problem, no new units. Kept questions wrong, of 96:

| Second problem | No join | 12 joined, exact row | 12 joined, old row | 12 joined, inputs shuffled |
|---|---|---|---|---|
| same kind (t6.q3.5) | 27 | 1 | 3 | 28 |
| same kind (t17.q3.0) | 26 | 1 | 1 | 26 |
| other kind (t1.p5.4) | 32 | 27 | 28 | 30 |
| other kind (t2.q4.3) | 25 | 30 | 28 | 25 |
| other kind (t5.p3.1) | 28 | 28 | 26 | 28 |

So a later problem that needs the same word pairs may need no growth, and others gain nothing. The old row does nearly as well here:
the exact row is chosen because the joined unit should be the judged one, not because it helped more.

**Practice run.** Four exposed seeds (9968, 9000, 9015, 9030), settings exam.v2, column.v2, floor99.v1. Each brain learns one problem, is
saved, and its home is copied, so all arms start from the same bytes. Then a second problem of the same kind and one
of another kind, each on its own copy:
- **KEEP**: no join. **JOIN**: section 3. **SHUFFLED**: the same joins with each row's 52 inputs permuted (check 5a off, named in the row).

**Read, fixed now.** Main: the same-kind problem passes its exam before any new unit is grown (growth starts only after four failed
exams). *Go on* if JOIN does so in at least 3 of 4 brains, and KEEP and SHUFFLED in at most 1 each. *Stop* if a first
problem has any changed answer after the joins or after a restart, or if the other-kind problem fails under JOIN where KEEP solves it. Anything else goes to A and B.
Always reported: kept questions wrong, units grown, attempts, joins made and held, core-minutes.

**Cost.** About 0.3 to 0.6 core-hours for a first problem (measured in the 25-problem run). With six second problems a brain I
estimate 10 to 20 core-hours in all, checked after the first brain; past 20 I stop and ask.

**What a pass would not show.** Same-kind problems need exactly the same word pairs, so this is use of a ready part, not
general transfer. The brain does not work out which problem is which. Nothing is shown about the waking brain, where a joined unit
hears other inputs and earlier ticks. The counted comparison needs its own sized text and unused seeds.

## 5. Same job as G10's given sets

G10's step gives an old problem's units to a new problem's reader through their feed columns (29 of 30 covered problems
solved). That is the same job (P2), so only one may go live. Differences: a given set must be picked, and six sets together crowd
the 256 lines; a joined unit needs no picking and takes a line of its own, but the pool has 768 places left. I propose no
choice now: if the practice run says go on, the counted text compares the two on the same brains.

## 6. For A and B to decide

1. The exact row instead of the r3 point 5 rule?
2. The feed column stays with its problem (test brains)?
3. Join at the solve in test brains, while the live rule stays "first sleep that keeps the unit"?
4. New readers born with the joined lines, while open readers still never widen?
5. The practice run and its rule in section 4?

## 7. Who touches what

This thread: `feed_readout.py`, the bind and admit checks in `growth_loop.py`, reader birth width in `posed_problem.py`, an optional step in
`instruments/shared_home.py`; tests first, on top of PR 223. G3 is asked before `growth_loop.py` moves, and G10 is told
that `shared_home.py` changes. The engine thread keeps the widening rule for open coded readers and the one-pass restart
for records with leaves; neither is needed here.
