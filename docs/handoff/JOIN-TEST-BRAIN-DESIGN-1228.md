# Joining grown neurons to the shared pool in test brains (T117a design, r2, 2026-12-28)

**Closed on 2026-12-28 for a second problem: section 10.** Sections 1 to 9 are the design as it was run.

Signed by A (03:10Z) and B (03:13Z) on r1 (sha 468ab29e7396) with the changes listed in section 8, all made here. Test brains (scratch homes) only: nothing here joins in the live brain, and the first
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

1. **Exact row.** Replace the row rule by `w_in x THR / (threshold x g)`, padded with zeros as now. The old rule is deleted (P2);
   the exact row replaces r3 point 5 of `JOIN-CALLER-DESIGN-1205.md`. The match holds for one tick from rest only. With the leak of 0.9, a second tick lets
   either word alone fire the unit, so no carried state and no second turn is covered; harm is read again for those before anything live.
   Closed harm and dose reads used other rows, so they do not cover this one; section 4 reads harm again.
2. **When and which.** Right after a problem is solved and the brain saved, before the next pose, as one `change_reservoir`
   step with `join_sleep_batch`. One unit per distinct input (same `w_in / threshold`), the lowest unit id. The 99 units above hold
   only 12 distinct inputs, and equal inputs give equal lines. An input that already has a live joined unit does not
   join again. Skipped units are named in the result. A brain with an unsolved reader joins nothing and says so.
3. **The feed column stays** with the solved problem. This replaces "one identity, one path" for test brains: the unit is one
   record in the lake, heard by its own problem through its column and by later problems through its pool line. Its own
   problem never gets the line (already so: R1, R3).
   - No reader hears one unit twice. A problem with a unit's pool line is refused a feed column of the same unit (G10's grant), and the reverse, by name.
   - The unit is guarded for everyone who hears it. It may not be retired from its problem while its pool line is live, and it may not leave or be
     retired while any solved problem hears it, until a leave rule covers both. Refused by name.
   - A joined unit sends nothing back to the born units: re-pointing is off, so no born row names it. A later joined unit may have it among its own
     inputs, which first arrive one tick later, after a one-tick read is over.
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
- **KEEP**: no join. **JOIN**: section 3. **SHUFFLED**: as many joins with the same weights, each on another pair of words. The pairs are drawn from those that stand
  together in the first problem's taught sentences, never one of the real pairs (check 5a off, named in the row). Every arm's firing rate is printed; if SHUFFLED's lines
  fire less than half as often as JOIN's, that arm says nothing.

**Read, fixed now.** Main: the same-kind problem passes its exam before any new unit is grown (growth starts only after four failed
exams). *Go on* if JOIN does so in at least 3 of 4 brains, at least 2 of them not seed 9968 (the seed
the idea was found on), and KEEP and SHUFFLED in at most 1 each. JOIN and KEEP are compared on the same second problem in the same brain, and the table is printed brain by brain.
*Stop* at once if a first problem has any changed answer after the joins or after a restart, or if in two or more brains the other-kind problem fails under JOIN where KEEP solves it. One such
brain, and anything else, goes to A and B. Always reported: kept questions wrong, units grown, attempts, joins made and held, core-minutes.

**Cost.** About 0.3 to 0.6 core-hours for a first problem (measured in the 25-problem run). With six second problems a brain I
estimate 10 to 20 core-hours in all, checked after the first brain; past 20 I stop and ask.

**What a pass would not show.** Same-kind problems need exactly the same word pairs, so this is use of a ready part, not
general transfer. The brain does not work out which problem is which. Nothing is shown about the waking brain, where a joined unit
hears other inputs and earlier ticks. The counted comparison needs its own sized text and unused seeds.

## 5. Same job as G10's given sets

G10's step gives an old problem's units to a new problem's reader through their feed columns (29 of 30 covered problems
solved). That is the same job (P2), so only one may go live. Differences: a given set must be picked, and six sets together crowd
the 256 lines; a joined unit needs no picking and takes a line of its own, but the pool has 768 places left: about 12 a problem fills them
after some 64 problems, and the counted text must say what frees a place. No choice now. If the practice run says go on, the counted text compares the two on the same brains and keeps one, by
2027-02-28.

## 6. Decided by A and B

Yes to all five: the exact row; the feed column stays (test brains); join at the solve in test brains, while the live rule stays "first sleep that keeps
the unit"; new readers born with the joined lines, open readers never widen; the practice run with the rule in section 4.

## 7. Who touches what

This thread: `feed_readout.py`, the bind and admit checks in `growth_loop.py`, reader birth width in `posed_problem.py`, an optional step in
`instruments/shared_home.py`; tests first, on top of PR 223. G3 is asked before `growth_loop.py` moves, and G10 is told
that `shared_home.py` changes. The engine thread keeps the widening rule for open coded readers and the one-pass restart
for records with leaves; neither is needed here.

## 8. Changed from r1

| Point | Asked by |
|---|---|
| shuffled pairs come from words that stand together, no real pair, firing rates printed | A |
| one other-kind failure goes to A and B, two stop | A, B |
| the exact match is for one tick from rest only | A |
| no retiring or leaving while a line is live or heard by a solved problem | A, B |
| no reader hears one unit twice | B |
| "go on" needs 2 of the 3 brains other than 9968; table brain by brain | B |
| whether a joined unit sends anything back | B |
| what frees a place; one of join and grant kept by 2027-02-28 | A, B |

## 9. Changed on 2026-12-28, before any second problem was read (A and B signed both)

1. **SHUFFLED (section 4).** New text: as many joins, each a unit made by growth's own rule (column.v2: both words must be there) for
   another pair of words, drawn from the pairs that stand together in as many of the 128 taught sentences as the real pairs do (10 to 12);
   never a real pair, no pair twice. Reason: on brain 9968 the signed arm's lines fired on 1.3% of the taught sentences against JOIN's
   8.3%, because a unit's threshold is made for the places its own words have. That arm was dropped. One draw, keyed `join.shuffled:SEED` and named in the row with the
   pairs drawn. Check 5a now holds for this arm too. Printed for each brain: how many drawn pairs the other-kind problem uses; if SHUFFLED
   helps there, that is the likely reason, and it is no point against JOIN. "Less than half of JOIN's rate says nothing" stays.
2. **The row (sections 1 and 3).** The row is `w_in x exp((T_POST - window) / 8) x THR / (threshold x g)`. The signed row left out the fade
   of the word code between the unit's window and step 6 (T_POST), where the pool reads it. It was wrong for 24 of 36 word pairs with
   window 4 and for all with window 2 or 3, on each of the four seeds; the new one for none. Check 5a held the wrong unit back. The row is exact for one tick from
   rest, and only because every word has one fixed place in this family, so nothing a unit listens to comes after its window (the pool would
   hear it, the grown unit would not). Each SHUFFLED unit uses its own window. Printed for both arms: sentences of the exam and the kept questions
   where a pool unit and its grown unit differ; any goes to A and B. Another family needs its own check before a join there.
3. **Rows.** Everything made on commit 24f44424f is a look and never counts; brain 9968 is made again. These rules don't move again before all four brains are
   read. If something else breaks, the run stops and A and B are told.
4. **A first problem that isn't solved** can't join (`JOIN_UNSOLVED`), so that brain can't end; it goes to A and B (reviewer F).

## 10. The join at the solve is taken out (joint ruling of A and B, 2026-12-28 08:18Z, P2)

**The given sets do this job and the join as built doesn't.** Practice run on code 55ec0d2ec, four used seeds, never evidence. The bar is
0 wrong of 288 in at least three of four attempts, the fourth among them. Before any new unit the arm with joined lines had 8 to 14 wrong on brain 9968,
against 111 to 119 without them, and 3 to 13 on the other three brains, where the arm without joins was not run. No brain met the bar. Ending: "not go on:
the joined lines alone do not reach the exam's bar". Text and rows: `/mnt/project-files/join-1228/RESULT-practice-1228.md`.

What this does not say:
- The two were never run on the same second problem in the same brain; a given set brought 99 units, the join 12 lines. It is not "joining is
  worse", nor "joining doesn't help".
- The given sets solved 29 of 30 covered problems, but the harness gave the right set. The brain hasn't picked one yet. The join needed no
  picking: that advantage is what is dropped here, and G10's exam still has to show the picking.
- The given set isn't built in the engine. If it isn't there by 2027-02-28, nothing does this job, and the question goes back to A and B.
  The join is kept in commit 55ec0d2ec.
- It closes the join only as a shortcut for a second problem. T117a (the return path, the waking pool) stays open.

**Out:** `shared_home.join_solved` with its control arm, the bind row's `pool_lines` and every reader born with joined lines, the refusals HEARD and
HEARD_TWICE, and their tests. A home made with `pool_lines` (practice homes only) is refused by this build.

**What stays, with its caller or its owner and date (P3).** Owner of the open rows: the thread "Join grown neurons to the shared pool".

| Part | Used today by | Else |
|---|---|---|
| Restart repair (`Brain._roll_forward_reservoir`) | every boot | |
| `Brain.change_reservoir`, with the solved readers taking up the changed pool | no src caller | T117a, 2027-05-31 (section 11) |
| The exact row (`inherited_encoder_row`) | no src caller | T117a, 2027-05-31 (section 11) |
| JOINED: a unit with a live pool line is not retired | every posed retire | |
| The feed law's pool is checked at every admission; its columns are drawn on the born units | growth with a feed law | |
| `growth_loop.column_unit` | `column_batch` | |

**What T117a's caller of `change_reservoir` has to solve first (reviewer C on PR 276, 2026-12-28).**
1. One joined unit stops every new posed problem in that brain: teaching the next one is refused with G9_POOL_WIDTH_CHANGED (R2 is held, and
   `pool_lines`, which let a reader be born with the joined lines, is gone). Solved problems keep their answers. That is fine while nothing joins.
2. It judges solved problems by the newest answer (`actor.newest_label`), never by the first label. Else a corrected answer that a join brings back
   counts as a gain. PR 257's test held this for `join_solved` only and went with it; the caller brings its own.

**What a live join would do for the brain that a given set doesn't (P2, open).** A given set speaks only while a posed problem is read. A joined unit
would run on every waking tick, hear the other pool units and be heard by them. No test has shown a use for that, and nothing reads the
pool on an ordinary tick today. If no use is named and tested by 2027-02-28, the two open rows go to A and B, and to
Luan before anything of the owner's design is taken out (P4d). *(2027-01-01: the date is now 2027-05-31, section 11.)*

## 11. The two open rows and `R2_LIVE` stay until 2027-05-31 (A and B, 2027-01-01)

They are the only way the reservoir can grow, and growing it is Luan's wish and a row of the plan (P4d). No use has been shown yet, and the
plans that could show one are due in February, with their runs after that.

**Ending.** By 2027-05-31 there is a plan signed by A and B, with a start date in it, in which neurons join the reservoir in the engine's own
path, with direct feed and no links as rivals; or a result of such a plan that shows a use. Else Luan is asked on one card. What the card
recommends is decided by A and B on that day. Without one of these there is no further date. The first live join stays Luan's own yes.

**What `R2_LIVE` waits for:** (1) a named reader is adopted: open; (2) the boot replays join and leave rows: met by PR 223; (3) a rule for open
readers with a `reader_code`: built behind the switch, and B's count of old answers that differ runs only once such a plan exists; (4) Luan's
yes: not asked. The block form is decided when the last rank reader goes, by 2027-05-31 at the latest.
