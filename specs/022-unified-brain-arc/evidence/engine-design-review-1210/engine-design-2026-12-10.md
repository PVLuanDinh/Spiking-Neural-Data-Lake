# SNDL Engine design, part by part (2026-12-10)

Status: DRAFT d1, written for debate. Docs only. UNCERTIFIED. Nothing here is built, run, frozen or adopted,
and no seed is claimed. It edits no policy, plan row, frozen text or code.

Why it exists: the review of the same day (`engine-design-review-2026-12-10.md`) ended with no design chosen.
Luan then wrote (2026-12-10): "Keep going through research (use /webgrab) and debate rounds until the full SNDL
Engine design is settled". This file is that design. Research round 2 is in `research-round2-digest.md`.

## 0. What "settled" means here

1. Every engine part carries one tag.
   - **FIXED**: `docs/POLICIES.md` P4d or the plan of record fixes it.
   - **DECIDED**: a project result or a recorded ruling decides it. The record is named.
   - **OPEN**: named candidates, the one read that picks between them, and what each outcome means, written
     before the read.
2. A paper never moves a part to DECIDED. A paper adds a candidate. The review's first two drafts were each
   overturned for arguing a design from sources (review, section 4).
3. A decision that is Luan's is a branch. Nothing below assumes an answer.
4. This is a diff against the plan (`PLAN-FINAL-2026-09-02.md`, rows G0 to G11) and the README's deciding path.
   It adds no second plan and no new row.
5. It is finished when a fresh debate round finds no blocker.

By that rule the engine is settled in shape and open in five named places (section 3). It is not settled in the
sense of "every mechanism chosen", and this file does not pretend otherwise.

## 1. The engine in one page

P4d, in short: the brain is one network that lives in the one lake. For a problem it cannot solve it grows new
neurons, feeds them into a separate spiking reservoir, and may copy weights into it. Readout neurons read the
reservoir, are tuned by the brain with a learning rule, and return their answer to the brain. Growth happens only
while the problem's solved test fails and stops at a budget. After a solve, sleep prunes and saves.

Six rules hold the parts together. Each is already in policy or in a project record; none is new.

| Rule | Tag | Where it comes from |
|---|---|---|
| A. One lake. Every durable change (a grown unit, a join, a leave, an install, a prune) is one journaled row through one door. A restart replays rows and never solves again. | FIXED | P4b, P4d. Row forms exist for joins and leaves (join design r3) and for installs (sleep-install design, section 4). |
| B. Never-forget is kept by guards at the door, not by trusting a learning rule. A change is staged, checked against what solved problems already answer, and refused if it moves them. | DECIDED in form on one fixture; scale OPEN | Admission: counted row, 24 of 24, harm 0 (`pack/A-sign-filtered-guard-counted-1210.md`). Install: built, switched off. Prune: plan red G-R6. |
| C. Growth is licensed by an exact certificate, not by a count of failed attempts. | DECIDED in form; built, not live | G3's frozen design and the exact posed certificate (branch `claude/project-thread-20muvq`). |
| D. One reservoir, one grower, one stop rule, one tuning rule per readout job. | FIXED | P4d. Which pool: the 12-05 ruling (`Brain.reservoir`). |
| E. Sleep is where structure changes: a kept unit joins the reservoir, an install is written, a prune is applied. | DECIDED by reviewers under Luan's standing delegation | Join design r3; sleep-install design, section 2. |
| F. Nothing is claimed before its failing case is reachable and its control has run. A null never deletes a part Luan drew. | FIXED | P8, P4d. |

The life of one problem, with the tag of each step:

1. **Posed.** The problem, its solved test and its held-out items are fixed when it is posed. FIXED (P4d).
2. **Attempted.** The problem's own reader is taught on the current lines up to a teach cap. The reader's rule is
   OPEN (knot K1).
3. **Diagnosed.** An exact certificate reads the taught items on the current code. It returns one of three
   answers: a separating set of weights exists, no such set exists (a capacity deficit), or unresolved. DECIDED
   in form.
4. **Grown, only on a capacity deficit.** Up to four random-feedback births are staged on a copy. DECIDED for the
   default draw on one fixture. Whether such a unit beats a unit that was there from the start is OPEN (knot K2).
5. **Guarded.** A birth is admitted only if it separates the stuck pair, narrows no other pair, and is silent on
   the held texts of other solved problems. DECIDED in form; how often this refuses as solved problems pile up is
   not measured.
6. **Taught again**, then **slept.** At sleep a kept unit joins the reservoir, a certified answer may be
   installed, unused units are pruned, and everything is saved. Join timing DECIDED; join form OPEN (knot K3);
   install is Luan's choice; prune rows are G6's.
7. **Returned.** The answer goes back to the brain. FIXED as a part; unbuilt (knot K4).
8. **Restarted.** A fresh process answers again from lake rows alone. FIXED (P4b, G-R9 iv).

## 2. Part by part

Each part: its tag, what decides it or what exists, and what is still open. "Read" means read by this thread on
2026-12-10; a line marked "not read" was taken from an index or a title and is not a finding.

**P1. Lake, journal and restart. FIXED.** P4b and P4d. Open: boot and read cost at scale, owned by the compact
reader and journal-reading threads, and by plan row G11 (added 12-10).

**P2. Problems, solved test, budget. FIXED in form.** P4d. The taught problems of row G2 exist, each with a
held-out record. Open: (a) a problem whose answer needs memory over more than one turn (G9 re-cut, R1.17 and
R1.22); (b) a problem that a same-size network built in advance fails (knot K2); (c) the budget multiplier
(`g3/G3-OPEN-VALUES-1205.md` in the project library, not read).

**P3. Growth trigger. DECIDED in form.** The certificate's three answers decide: grow on a capacity deficit, do
not grow when a separating set exists, cap the attempts when unresolved (G3's frozen design, read). Built and not
live. Open: what the exact check costs as items and lines grow (knot K5).

**P4. Unit source. DECIDED for the default draw on one fixture.** On 24 fresh seeds, random-feedback births let
the reader learn and hold the problem on 23, against 0 of 24 for the earlier per-text target, which retires
(`pack/A-sign-pool-births-counted-1209.md`). The earlier target made units that separate one item from the rest;
they lifted the problem only to the edge of the allowed margin, where the reader's rule does not learn
(`pack/g3-learnability-look-1208.md`). Open: a single random birth scored the same (23 of 24, and 24 of 24 beside
the filtered row), so by P2 the simpler draw may be adopted by amendment; a second fixture and the
breadth-against-held-silence row are owed before any live use.

**P5. Guards at admission. DECIDED in form.** The pair filter was carried by a pre-stated safety trigger (an
unfiltered birth narrowed another pair on 9 of 24 seeds); the filtered form solved 24 of 24 with harm 0 by
construction. Held silence is read through the scoped door; the unscoped bound refused every birth. Open: the
scale signal named in the filter design, "breadth against held silence": broad units are the learnable ones, and
broad units are the ones most likely to fire on another problem's held texts.

**P6. Feeding and joining the reservoir. Part FIXED, part DECIDED, part OPEN.** FIXED: fed units go into the one
reservoir (P4d, 12-05 ruling). DECIDED by reviewers C and D under delegation: a unit joins at the first sleep
review that keeps it; a leave row undoes a join by a reversible mask (join design r3). OPEN: the join form. As
built (J1), a join adds a fresh random pool unit and carries nothing the grown unit learned; the join design says
so and does not defend it. J2 (the joined unit keeps its learned input and gets recurrent out-edges) against J3
(no join, units stay feed-only) is a drafted contrast, not run. Two recorded gaps: no grown unit drove
`Brain.reservoir` as of 12-05, and the join draw is uniform random with no layer or distance rule, which is not
what decision C says (join design r6, reported to Luan by the coordinator). Luan's branch: decision 5.

**P7. The reservoir. FIXED as a part Luan drew.** DECIDED: which pool, and its form (the G1(b) selection record:
LSM with k 8, w 0.25, lambda 0.9, g 4, T_in 1, at N = 256). OPEN (knot K3): whether its carried state changes any
answer. The plan records live D near -0.006 for every candidate, inside the noise band. The re-cut of that test
on the raw-frame stream (task T129) is paused until input widening (census of 12-06).

**P8. Weight transport. FIXED as permitted.** P4d. Open: its form, chosen by the keep rule in the G9 campaign
draft (transport arms). It lapses only on its own measured failure.

**P9. Readout and its tuning rule. OPEN (knot K1).** What exists: the event-code reader E.S1 (pinned by the
reader thread), its requirement list R1 to R7, the posed path's own rule row (`label_margin_v1`, a planned centred
step, the PA-I variant, a weight band), cold-key teaching, and the sleep install.

**P10. Correction rule. OPEN.** Decision 6, not yet answered. One fact from the reader thread bears on it:
replaying stored answers cannot accept a correction (tail-fix design, block 50050 reading).

**P11. Return path. FIXED as a part Luan drew; unbuilt.** The census of 12-06 lists it as waiting on a solved
posed population and the D10 ruling. Its charge is read by the G9 campaign's return-neuter arm.

**P12. Loop and stop rule. FIXED.** P4d: grow, attempt, repeat; pause at the budget and keep the problem open.

**P13. Sleep. Part FIXED, part DECIDED, part OPEN.** FIXED: a prune removes a unit from the active network and
never its lake record; a solve requests sleep. DECIDED: join timing; automatic sleep-owned replay is retired
(owner record 1039, as cited in the reader thread's dated line d0-1). Built and off: the install. OPEN: row G6's
own reads (pruners, longer sleep against equal-compute controls), not read today.

**P14. Organizing unit, decision C. FIXED by Luan; its four tests are OPEN.** T1 is knot K2. The wiring half meets
the join-draw gap in P6. Luan's branch: decision 7.

**P15. Input.** Pointer only: raw-frame input is owner-ruled (deciding path, step 2). Not read today.

**P16. Cost and scale. OPEN.** Plan row G11 and task T142, added 12-10. Knot K5 lists what this design adds to its
list of things to time.

**P17. Recursive self-improvement.** Pointer only: plan row G10 and task T141, added 12-10, adopt the G10 thread's
decided record. Nothing in this file changes it.

**P18. Order of experiments. FIXED.** The README's deciding path, steps 1 to 8, with G9 last. The G9 campaign is on
hold behind the reader row (G9 re-cut, R1.21).

## 3. The five open knots

### K1. The reader's rule when label sets share lines

**Measured (reader thread; dev reads on spent or exposed seeds, 20 per cell; the bounded-store wording is signed by
reviewers C and D).**
- E.S1 and both count-balanced variants keep tasks A and B and never learn a third task with new labels
  (accuracy 0.0 on 20 of 20). The mistake-gated variant F2 learns the third task and then answers the new labels
  everywhere (A and B fall to 0.0). The thread's own words: "one cannot learn new answers, the other forgets old
  ones when it does."
- Storing every taught item and replaying it passes the three-task bar, but it keeps the taught items and not the
  rule (held-out A 1.0 before, 0.465 after, on the old twin), it grows with everything taught, and it cannot
  accept a correction.
- A bounded store of 16 items per label fixes the lopsided-label tail and fails three tasks on 0 of 20 seeds;
  signed wording: the old labels are overwritten.
- In that cell the third task is 160 items with random labels, so it can only be memorised on the pool's lines.
- On the posed path, the reader's rule learns a problem only when the margin is wide; a narrow-margin problem
  that the certificate proves solvable was solved only by the sleep install (learnability look).

**Candidates.**
- (a) **New lines for new labels**: the reader thread's growth row g1, with new lines that are not silent on old
  items. Its block 50090-50109 had 1,104 of 1,240 runs done when the last block was read; the last 136 were
  started at 18:43Z, and the block is not read. This is the next read by that thread's own stop rule.
- (b) **A mean reader** (new, from research round 2; a proposal to the reader thread, not seen by C or D).
  Two changes to E.S1, each readable alone: (1) no deposit ever goes to a neuron other than the taught label's;
  (2) each label neuron's drive is divided by that label's deposit count, so its weights act as a running mean.
  Optional third factor, needed only once lines are added: subtract each line's baseline, fixed when the line is
  born, so that lines an old label never saw give it no disadvantage.
  How it differs from every arm already read: all of them keep the minus deposit to the wrong answer, and none
  divides a neuron's drive by its deposit count. F1 scales deposits by label share; F2 and Fb gate the plus
  deposit by mistakes and margin; Fa and Fk replay stored items. "Centring" in the posed band row means a
  zero-sum step across labels, which is a different change. A sweep of both reader branches' documents for a
  class-mean, prototype or count-normalised reader found none as a candidate. A ridge fit exists there as a
  ceiling reference and an online ridge readout exists in the CI-IN instrument; (b) is neither, and it keeps the
  local rule form that requirement R5 demands (no least squares).
- (c) **The posed rule row's own next versions** (a centred step, the passive-aggressive variant). Owned by the
  G3 thread; not judged here.
- (d) **The sleep install** of the certificate's separating weights, under its guard that every other solved
  problem's held-out record stays byte-equal. Built, off; that thread's design reserves the switch for Luan as a
  choice (install what the certificate proves and label it "not learned", or keep only learned answers).
- (e) **One answer set per posed problem.** The posed path already gives each problem its own reader. That
  removes this knot wherever the door names the problem, and moves it to knot K4 wherever it does not.

**My reading (labelled mine).** The reader thread found a trade inside one rule family. Sources 1 and 2 of the
digest say the trade is expected: a rule that subtracts from other labels forgets them, and a rule that only adds
keeps them but lets the old labels' piled-up weight block every new label. That second half is the reader
thread's own reading of E.S1. A mean removes the piled-up advantage without subtracting from anyone.

**Predictions for (b), written before any read, on the cells as the reader thread defines them.**

| Cell | Prediction | Why, and what would show it wrong |
|---|---|---|
| ladder, doses, volume | pass | A mean does not grow with presentations. The twin must still show teeth. |
| `inter` with the random-label third task | UNCERTAIN; this decides | A mean stores arbitrary items only as a Hebbian memory, with rough signal to noise sqrt(independent lines / items per label). The number of independent lines in the pool code is not measured. A fail makes the three-task bar VOID for (b), as it was for E.S1. |
| `three`, if `inter` passes | A and B drop at most 0.05 | No deposit touches A's or B's neuron during task 3, but C and D now compete at the read. Reachable failing case: raise the third task's item count until C or D out-drive A. |
| `threes` (third task on its own planted block) | pass, held-out A stays 1.0 | The mean carries the block rule. I propose this as the judged cell, with held-out A, B and C' beside an interleaved twin. |
| largest weight | bounded with no clip | A mean of bounded traces is bounded. A planted unbounded deposit must trip the band check. |
| same-size pool built in advance | identical to the grown pool | A mean ignores order. With random births, a grown pool and a pool of the same final lines are then the same object. So (b) cannot win the engine's comparison in K2 by itself. |
| cost | labels x lines weights, one count per label | Work per deposit follows active lines. No matrix is inverted. |

"Cannot forget by construction" is not offered as a criterion, because it has no reachable failing case (P8).
What (b) will not do: learn a mapping that means cannot separate on the current code. That is a capacity
deficit, and the certificate routes it to growth.

A check that costs no fresh seed and could end (b) early: in the reader thread's dev script, on spent seeds, read
`inter` and `three` as a 3 x 2: three ways of holding weight (E.S1's sum, F2's thin margin, a mean) by the minus
deposit kept or removed. The F2 arm with the minus removed is the arm the review's step 3 left unwritten: it tells
weight damage (A and B kept once the minus is gone) from competition at the read (A and B still lost). The pinned
reader is not changed.

**The read that picks, and what each outcome means.**
1. g1 passes with new lines that are not silent on old items: new labels are learned by growing lines while the
   pinned reader keeps old ones. K1 closes in favour of (a), and K2 becomes the main question.
2. g1 passes only with silent lines: new units must be silent on old items. That is the held-silence guard at
   scale, and it pulls against P4's finding that broad units are the learnable ones. (b) with the baseline factor
   is then the candidate to read, because it removes the mean drive of lines that are not silent.
3. g1 fails in every cell: growth does not rescue this reader. C and D choose among (b), (c) and (d).

### K2. Growth against a network built at full size

**Measured.** Without a new unit the reader never learns the counted fixture (0 of 8, 0 of 3). With one random
unit it does (23 of 24, 24 of 24). The pick of four and the filtered pick score the same. Row G2's own control,
on two dev seeds: a frozen random layer of 32 or 64 units, median-centred, solves every capacity cell; uncentred,
it fails XOR at every size tried. **Not measured:** any network built in advance against a grown one (test T1),
and any second fixture.

**What follows, stated plainly.** On the one counted fixture a single random unit is enough. Growth there means
"add one random unit when the certificate fires". A pool that already held such units would be expected to match
it. Part F's red for row G3 (test T1) says what a match means: growth earns nothing. P4d then deletes that
part of decision C after one re-test ten times larger, and Luan is told.

**What the sources add (expectations only).** A wide fixed network is a strong rival that still forgets (source
6). Growing methods report economy of parameters (source 14) or safety bought with size (source 13), not higher
accuracy at equal final size. A fixed random projection with a good reader works with no growth at all (source
5).

**Three things growth could still earn, each with its failing case.**
- **Economy.** Fewer unit-ticks over a stream of problems, for the same problems solved, than a pool sized in
  advance. Fails if a pool sized by the stream's final need solves as much for no more unit-ticks. Needs row
  G11's instrument.
- **No advance size.** A pool must be sized before the stream is known. Fails if a pool sized when the first
  problem is posed also solves the later ones. Note that such a pool is P4d's "current network".
- **Selection.** At equal admitted units, picked births beat unpicked ones. So far a tie at the ceiling. Needs a
  fixture where single random births often fail.

**The read that picks.** T1 as the plan defines it, on the second fixture that P4 already owes, chosen so that
random units of the same count fail at a measured rate. Before that read, both readings of a tie should be
written into T1's text. That is decision 1, and it is Luan's.

### K3. What the reservoir adds

**Measured.** Carried state against a reset twin shows no advantage on the live stream (D near -0.006, inside the
band). Posed problems are one turn long, so recurrence cannot show in them (G9 re-cut, R1.17). No grown unit drove
the reservoir as of 12-05.

**From the sources.** A driven system's total capacity is bounded by its number of independent state variables;
recurrence buys memory over time and pays for it in nonlinearity (source 7). On a one-turn problem a recurrent
pool has no capacity edge over a feed-forward layer of the same size.

**Candidates and reads.** (1) A problem family whose answer depends on an earlier turn, read with carried state
against a reset twin and against a feed-forward layer of equal size. Row G2 already has cells that need state;
whether a posed read lets carried state reach the answer is what R1.17 says it does not, today. (2) The join
contrast J2 against J3 from P6. (3) The G9 campaign's reservoir-removed and feed-neutered arms, which count only on
a problem labelled as reaching answers (R1.22).

**What each outcome means.** If carried state changes no answer on a problem that needs history, the reservoir's
implementation is reverted and not claimed, and Luan decides on the evidence; P4d never deletes it on a null.
Luan's branches here: decision 2 (may a later join, sleep plasticity or prune disturb what a saved answer reads)
and decision 5.

### K4. Who answers when no problem is named

The posed door names the problem, so its own reader answers. Chat input names nothing. The return path that
would carry an answer back, and the choice between readers, are unbuilt (P11). Sources: a computed "is this mine"
score works without a task label but trails a label-aware choice (source 11); a trained router does not recover
the right split (source 12). So the candidate, when row G5 reaches this, is a computed gate (each reader's
normalised lead, or the certificate's margin), not a trained one. Not designed here; it needs a solved posed
population first.

### K5. What the guards and the certificate cost

Rule B puts never-forget in checks that read every solved problem. Their cost grows with what the brain knows.
To time under row G11: the staged pair read per candidate birth (0.06 to 0.08 s at today's size, filter design);
the held-out guard over all solved problems at each install or admission; the exact certificate per unsolved
reader per night; the share of births refused as solved problems accumulate. Source 10 is the candidate for the
read path: compute only the lines that fire.

## 4. Order of work

No change to the README's deciding path. Inside its step 7 ("remaining engine parts"), the open reads in the
order their inputs become available:

1. The reader thread reads growth block g1 (running). It decides K1's branch.
2. The G3 thread writes T1's two readings of a tie, and picks the second fixture so that same-count random units
   fail at a measured rate. One fixture then serves P4's owed second fixture, K2 and the selection claim.
3. The breadth-against-held-silence row (owed, P5). It also gives K5 its refusal rate.
4. The join contrast J2 against J3 (drafted). It needs decision 5's answer for anything past a scratch brain.
5. Row G5's return path, once a solved posed population exists.
6. The G9 campaign leaves its hold when the reader row decides (R1.21).

If C and D open it, candidate (b)'s offline check runs beside step 1 and costs no seed.

## 5. Decisions

**Luan's, from the review (numbers unchanged).**

| # | Decision | Status | What this design adds |
|---|---|---|---|
| 1 | What a tie with a same-size network built in advance means for growth | open; recommended: decide when the result is in | K2: write both readings into T1 first. Reading A: a tie deletes growth as decision C's mechanism. Reading B: equal final size is the wrong rival for an open-ended stream, and the claim moves to economy and to no advance size. |
| 2 | May later feeding, sleep plasticity or pruning disturb what a saved answer reads | open; recommended: measure first | Rule B is how the project already answers this at admission and install: refuse on any change. A join has no such guard yet. |
| 5 | May the pool grow | open; recommended: ratify for scratch brains only | The join design decided when a unit joins, under delegation. The plan sentence still waits for Luan to ratify a growth target. The G9 campaign draft already reads the pool's size after a join. |
| 6 | Does a correction change one item or the rule | asked 12-10, no answer yet | P10. |
| 7 | Must decision C hold in the first slice | open; recommended: wait | The join draw gap (P6) is the concrete case. |

**Reserved for Luan in other threads' records; this design depends on them and does not ask again.** Whether the
sleep install may run live, labelled "not learned" (sleep-install design, section 5). The join-draw gap against
decision C's wiring rules (join design r6, which says the coordinator reports it to Luan).

## 6. What research round 2 added

Fifteen sources, 14 read in full, in `research-round2-digest.md`. It added one reader candidate (K1 b), a reason
weight-protection fixes are weak here (K1), a condition for the reservoir to matter (K3), and a warning that a
wide fixed network is a strong rival (K2). It decided nothing. Three of its strongest sources rest on pretrained
features that SNDL does not have.

## 7. What would overturn this design

- g1 fails everywhere and the mean reader fails `inter`: neither growth nor a rule change lets one reader take
  new labels. K1 then needs separate readers per label set and K4 becomes the first thing to build.
- The breadth row shows that held silence refuses most births once a few dozen problems are solved: rule B does
  not scale as a refusal, and decision 2's option of re-checking and repairing after sleep is reopened.
- T1 reads a tie and Luan takes reading A: the engine keeps its two networks and its reader, and decision C's
  growth mechanism goes.
- A posed read cannot be made to see carried state: the reservoir can be credited only on streams, not on posed
  problems, and the G9 campaign's problem family has to change.

## 8. What this thread did not read

The project has several hundred evidence files across about fifty threads. This design read the plan's G rows
and reds, the README path, the files in `pack/`, and the excerpts in `pack/EXCERPTS-other-branches-1210.md`. It
did not read: row G5's drafts, row G6's amendments, row G4's drafts, the input rows, the G10 record beyond its
index, the one-grower rulings, G3's open-values list, or the posed path's cold-teach, context-witness,
newborn-window and survival-draw designs beyond their titles. Each owning thread should check its own part above;
a correction from an owning thread replaces the line it corrects.

## 9. Ambition record

Axis: depth, with altitude. Rung picked: a design written as a diff, each open part carrying its candidates, the
read that picks and the readings in advance. The rung above is a frozen, sized set of deciding experiments. It
was not picked because sample size is measured and frozen by the owning threads and their reviewers (P1
amendment), not by a design note. Outside judge: the project's own counted rows and signed readings, the plan's
reds, and a fresh debate round on this file.

## 10. Debate record

To be added after each round, with the reports kept verbatim in `debate/`.
