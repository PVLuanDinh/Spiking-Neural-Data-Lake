# SNDL Engine design, part by part (2026-12-10)

Status: d2.8, adopted by Luan on 2026-12-11 (section 9). Docs only. UNCERTIFIED. Nothing here is built, run or frozen,
and no seed is claimed. It edits no policy, plan row, frozen text or code. Draft d1 is commit b5289081d. Draft d2,
rewritten after debate round 1, is commit fa64f8110. Draft d2.1 is commit b6137fa12. Draft d2.2 is commit 28f40d326.
Draft d2.3 was first pushed as commit 7af5fcfc0 and, with two later notes folded in, as commit 83bfb0ebb. Draft d2.4
folds the last debate round and moves one tag, row P20c (the last list below). One reviewer then read the lines d2.4
changed: no blocker and 17 notes. Draft d2.4 with that result is commit 8e5a464dd. Draft d2.5 folds the 17 notes on
Luan's word. One reviewer then read the lines d2.5 changed: no blocker and 9 notes, which are listed and not folded
(section 9). Draft d2.5 with that result is commit 785a04077. Draft d2.6 removes the nine noted passages on Luan's
word, with no word added to them (section 9). Draft d2.6 is commit b9d7005fc. Draft d2.7 records one ruling of Luan's
and changes no row (section 9). Draft d2.7 is commit 770b588d1. Draft d2.8 records Luan's adoption of 2026-12-11 and
changes no row (section 9).

Why it exists: Luan wrote on 2026-12-10, "Keep going through research (use /webgrab) and debate rounds until the full
SNDL Engine design is settled". Round 1 (four reviewers, eight blocking findings, all upheld) is in `debate/`, with one
row per finding in `debate/d1-round1-fold.md`. Round 2 (three reviewers, three blocking findings, all upheld) has one
row per finding in `debate/d2-round2-fold.md`.

How d2 differs from d1: it is shorter on purpose. Three drafts in a row were overturned on content this thread wrote
itself. d2 carries signed sentences, policy lines and plan lines. It writes no reading for a read another thread owns,
and it withdraws this thread's own reader proposal (section 8).

What d2.1 changed: Luan's ruling of 2026-12-10 21:03Z on pool growth (row P6d), a separate row for the wiring question
that ruling leaves open (row P6f), and the join rows. The background is `join-connection-picking-research-1210.md`,
which decides nothing.

What d2.2 changed, and why. After d2.1 was pushed, this thread read the owning threads' own branches. Until then it
had read this folder's copies of their records, and some of those copies were old. The newer copies are in
`pack/EXCERPTS-after-d21-1210.md` (blocks Y1 to Y33) and `pack/EXCERPTS-sweep-1210.md` (blocks Z1 to Z50). A tag such
as (Y21) or (Z50) in the text names one of those blocks.

1. Four statements of d2.1 said that a run or a record did not exist, and each was wrong: two in K3, one in row P11
   and one in row P13d. The records are quoted now, and section 0 gains a rule for status lines (rule 5).
2. The join rows were written from a snapshot of the join design on a third branch. The join thread's own branch
   holds a comparison frozen on 12-05 and put on hold, a decision of 12-05 at 11:33Z, three reads signed on
   2026-12-11 (UTC), and a ruling on re-pointing (section 1; rows P6a to P6f and P20b).
3. The lead finding was reworded. d2.1 said no mechanism for never-forget across problems was decided. Guards for it
   are signed on branches. d2.2 added that this thread had read no counted result, and d2.3 withdraws that (below).
4. The growth target past 256 units was answered on 2026-10-29, on `main`. The review's decision 5 asked Luan a
   question that already had an answer. It is closed (row P6d, section 5).
5. T3 has run, so it got its own row (P14f). The reader's rule on shared lines was tagged owed (row P9b), which d2.3
   reverses. Two rows moved to FIXED (P13b and P15). Three rows without an owner are parked by the coordinator (P9e,
   P11b and P16).
6. The owner's definition of "engine done" is on `main` (section 0), and the rows' own pre-registrations keep
   questions open for the owner that section 5 did not list (section 5; row P9c).

What d2.3 changes, and why. Rule 5 of section 0 was applied to d2.2: its status lines went to the threads that own
them. The owners answered within minutes (notes N6 to N11 in `pack/RELAYS-coordinator-1211.md`). Fourteen lines were
confirmed, seven were stale, and four questions were answered. For four of the seven, the record that made the line
stale was already on its owner's branch at the head this thread had fetched, in a file it had not opened or below the
part it had copied. For a fifth, a file already in this folder named the read, its block and its date (row P9b). The
other two corrections rest on the reader thread's relayed answer (N7, lines R-b and R-c; K1). The records are in
`pack/EXCERPTS-owner-answers-1211.md` (blocks W1 to W27; a tag such as (W18) names one of them), and
`debate/d2-owner-answers-fold.md` has one row per line.

1. The lead finding is rebuilt. d2.2 said this thread had read no counted result for never-forget across problems,
   and none for any guard. Two records it had not opened are counted results that bear on both: the reader's width
   ladder (244 seeds) and the counted run in which the sleep install and its guard ran (8 seeds). Section 1 now opens
   with a table of what has been counted, each row with its own result and its own limit.
2. The reader's rule on shared lines is OPEN again (row P9b). Its sized read is named, frozen and on hold.
3. The sleep install's third dev-gate attempt was read, and the guards for first live use are partly built and
   dormant (row P13d; sections 1, 5 and 6).
4. Three questions of section 7 are answered by their owners (items 2, 8 and 9), and item 7 is confirmed.
5. Rows that rest on G4, G6, R2 and G10 are marked unconfirmed. The coordinator reports that those four have no
   running owner.
6. Two notes from the coordinator came after d2.3's first push and are folded in (N12 and N13). By N12, the ruling
   on the sign rule past 1,024 units is reviewers C and D's to make and is not made yet (section 5, item 7), and the
   ask about one guard's build has not reached Luan (section 5, item 9). By N13, reviewers C and D's own text for
   decision 6 is in `decision-6-options-relayed-1211.md`, in place of the coordinator's shortened relay (row P10).

What d2.4 changes, and why. Debate round 3 had three fresh reviewers. One did not see the design and answered four
questions from the records. Two read d2.3: one found no blocker, and the other found three. This thread read each of
the three against the records and all three hold (section 9; one row per point in
`debate/d2-round3-fold.md`). One tag moves. The rest is wording that was wider than its record, and marks that were
wrong. One reviewer then read the lines d2.4 changed and found no blocker and 17 notes. The notes are listed in
`debate/d2-round3-fold.md`, section D.

What d2.5 changes, and why. Luan wrote on 2026-12-11 at 00:17 CST: "fold". Each of the 17 noted sentences is cut back
to what its record carries, or given the record's own words (section E of the same ledger has one row per note). One
paragraph is added under section 0's table, for a head that moved after its last fetch. No row is added and no tag
moves. One reviewer read the lines d2.5 changed and found no blocker and 9 notes (section 9; section F of the same
ledger).

1. The three blockers. Row P20c was tagged OWED, and its own cell names the campaign and the red that read it, so it
   is OPEN (section 3.3). K2 said what the counted fixture is and what a presized network does on it, which no
   record of the G3 thread that this thread read says; the
   sentence is cut back to what each record says. Section 5, item 1 said part of Luan's decision on a tie was already
   answered, by an owner answer that was given to a different question; it now says only what that answer was given
   to.
2. Two sentences in this thread's own voice were wider than the signed records, and both are cut back. Section 1 said
   that re-pointing harms a frozen readout. The record binds that claim to joiners drawn by the seed law at the gains
   it read (section 1's table; row P20b). Section 5 said that every live join needs Luan's yes. The records say the
   first one does, and the wider wording is a note's (section 5, item 7).
3. Three lines were marked as relayed, or as not read, when a record in this folder already carried them (row P9b; K3;
   K5). One bullet left out its record's label (section 1's dev reads).
4. Sentences that a record says must travel with a result are added: reviewer D's for the width ladder, reviewer C's
   for the refit read, and the scope lines of the dose read and the coverage read (section 1's table).
5. Section 5, item 7 no longer says in this thread's voice whose ruling the sign rule past 1,024 units is. That rests
   on one note. Section 7 gains item 10 for two sentences about the sign rule that this thread could not fit together.
6. Smaller fixes: who confirmed what in rule 5; the count behind the seven stale lines; the note number beside each
   cited confirmation; owners for the items row P20c had left without one; one quote's source in row P13d; section 6's
   line on 2026-12-31; and the owner's newer status put before the older pushed line where both are printed (K1).
7. A fifth research round was read after round 3 began, at Luan's request of 2026-12-10: "Consider external sources
   as well using /webgrab". It is `research-round5-digest.md`. No reviewer saw it, and by rule 2 of section 0 it
   changes nothing here (section 9).
8. Found by this thread while folding, not by a reviewer: four plan notes that this design quotes as the plan's are
   on this thread's own branch and not on `main`. Section 0's table and section 7, item 5 now say so.

## 0. What "settled" means here (changed from d1, openly)

1. Every row of the register in section 3 carries exactly one tag.
   - **FIXED**: `docs/POLICIES.md`, the plan of record or the README's deciding path fixes it. The line is cited.
   - **DECIDED**: a signed project result or a recorded ruling decides it, at the scope its own sentence states. The
     sentence is quoted with its own "not shown" clause, and nothing is added.
   - **OPEN**: its owner has named the read that closes it, and the owner's record or the plan says what the outcomes
     mean. Both are quoted.
   - **OWED**: no record names the read, or none says what its outcomes mean. The row says what is owed and by whom.
     This design does not write it for them. (New in d2.)
   - **LUAN**: the closing act is a decision that is Luan's. It is a branch, and nothing here assumes an answer.
2. A paper never moves a row to DECIDED.
3. This is a diff against the plan (`PLAN-FINAL-2026-09-02.md`, rows G0 to G11) and the README's deciding path. It adds
   no second plan and no new row.
4. The document is finished when a fresh debate round finds no blocker in it. A blocker is a wrong tag, a quote that
   its source does not carry, a row with neither a record nor an owner, or a sentence that decides something this
   thread does not own.
5. A status line about another thread's work says where it was read: the pull request or branch (its head and fetch
   time are in the table below), who signed the sentence where the record says so, and whether the record is on
   `main`. It never says that a record or a run does not exist. Where this thread read nothing, it says so in those
   words. The owning thread confirms a status line. A debate round cannot, because a reviewer here reads this
   folder's copies and not the owner's branch (`debate/d2-round2-fold.md`). The join thread answered on 2026-12-11,
   and so did the reader thread, the G3 thread, the steps 6-8 thread, row G5's thread and reviewers C and D. They
   confirmed some lines and corrected others: the reader thread corrected all four of its lines, and section 9 has
   the count for each. Lines that rest on G4, G6, R2 and G10 are marked "unconfirmed, owner idle", the coordinator's
   words for them (note N6): they are this thread's reading of what it fetched on 2026-12-10, and no owner has checked
   them. For the G9 re-cut the words "owed (coordinator holds it)" are relayed (note N10). Five days earlier the
   census of 2026-12-06 had listed four of these among the parts with running owners, and R2 first among the parts
   with none. Its list of running owners names
   "G10/RSI (28/44)",
   "G6 (24/26)", "G4 (36)" and "CI-IN/CI1/AGN 640/G9 re-cut (14/29)" (`pack/EXCERPTS-other-branches-1210.md`). Both
   can be true. An owner's answer that reached this thread through the coordinator is printed as relayed, and the
   record it names is quoted where this thread read it. (New in d2.2; applied in d2.3.)

Where each owner's records were read for this draft. Times are Central time on 2026-12-10.

| Owner (signers) | Where | Head | Last fetched | On `main` |
|---|---|---|---|---|
| Join-caller thread (reviewers C and D) | pull request 31 | bea314b3a | 23:37 | no |
| Reader thread (reviewers C and D) | pull request 46 | 33ca19cd0 | 23:37 | no |
| G3 thread (reviewers A and B) | pull request 23 | f9492207b | 23:37 | no |
| G3 thread, landing branch | `claude/land-g3-main-1210` | 93379d561 | 23:37 | no |
| Steps 6-8 thread (reviewers A and B; C and D for read length) | pull request 48 | ae2306a69 | 23:37 | no |
| Battery-owed thread | pull request 66 | 4e11567cd | 23:37 | no |
| G5 build session | pull request 25 | 59fdf84de | 23:37 | no |
| G2 and steps 6-8 thread | pull request 19 | 5fa64d47e | 23:37 | no |
| G6 thread | pull request 24 | 83392dc3a | 23:37 | no |
| R2 thread | pull request 55 | 815445e0e | 23:37 | no |
| G9 re-cut (reviewers C and D) | `claude/g9-recut-1205` | 20a6612ae | 23:37 | no |
| Plan, policies, README, pre-registrations | `origin/main` | 6380fd807 | 23:37 | yes |
| Plan notes of 2026-12-10: rows G10 and G11, row G9's retention read, row G3's two reuse controls. This thread wrote them on Luan's message of 2026-12-10 18:40Z. | pull request 65, this document's own branch | the commit that carries this draft | not fetched | no |

One head moved after d2.3's table. The G3 thread's landing branch went from 2d709726d to 93379d561. Its five newer
commits change one file, an amendment to the CI1 pre-registration, which nothing in this folder quotes. Every other
head is where d2.3 read it.

A second head is moving while d2.5 is written. Pull request 31 is at bea314b3a in this table. This thread fetched it
at 12079f804 (2026-12-11 00:16 CST) and at 20d3e4b42 (00:23 CST). The coordinator's note N19, and what this thread
read on the join thread's branch after it, are in `pack/RELAYS-coordinator-1211.md`.

A finished document is not a settled engine. Of the 46 rows, 23 are FIXED or DECIDED. 14 are OPEN and close only when
their owners run the named reads. 5 are OWED. 4 are Luan's, and section 5 lists those with the decisions that belong
to no single row. No further debate round in this thread can close any of the 23 rows that are OPEN, OWED or Luan's.

What "engine done" means is recorded, and it is not this document's to set. The G9 campaign draft on `main` quotes the
owner's standing order as counting the engine done at "all rows + G9 on origin/main". It records the owner's answer of
2026-10-29, verbatim: "a NOT MET or INCONCLUSIVE G9 does not count towards Engine done, you should start a research and
debate loop right using /webgrab right away if you run into any novel problems." The draft's reading is that engine
done "needs a G9 **MET** disposition of record on origin/main". That draft "stays pre-freeze", and G9 is on hold
(row P18).

## 1. The finding to lead with: what has been counted about forgetting, and what each count is limited to

Never-forget is a pass-or-fail criterion of the engine (row P20a). The counted reads that bear on it are in the table
below. Each is on fixture pools, on synthetic streams or on one posed fixture, and each record keeps live use out of
its claim in its own words (last column). This thread read no counted result on the live brain. The table's seven
rows hold ten reads: three rows carry two reads each, and the second row is listed so that it is not taken for a read
of forgetting.

Read together, they say this much. The reader as built passes its bar on the mean, and at 256 lines most seeds still
lose at least one taught item when a second task is taught; the sized read of that per-seed loss is frozen and on
hold. On two synthetic streams, 32 and 320 joins cost the born units less than a tenth of their memory capacity.
Re-pointing toward joiners drawn by the seed law, at the input gains that read used, costs a readout that was fitted
before the joins and left frozen. A refit on its whole training set wins that back, which in its reviewer's sentence
makes the cost depend on the refit and does not make it free (rows 4 and 5). The install's guard has run in one
counted run, where the equality it proves is against planted answers for two of the protected problems.

d2.2 led with a different sentence: that this thread had read no counted result for never-forget across problems, and
none for any guard. Both halves are withdrawn (section 8). Rows 1 and 6 of the table were on their owners' branches
when d2.2 was written, in files this thread had not opened.

| Read (owner; signers; seeds) | What was held, and what came later | The result, in the record's words | The record's own limit |
|---|---|---|---|
| Width ladder of the event-code reader E.S1 (reader thread, pull request 46; signed by C and D on 2026-12-06; 244 seeds; W3) | Task A's taught items on one reader. Then task B is taught on the same reader, "A for 60 epochs, B for 60 epochs" (W1). | "**All three rungs PASS. The claim binds to 16,384 lines.**" The bar is on the mean drop. The record's own sentences for any wording of it: "A pass means no loss beyond 0.05", never the words "never forgets", and "In this block 220 / 53 / 34 of 244 seeds lost at least one item (at 256 / 2,048 / 16,384), and per-item losses stand beside the bar (above)." The row that its tail opened adds three lines that "must not be hidden in any wording" (W1): "The ladder's pass is a mean pass." "On 7 of 244 seeds, E.S1 lost more than a fifth of the taught items at 16,384." "The cause is unknown (part A exists to find it)." The result's record lists a second sentence it must carry, reviewer D's (W3): "At these SDs the bar almost surely passes if the mean stays near zero, so the result's weight rests on the teeth rule and the B-learned rule. Both held at every rung, by wide margins." | "**It licenses no live use.**" "The claim binds to 16,384 lines on fixture pools. Millions of units need their own rung." The sized read of the tail is frozen and on hold (row P9b). |
| The reader row's confirmatory read, E.S1 against the incumbent reader (reader thread, pull request 46; signed by C and D on 2026-12-05; 320 seeds; Z21) | Nothing came later. It compares two readers on eight problems, and it is listed so that it is not taken for a read of forgetting. | The event-code reader "shows no loss larger than 0.05" against the incumbent on the eight problems. | "Fixture pools of 256 lines only." The reviewers call it a no-loss read and not a benefit claim. Five of its legs are limited in the reading's own words: "R solved c1d on 0 of 320 seeds, so the c1d comparison is against a reader that fails it.", and on the four i.* problems "those four legs could only show a loss". It ends with "No live use" and that no width "above 256 is licensed." |
| Pool-level join rung (join-caller thread, pull request 31; 43 seeds at 32 joins, its "pre-data line confirmed by C and D", and 165 seeds at 320 joins; this thread read no signature line on either reading, the rung's plan calls its seeds "the fresh dev seeds", and the 43-seed record is headed "Rung 5a confirmatory read"; Y23, Y23b, Y25, Y26) | The born units' memory capacity on two synthetic streams, "JOIN's MC-born vs BASE's MC". Then 32 or 320 units join the pool. | Each read is labelled "**NO-HARM**" on both streams. "**32 joins cost less than 10% of capacity on two synthetic streams.**" The same bullet qualifies it: "On multi the gate cannot exclude a loss of half the recurrent entries into born units; rank1 carries the gate." At 320 joins, "A real loss of up to 0.026 at gain 1.0, about 8% of that gain's capacity, is not excluded." | Both records say that no outcome "licenses the live join, which stays Luan's own yes". The 320-join record adds: "The record is owed again if D3's twin replaces the constant threshold." The decision that set the rung up says "it cannot by itself license the live join as a benefit". |
| Retention dose read (join-caller thread, pull request 31; signed by C and D on 2026-12-11; 32 seeds; Z1) | "an already-fitted readout" on the born pool, left frozen. Then joins that re-point entries of the existing pool, against joins that re-point nothing. | "HARM in all four cells". The claim, in the record's scope: "Re-pointing toward seed-law joiners at input gains 0.1-10 (five-gain mean) costs an already-fitted readout on the born pool memory beyond the margin, at 512 and at 1,024 units, on E1's rank1 and multi streams." The record binds every claim to that scope, "never re-pointing in general" (Z2). A disclosure by C and D stands beside it: the born readout is fitted in "an overfit regime", and "the paired HARM stands". | "Grown units' rates on this pool are not measured, so this read gives no bound, upper or lower, on the cost for grown joiners." "The live coin stays OFF (REPOINT_RULE)." |
| Refit-recovery read and replay-coverage read (join-caller thread, pull request 31; signed by C and D on 2026-12-11; 56 seeds and 47 seeds; Z40, Z43, Z45) | The same readout, refitted after the joins: on its whole training set, then on fractions of it. | "RECOVERS (NO-HARM in all four cells)" on the whole set. Reviewer C's sentence, which the record ties to any such result (Z40): "a recovers result makes the coin's retention cost refit-dependent, conditional on replay coverage and a per-readout refit at sleep; it does not by itself make the coin cost-free." Among its "Caveats that bind it": the refit "sees the same training data the born fit saw (best case for a replay refit)". Its note for Luan gives the tail: "Minimum recovered fraction 0.27; up to 3 seeds per cell below 0.5." With half the set or less, "a refit holds no more than leaving the readout frozen". | The coverage read's count is "a count for E1 on this pool, never a live coverage rule", and "E1's streams are stationary, so this tests amount, not recency." (Z43). Full coverage "cannot be met live while sleep replay keeps no percept records in the lake" (Z50). The records' own limits: "whether a refit costs other readouts on the same lines is not measured" (Z40), and "Real coverage on the live brain is not measured" (Z43). |
| Counted re-cut of the unit-source row, with a night phase (G3 thread, pull request 23; reviewers A and B each "signed INCONCLUSIVE, as read"; 8 seeds, three arms; W18, W19) | The held-out records of the other solved problems on the fixture. Then units are admitted, and on every growth seed a certified answer is installed at night: "GROWTH 8 raw, 8 counted", "all on night 1". | The registered endpoint is the solve count, not retention: "counted_solve: GROWTH 8/8, SHAM 5/8, BARE 0/8." Reported beside it: "Harm (admits - k*, k* = 1): GROWTH 0 on 6 seeds, 1 on 2 (50191, 50194); SHAM 0 to 3." The install's guard is part of its transaction (row P13d), and the record carries the guard's result under a label, printed here in full: "fixture plants by live identity: the solved set's ii.xor answers are planted on its live learner and reach c1d as a part answer, so GUARD_OTHERS proves byte-equality of ii.xor's and c1d's held_out against planted answers; ii.twin's is a learned answer." | The label is the limit: for two of the protected problems the equality is against planted answers. "First live use of the sleep install stays Luan's (CONSOLIDATE_LIVE)." K2 quotes reviewer B's sentence for Luan on this same run. |
| Filtered births, and the default draw before them (G3 thread, landing branch; reviewers A and B each signed PASS on 2026-12-09 and on 12-10, both sets of signatures "relayed by the coordinator"; 24 seeds each; rows P4 and P5a) | One problem's own solve on one fixture. The row with several solved actors is still owed (row P5b). | Under the filter: "with no admitted neuron narrowing another pair". For the default draw before it, reviewer A's sign file carries a harm line: "an admitted POOL birth lowered another pair's separation on 9 of 24 seeds (>= 3), so by the pre-registered comeback rule the adopted form carries the pair filter." | That count is zero by construction: "Harm is impossible by construction under FILTERED: a nonzero count is an instrument fault, not a finding" (filter design, r3 fold 4). Reviewer B: "the row shows the filter costs no solves, not that it adds any." Each signed sentence ends its own "Not shown" list with "live use." |

**Dev reads, which their owners do not count.**

- Reader thread, block 50070 (20 dev seeds; wording signed by C and D at d14af8c3; W26). With a third task that brings
  new labels on the same lines, the bounded-replay reader "loses A and B almost entirely". "It is not a never-forget
  mechanism on shared output lines." One clause of that wording is marked "**NOT SHOWN** until the d0-6 restricted
  read reports" (Z19; K1).
- Reader thread, the tail row's part A (the 244 spent ladder seeds; W2). Its label, "EXPLAINED ON DEV: task B's
  make-up explains the tail", is followed by "This is a dev label, not evidence." Reviewer D's wording, "E.S1 forgets
  taught items when a later task's labels are lopsided", is called "a dev finding at 2,048". A dose read in the same
  record is on other seeds, "report-only, E.S1, 20 pre-named balanced non-tail seeds", at 2,048 lines: at task B
  shares of 0.75 and 0.90 "the reader collapses to answering B's majority label". It claims nothing "at 256 or
  16,384 (dose read was 2,048 only)".
- G3 thread, the install's dev gate, third attempt (dev seed 0; W4): "others' held_out byte-equal", a replay that
  "reaches a byte-equal weight digest", and a fresh process whose "held_out byte-equal to the live brain". "Dev only,
  no counted seed." The record adds "no composite probe on this brain", and says its guard results carry the label
  "fixture plants by live identity", the label section 1's table prints in full for the counted run.

**Fixed as criteria.** The plan's reds fail the engine when "an earlier solved problem regresses past its
bound" (G-R9 (v)), when "a mask that unsolves the problem is accepted" (G-R6), and when "the old mapping regresses
past its bound" (G-R3). The lake never drops a record (P4b). The README's steps 4 to 6 measure forgetting on the brain
as built. This thread read no run record for these reds.

**The guards, as their owners' records stand.** Each is a refusal at a commit, and each is on a branch. What a built
guard's record says about the live home differs from guard to guard, so it is given below in each record's own words.

- A taught trial (G3 thread, pull request 23; Z13). For "a problem posed with held problems", amendment (i) of the G3
  pre-registration ends a run "when two trials IN A ROW are refused at the commit for retention", and it counts "an
  attempt alone whose teaching lost a held item". It is "Signed in form by reviewers A and B". How this sits with the
  filter's scoped guard (item 1 below) was asked of the G3 thread. Its answer of 2026-12-11, as relayed (N11): "no
  conflict, different layers. Amendment (i) is the shared-weights Grower's item-by-item retention read
  (Grower._guard_retention); two refusals in a row end the run, with no unscoped bound. 184f75957 is the posed path's
  held-silence check on births. Today a held problem gets that read only through run_held_arm (growth_campaign.py
  ~1016, 2c9607d62); the plain arm and sequence runners pass no held=."
- A join (join-caller thread, pull request 31). The decided design, r3: "The join is applied first on a copy inside
  the sleep transaction and commits only if the solved predicate and the retention bound on earlier problems hold."
  As built there the check "is per join, before and after", and "Nothing is compared against a score taken at save"
  (the join thread's checks of 2026-12-11; Y4).
  That branch's census limits what the check can show today (Y29): "a join or leave row's held read judges nothing
  about the wiring today and may not be cited as no-harm evidence; a lost held item still holds the join or leave."
- An install (G3 thread, pull request 23). Its design asks that "every other posed actor's held_out.v1 record is
  byte-equal on the staged copy". It is built and dormant: "`CONSOLIDATE_LIVE`: no live caller, and the live home
  refuses the op by name." (W24). It has run at its dev gate and in one counted run (the table above; row P13d). At
  the second dev-gate attempt the guard refused, and the record reads: "The refusal measured the copy, not the
  install." The fixture plant behind that refusal was rebuilt on 2026-12-10. The record's heading is "A + B confirmed
  the build d387d69da (2026-12-10 08:57Z, relayed); wording folded", and its claim is: "the guard refuses an install
  that would move a dependent composite's recorded held answers (alpha Q on c1d's id, right on the 4 combos, not
  solved on its held items)". The label beside that claim ends "the guard compares bytes, not correctness." The same
  record closes one debt "FOR THIS FIXTURE ONLY" and keeps another: "Still owed before any Part D composite claim:
  c1d's own Part D composite with a taught unit." (W27).
- Binds and admits on the posed path (G3 thread, pull request 23). The G3 thread's answer of 2026-12-11, as relayed
  (N11): "Partly built on PR 23 since 12-06, all dormant: retention read over every other actor via the held_out.v1
  digest (shared admit + consolidate GUARD_OTHERS), grown-output band rows (a)(b), and live refusals
  READER_RULE_LIVE, READER_BAND_LIVE, PA1_RULE_LIVE, COLD_TEACH_LIVE, CONSOLIDATE_LIVE. Not built: out-of-trial
  deposit guard (gap iii, needs Luan's yes) and on-demand seeded-hash projection." The words "all dormant" are that
  answer's. What this thread then read on that branch (W20 to W25), record by record: two word a condition on a new
  live bind, "a new bind on the live home without label_margin_v1 is refused" (W20) and a new live posed bind "must
  also carry `reader_band`" (W21); two open with the word "Dormant" and a refusal by name (W22, W23); the install's
  reads "no live caller, and the live home refuses the op by name." (W24); and the copy of the shared admit carries no
  line about the live home (W25). Three of them carry the words "Live use needs Luan's yes" or "Live use still needs
  Luan's yes". The shared admit's condition is "After a silent admit, every solved actor's held_out.v1 must be
  BIT-identical." That two guards are not built is the G3 thread's answer as relayed; this thread found no record of
  it at that branch's head. The census of 12-06 had printed
  these guards as "Nominal owner G3, not started", and of the deposit guard it says "build needs Luan's yes (c)".

**Not decided, across problems.**

1. Admission of a new unit. "the scoped door read is the guard; the unscoped bound must not gate (it refused every
   birth, silent ones included; 184f75957)" (filter design, r2). The door therefore judges a birth on its own problem.
   The cross-problem row is owed "before any live use": "the breadth-vs-held-silence row (several solved actors whose
   held texts overlap P's) and a second fixture" (reviewer A, 12-10).
2. Teaching a reader on shared lines. The counted ladder passes on the mean and shows a per-seed loss (the table
   above). The sized read of that loss is frozen and on hold (row P9b). For a third task that brings new labels, the
   one signed sentence says the bounded-replay reader "is not a never-forget mechanism on shared output lines" (K1).
3. Re-pointing at a join. Under the lane ruling of 2026-10-29 a join re-points entries of the existing pool: "each
   such entry is retargeted to pre = N with probability 2/(N+1)". The join thread measured what that does to a reader
   that is not retrained, and its reviewers C and D signed the reads on 2026-12-11 (pull request 31, not on `main`):
   "HARM in all four cells" with the reader frozen, and a recovery only when the reader is refitted on its whole
   training set (row P20b). Both reads are for joiners drawn by the seed law, and give no bound for grown joiners
   (section 1's table, rows 4 and 5). Their ruling: "Retired permanently: the coin with a frozen readout, and the
   coin with a refit on fewer rows than features." On the live path re-pointing is off, and the live join "REFUSES
   coin=True unless refit_coverage is 1.0 (no live full-coverage refit exists, so the live caller passes neither)".
   A join without re-pointing "has NO connection 2 at all", and the reviewers recommend "no live join until the
   NOCOIN contrast reads" (Z50). As built, "no live caller is wired (joins are off)" (Y4), and the decision of
   2026-12-05 reads: "The join stays unwired on the live path until a contrast exists."
   A leave is a mask, and "No path reverses a leave yet" (r5). (Rows P6b, P6c, P6d, P6f and P20b.)
4. The guards for first live use. The census of 12-06 listed three: "retention read over every solved actor", an
   "out-of-trial deposit guard" and an "on-demand seeded-hash projection row". By the G3 thread's answer, as relayed
   (N11; the guards paragraph above), the first is built and dormant, and the other two are not built. What each
   built guard's record says about the live home is in that paragraph, record by record (W20 to W25).
5. Earlier readers on a grown pool. In the join's transaction the readout is read "with a zero weight for the new
   unit, by name". Elsewhere, the design says, "refused until rebuilt" stands, a rule it takes from the G9 re-cut.
   The decision of 2026-12-05 at 11:33Z makes the rest its own row: "A widening law for the rank-coded learner is
   its own row (G9's widening needs it); it is not this contrast." As built on the join branch then, "no
   readout-widening rule was chosen or coded" (Y21). The same record goes on: "That part was to come from the
   landing thread's readout-width growth."
6. Copy-form transport. The join design names it as a blocker: "copy-form transport (`transported_encoder`)
   overwriting a joined row" (rows P6b and P8b).
7. Return weights in a composed problem. The G10 composition design answers its owed retention line for composite
   rows and says: "It does NOT answer it for bare-label rows, where that owed line stands." (G10 thread; unconfirmed,
   owner idle.)
8. Sleep plasticity and pruning. Row G6's reads (row P13c). P4d lists "a sleep-pruning or sleep-plasticity benefit"
   under "Not claimed".
9. Luan's decision 2 (row P20b) is open.

d1's rule B said never-forget "is kept by guards at the door" and that a change is "refused if it moves" a solved
answer. That was one option of decision 2 written as a rule of this design, and it stays withdrawn. The guards above
are their owners' records, each for one kind of change.

## 2. The engine in one page

P4d, in short: the brain is one network that lives in the one lake. For a problem it cannot solve it grows new
neurons, feeds them into a separate spiking reservoir, and may copy weights into it. Readout neurons read the
reservoir, are tuned by the brain with a learning rule, and return their answer to the brain. Growth happens only
while the problem's solved test fails and pauses at a budget. After a solve, sleep prunes and saves.

The life of one problem, with the register rows that carry each step:

1. **Posed.** The problem, its solved test and its budget are fixed when it is posed (P2).
2. **Attempted.** The problem's reader is taught (P9b).
3. **Diagnosed.** A certificate reads the taught items on the current code (P3a). G3's frozen pre-registration (2.4)
   has five outcomes, not the three d1 gave: contradictory data (no growth; the problem is kept open for new
   teaching); a state deficit (memory-kind candidates); a capacity deficit (growth licensed); a separating witness (no
   growth; attempts under a cap, then the state LEARNING-RULE DEFICIT); and unresolved (no growth; attempts under the
   same cap).
4. **Grown**, when licensed (P4, P14b), **and guarded** (P5a, P5b). The new units feed the reservoir (P6a, P6e), and
   the brain may transport weights into it (P8a, P8b).
5. **Taught again; repeat or pause** (P3b, P12).
6. **Slept.** Prune and save (P13a, P13c). By the decided join design a kept unit joins the reservoir at this point.
   Joins are held back today, and their form is not settled (P6b, P6c, P6d, P6f). A certified answer is installed
   only if Luan says so (P13d).
7. **Returned** to the brain (P11, P11c).
8. **Restarted.** A fresh process answers from lake rows alone (P1).

Luan's four goals for the engine, and the rows that hold them:

- **Never forget.** Section 1 and rows P20a to P20c.
- **Recursive self-improvement and self-directed problem solving.** Row P17. Plan row G10 adopts the G10 thread's
  record as it stands: "none on `main`, so nothing in this row is claimable yet", and "Not yet pre-registered."
- **Compose first, grow only when needed.** Growth needs a certificate (P3a). Composition is rung C of G10, which the
  plan row records as "blocked on routing". Which growth form survives is owed, and the coordinator parked it (P9e).
- **Scale to millions and billions.** Row P16. Plan row G11 is "Not yet pre-registered."

## 3. The register: 46 rows, one tag each

### 3.1 FIXED (17)

| Row | Part | What fixes it |
|---|---|---|
| P1 | One lake, one journal, restart from rows | P4b. P4d: "Units are journaled into the lake when grown"; the reservoir's "seed, learned deltas, transport record and fed-in neurons are lake records, and a restart rebuilds it exactly". Reds G-R9 (iv) and (vi). |
| P2 | A problem, its solved test, its budget | P4d: the solved test is "fixed when the problem is posed and scored on data the growth did not fit". Plan row G2: "Each problem pre-registers its SOLVED predicate and its growth budget before any run." |
| P3a | First growth needs a certificate; contradictory labels never grow | Plan row G3, "Trigger": "A MULTICLASS inseparability certificate matched to the learner's argmax", and "Contradictory labels are a data diagnosis, not growth." P4d: "Grow only while a problem's solved predicate fails". |
| P6a | Fed units go into the one reservoir | P4d: the brain "feeds them into the LIQUID RESERVOIR". That is the directive. The join thread's record of how it stands today (pull request 31; Y21), signed by reviewers C and D on 2026-12-05 at 11:33Z: "With the join held back, grown units do not enter the live reservoir at all: fed units get no wake-tick feed, and the posed path reads a reset fork." The join design's r4 says where the feed runs: "the actor-carried feed through `percept_fed` on F32's reset fork of THE reservoir. No wake-tick feed is invented. What is still missing is F32 landing and the posed-door pools retiring." |
| P7a | The reservoir, as a part | P4d. It is owner-drawn, so a null never deletes it (quoted in section 4, K2). |
| P8a | Weight transport is permitted | P4d: "Weight transport into the reservoir (copied values or driving activity) feeds its activations; the e-prop invariant's transport stays forbidden." |
| P9a | Readout neurons, as a part | P4d. Plan row G5, "Readout neurons (connections 4-5; added 2026-09-25)". |
| P11 | The return path, as a part | P4d. Plan row G5: readout neurons project back "through a declared port (FR-012) with plastic synapses, never into the action gate". Read on `main`: a class `GrownReturnPort`, "Plastic afferents on ACTUAL born targets; the frozen input/out tables remain distinct." (Z39). Read on the steps 6-8 thread's branch (pull request 48; Z38): reviewers A and B decided the port's rule at an episode boundary on 2026-12-06, option H, "carry across TAUGHT episodes by design; every JUDGED read starts from a reset port on a rollback copy", and it is "built e214622a on PR 48". The census of 12-06 lists the plan's return-path build as work that "Needs G3's feed (a solved posed population) and the D10 Path X/Y ruling" (item 7). Row G5's thread and the G3 thread both answered on 2026-12-11, as relayed (N9 and N11), that the port is part of connection 6 (section 7, item 8). What that makes available, in the words of row G5's pre-registration on pull request 25 (W12): "growth/grown_code.GrownReturnPort provides real plastic return attachments.", and "These available paths are neither a D1 result nor a registered D2/Part C campaign." The steps 6-8 thread confirmed this row's status line on 2026-12-11, as relayed (N8), and named one debt that its record also carries (K5). |
| P12 | Pause at the budget | P4d: "at the limit the brain reports UNSOLVED, stops growing, and keeps the problem OPEN to retry after sleep or new teaching". |
| P13a | After a solve, sleep prunes and saves | P4d: "a prune removes a unit from the active network, never its lake record"; "the solve requests sleep from the daemon's one scheduler". Plan row G6 (d). |
| P13b | The three sleep capabilities retired on 2026-10-13 are not incumbents for G6's reads | Plan row G6 (a), dated 2026-10-28 "(owner #1039)": "the three capabilities retired on 2026-10-13 (automatic replay/deposit, Benna-Fusi rest/rebind, automatic `attractor.sleep` learning) are not incumbents to measure here". The plan line fixes only that. |
| P14a | Organizing unit: grown columns on an anatomical map | P4d, "owner decision C". Plan row G7. |
| P14e | An unlabeled grown neuron is refused | P4d's provenance check: "an unlabeled unit is refused". Red G-R7. |
| P15 | "Raw-frame input (CI-IN)" | README, "The deciding path", step 2: "A fixed 700-channel frame source on a dedicated brain, an owner-ruled change that also versions the lake's percept encoding." The ruling's own record was not read by this thread (section 7). |
| P18 | Order of experiments | README, "The deciding path", steps 1 to 8, ending "The full-engine test (G9), last". The order is what is FIXED. Two pauses are status, each with its source. Step 3: "PAUSED 2026-12-02 (owner, verbatim: \"Pause step 3 and go to step 4\")" (tasks.md, T129). The same line gives the reason (W17): "red (a)'s planted look-ahead reads NOT MET through the ENC input map", "so the miss is pin-caused", and "No registered datum was read." G9: "G9 does not freeze and spends no confirmatory seed until the new readout-encoding row (\"Redesign how posed problems read the reservoir\") decides" (G9 re-cut, R1.21, "reviewers C and D, reversible"; branch `claude/g9-recut-1205`, not on `main`). A second line of the re-cut gates G9 as well (R1.22; W16): "So G9 needs at least one multi-turn problem with that label before any reservoir-crediting arm can be read." Reviewers C and D confirmed both lines on 2026-12-11, as relayed (N10): "The lifting amendment must address both." |
| P19 | The engine's own gates | P4d, "Gate specification": an engine-works red, a reservoir rebuild check, a provenance check, and the drawn connections as manifest ports. "Count each before promoting". |
| P20a | Retention is a pass-or-fail criterion | Reds G-R9 (v), G-R6 and G-R3, quoted in section 1. |

### 3.2 DECIDED (6), each in its record's own words

| Row | Part | The record |
|---|---|---|
| P4 | Unit source: the default draw, on one fixture | Reviewer A, 2026-12-09: "On 24 fresh seeds of one fixture (i.S1C0, cold-key teaching, no nights in the teach phase, dev brain seed 0), growing new neurons from random-feedback births with a random pick let the brain's own reader learn and hold the problem on 23 of 24 seeds, against 0 of 24 for today's per-text witness target (exact one-sided McNemar p = 1.2e-7). Not shown: that these births beat a single random birth (SHAM, report-only, also 23/24); any other fixture or scale; live use." The same file's harm line: "an admitted POOL birth lowered another pair's separation on 9 of 24 seeds (>= 3), so by the pre-registered comeback rule the adopted form carries the pair filter." Consequence, same file: the per-text target "loses the P2 comparison and retires as the default draw". Reviewer B also signed PASS (signatures "relayed by the coordinator"), with: "SHAM equalled POOL, so the claim is about the birth form (random-feedback target), not the pool or any selection." Not on `main`. |
| P5a | Guard inside one problem: the pair filter, on one fixture | Reviewer A, 2026-12-10: "On 24 fresh seeds of one fixture (i.S1C0, cold-key teaching, no nights in the teach phase), growing new neurons from random-feedback births, keeping only a birth that separates the stuck pair without narrowing any other pair, let the brain's own reader learn and hold the problem on 24 of 24 seeds, with no admitted neuron narrowing another pair. Growth was refused at 3 of 27 offers and those seeds solved at a later draw. Not shown: that the filter adds solves over unfiltered random births (SHAM, report-only, also 24/24); any other fixture or scale; live use." Reviewer B: "On this fixture and platform key, filtered births keep the learned solve on 24 of 24 seeds; SHAM (report-only) also reads 24 of 24, so the row shows the filter costs no solves, not that it adds any." Not on `main`. |
| P6b | When a fed unit joins, that it can leave, and that joins are held back | All on the join branch (pull request 31), not on `main`. Join design r3, "DECIDED (reviewers C and D, two rounds, each argued the other's side)", a "Reviewer-level decision under Luan's standing debate rule of 2026-12-05 08:39Z (reported to Luan after)": "A fed unit joins at the first sleep review that keeps it." And: "Leaving exists. An append-only \"leave\" row applies a reversible mask." Its fifth round adds: "No path reverses a leave yet". The same reviewers' decision of 2026-12-05 at 11:33Z (Y21): "The join stays unwired on the live path until a contrast exists. The timing rule stands (join at the first sleep review that keeps the unit). The first live join is Luan's own yes." Their ruling of 2026-12-11 on re-pointing is in row P20b. The r3 design names a blocker that is not its own to clear: "copy-form transport (`transported_encoder`) overwriting a joined row" (row P8b). |
| P6d | Pool size: the reservoir may grow past 256 units when fed units join it | Two owner records, in date order. (1) The G3 pre-registration on `main`, "DATED ADDENDUM 2026-10-29 (owner growth target for the N > 256 arm; pre-data; no G3 data read)" (Y2). Its "Owner answer, verbatim", which it says was "relayed by the launcher from the owner's chat", is: "Grow steadily to build new neurons to eventually gain cognition and consciousness". It gives "the launcher's binding reading": "The target is STEADY growth with NO CEILING. Reservoir growth is not capped at any N." (2) Luan, 2026-12-10 21:03Z, in the project chat, relayed to this thread by the coordinator: "The reservoir may grow past its current 256 units when new neurons join it". The plan row on `main` still says the arm waits for the owner "to ratify a growth target inside the reservoir", and the policy table still says "growth INTO the reservoir awaits an owner-ratified target". The battery-owed thread corrects both on pull request 66 (Z26, Z27; not on `main`), and its plan note adds: "The determinism red applies at EVERY tested N (C15)." Its list of what is still owed: "the fed-unit-joins-the-reservoir build; the second hard N = 256 in reservoir/recurrent_pool.py _encoder_shaped (addendum's last line), if not yet removed; and the determinism red at each measured N (257, 512)". Neither owner sentence states three things, which are listed here and not asked: a scratch-only or a live scope; units born inside the reservoir without a join; how a joined unit is wired (row P6f). One hold sits beside the addendum (section 5, item 7; section 7, item 6). |
| P7b | Which pool, and its form | Luan, 2026-12-05 01:19Z, in the project chat, answering the coordinator's question whether the every-tick reservoir is the reservoir: "I approve all as recommended". The ruling note's reading of what that settles: "THE reservoir is `Brain.reservoir`, the pool `make_reservoir(seed)` builds and the default tick drives (since D14)." Luan, 2026-12-05 04:56Z: "I approve all 3 as recommended". The record's reading of that, which is the coordinator's and not Luan's words: posed problems "run on a per-episode `copy.deepcopy(brain.reservoir)` with the live pool and the lake unchanged". Form, plan row G1: "selection record 0bd1de7: winner g1 LSM {k 8, w 0.25, lambda 0.9, g 4, T_in 1}". |
| P14f | T3: the form of the distance kernel | G4 record on `main`, "RECORD 2026-10-07 -- T3 campaign (P2): planted stage holds, H01 reads RED-exp, K = mixture" (Z28): "**T3 reads RED-exp (K = mixture, upgraded from the exponential, a = +1).**" And: "Under the owner's item 7 the literal clause reads RED-exp: the Gaussian is deleted as the attachment rule's kernel FORM, the mixture is adopted, the owner is told (Q2)." Its own limit, in the next sentence: "Observed kernel = anatomy times reconstruction completeness (2.1), not separated here." What it leaves gated: "Part B, B2 and C stay gated by A13 (T3 READ, K != none: met)." |

Rows P4 and P5a were read on the G3 thread's landing branch (section 0's table). The G3 thread confirmed on
2026-12-11, as relayed (N11), that they are "only on the landing branch". Row P14f rests on a G4 record, and G4 has no
running owner: it is unconfirmed, owner idle (rule 5).

### 3.3 OPEN (14): the owner's read, and the outcome readings already written

| Row | Part | Owner | Candidates | The read, and where it stands | What its outcomes mean, quoted |
|---|---|---|---|---|---|
| P3b | Repeat rule inside the loop | G3 thread | "the literal loop (grow after every unsolved attempt, the owner's rule) and a certificate-gated loop (grow only while the certificate still fires on the augmented code, otherwise attempt again)" | G3's loop arms, "each against the presized and random arms at matched final size" (plan row G3; pre-registration 2.6, frozen on `main` by commit 1d99ff461). This thread read no run record for them, and the G3 thread confirmed on 2026-12-11, as relayed (N11): "no run record (only runners, T0 baseline, C9/C10/C16)." A dependency logged on the G3 thread's branch on 2026-12-05 (reviewers C and D; Z14): the eligibility screen "must be RERUN under whichever reader is adopted before any grown-arm contrast is read, or growth may be credited for the reader's gain". | Plan: "a literal-loop gain that the presized twin matches is L2's null again, not a growth gain." Red G-R3: "the loop reports solved on a constructed unsolvable problem or does not pause at its budget". For a null, K2 quotes two reading rules written since. |
| P6c | Join form: joined, or kept feed-only | Join-caller thread, reviewers C and D (pull request 31) | Arms "FEED, JOIN, JOIN-RAND, and **JOIN-PERM**" (contrast text r2; Y20). Two more by a signed amendment of 2026-12-11 (Y28): JOIN-NOCOIN, a join that re-points nothing, and FEED-KEPT, which the reviewers call "instrument-only". | Frozen on 2026-12-05 (Y18) and on hold. Its deciding block is unspent. The decision of 11:33Z that day (Y21) takes the comparison off one-turn problems, "JOIN vs FEED is NOT run there", and splits it into a pool-level rung and a posed rung. Of the pool-level rung the decision says "it cannot by itself license the live join as a benefit". That rung has run (Y25, Y26). Its reads are on the pool's memory capacity, and each is labelled NO-HARM on both streams: "**32 joins cost less than 10% of capacity on two synthetic streams.**" (43 seeds), and at 320 joins the born units lose "less than 10% of capacity on two synthetic streams, on the five-gain mean and at gain 1.0" (165 seeds), where "A real loss of up to 0.026 at gain 1.0, about 8% of that gain's capacity, is not excluded." Both records say that no outcome "licenses the live join, which stays Luan's own yes". What re-pointing costs "an already-fitted readout" is a different read (row P20b). For the posed rung the join branch's record reads "Nothing of 5b is built or pinned now." (Y23c), and the join thread confirmed on 2026-12-11 that this still holds (note N5). The reason nothing can be read on the frozen comparison today, in its reviewers' words: "no grown population" (Z50). | Contrast r2: "A null writes a NULL-RECORD with scale axis **m = joined units** and owes ONE 10x retest on that axis before any deletion proposal". On one-turn problems: "No NULL-RECORD is written, and a one-turn null never counts toward dropping the join." For re-pointing as one part: "Whether it earns its place is the NOCOIN contrast's question" (Z50). |
| P6e | Feed charge (connection 2) | G3 thread | "fed; the same neurons read directly by the readout (no reservoir); a feed from norm-matched random units" | Plan row G3's feed arms. This thread read no run record for them, which the G3 thread confirmed on 2026-12-11, as relayed (N11; row P3b). | Red G-R3: "the fed arm (connection 2) does not beat the same neurons read directly and a norm-matched random feed". |
| P7c | What carried state or recurrence changes | Section 4, K3 | Section 4, K3 | Section 4, K3 | Section 4, K3 |
| P8b | Transport form and charge | G9 campaign. Of its re-cut the coordinator's note says (N10): "The G9 re-cut has no running owner, so print it as owed (coordinator holds it)." | Copied values, or driving activity: "both forms as arms" | G9's arm: "the transport neutered (a norm-matched random matrix for the copy form; the brain's drive time-shuffled for the activity form)". G9 is on hold (P18). A blocker named in the join design's r3 (pull request 31): "copy-form transport (`transported_encoder`) overwriting a joined row". | "P2 keeps one transport form." Transport "lapses only on its own measured failure, the whole engine failing G-R9 (i) or G-R9 (ii)'s transport neuter changing nothing" (P4d). |
| P9b | Reader rule when label sets share lines (K1) | Reader thread, reviewers C and D (pull request 46) | "either E.S1 as built (reader 2e123eeb) or one fix named by part A", to be "Fixed by a dated line before any fresh seed is claimed" (W1). The reader thread on 2026-12-11, as relayed (N7): "no candidate yet (F2, Fa, Fb, FkK64 each fail a judged dev bar; growth g1 pending)". What this folder's copy of the tail-fix design carries for them (`pack/T131-TAIL-FIX-DESIGN-DRAFT-1206.md`, dated lines d0-2 and d0-4): "F2 alone can never be pinned: it fails the keeping half"; "Fb fails the three-task bar (0 of 20)."; and for Fa a word that is not a fail: its ladder cell is not read, "which is not a pass". FkK64's result is block 50070's signed sentence (K1). | The tail row's part B, "the per-seed bound (confirmatory, fresh seeds)", in a pre-registration frozen on 2026-12-06 and "confirmed by C and D at d582f498" (W1). It judges the rungs "256, 2,048 and 16,384" on one block of 400 fresh seeds, 49568-49967, and reads 65,536 "report-only, on the block's first 120 seeds". It is on hold by the reviewers' choice of 2026-12-06 12:09Z: "Block 49568-49967 is held, and a reader fix is designed first." The hold has an end: "if no fix is pinned by 2026-12-31, part B runs on E.S1 as built with this block." (W2). What the frozen text does not hold yet, in the same ruling's words: "A lopsided-B judged cell is added to part B (for example B share 0.75 at each judged rung, under the share bar), by a dated amendment together with the new candidate line and pin." For K1's three-task cell, the tail-fix design's dated line d0-2 says: "In part B it becomes a judged cell on fresh seeds (tail = drop above 0.10 on A or B; C must be learned)." That line is in this folder's copy of the reader thread's draft of 12-06, and d2.3 was wrong to say no such line had been read. The block that is running today is a dev read (K1). | Bar, per rung: "The one-sided 95% upper bound (exact binomial, Clopper-Pearson) of the share of tail seeds must be at most 0.05." "A rung passes with at most 12 tail seeds of 400." The only wording a pass may carry: "at most about 1 in 20 seeds loses more than a tenth of its taught items", and "P4b's goal stays zero loss; this bar is a test line, not the goal." How far a pass binds: "As in the ladder: the largest rung with every rung below it passed." Above that: "Either a full 65,536 rung (choice (a)) or the rung on Luan's machine (choice (c)) is owed before any live use above 16,384." The record's own expectation (reviewer D): "E.S1 as built is expected to fail this bar. That is consistent with the signed mean pass, and live adoption needs both bars." |
| P9c | Tuning port (connection 5) | Plan row G5. Its build session's branch is pull request 25. The census of 12-06 prints "G5 thread finished" beside the return-path and Part C designs (item 7). A G5 thread answered this row's status lines on 2026-12-11 (note N9). | The producer arm RSTDP_BRAIN, read against RSTDP_NOTUNE, a neutered producer and a shuffled one (pull request 25; W9). A later amendment adds the arm RSTDP_BYPASS and a second red: "PD-R1b is MET iff contrast(RSTDP_BRAIN - RSTDP_BYPASS) is MET" (W11). | "a neuter-A/B on that port shows the brain's tuning charges the readout (P3)" (plan row G5). G5's pre-registration on `main` keeps an owner question open: "Who tunes the readout neurons (connection 5)?" Today "the signal is the teacher's external reward d", and "Until the owner answers, Part D's claim is limited". d2.2 said this thread had read no later answer. Row G5's thread corrected that, as relayed (N9): "Connection 5 is answered by design (:602 option (a)): the named producer is the DopamineNuclei arm RSTDP_BRAIN (:1284-1291), read by PD-R1 (:1218) and PD-R1b (:1414-1421), on owner item 9 as relayed by board #123 (original unread, :1725-1727). Not measured. Live routing is a G9 charge (:1290)." The words "answered by design" are that thread's. What its file carries on pull request 25: the freeze precondition offers two ways, "Either the owner accepts external feedback for connection 5 (and the limit above is lifted by the owner's words, quoted), or the amendment names three things", the first being "the brain PRODUCER of the tuning signal" (W7), and the file takes the second. The producer "EXISTS on the live tick", while "the live routing of that output into the learner is the missing connection, a G9 charge." (W10). The owner item it rests on reaches the file second-hand: "Board #123 is a G5 WORKER NOTE relaying OWNER_DECISIONS_2026-10-04.md items 9/10, not an owner message.", and "The original decision file is UNREAD;" (W13). Status: amendment AMD-5 of 2026-12-05 "holds the D1 confirmatory block and pauses dev runs" (Z24), and under AMD-1 "A D1 result read under AMD-1 holds only until growth into the pool (T117a) lands on main." (Z23). As relayed (N9): "No D1 result exists yet; SOURCE_BINDING still None." | Red G-R5: "neutering the brain's tuning port leaves the readout unchanged". P4d: "A connection that charges nothing is reverted, reported, and stays build work (P0)". The Part D red on pull request 25 (W9), on any of its contrasts NOT MET: "nothing is credited as connection 5, the producer adaptor is reverted (P4d), the readout neurons stay." Since amended there (W11): only both of its reds met give "the brain producer tunes". |
| P9d | Which tuning rule | Plan row G5 (see P9c) | Each "an arm against `OnlineReadout` (delta)": a trace-delta challenger; STDP with L1b's controls; predictive coding "by ADOPTING `readout/predictive_coding.py` (P2)"; topographical clustering by adopting `reasoning/spiking_som.py` | Plan row G5's arms. This thread read no run record for them, and row G5's thread confirmed on 2026-12-11, as relayed (N9): "no rule-arm run (D1 never ran)". The D1 confirmatory block is held (row P9c). | Red G-R5: "the challenger loses to the delta readout, or its gain survives a shuffled teaching signal or neutered coupling". P4d: "one tuning rule per readout job". On pull request 25 (W9, red PD-R3), for a rule that does not meet its contrast: "R's implementation is reverted and the incumbent stays; ties keep the incumbent." |
| P11c | Return path charge (connection 6) | Plan row G5 (see P9c); G9 campaign | None named | "neuter the return path, and the brain's own next answer and next attempt must change, measured against a time-shuffled return" (plan row G5). Row G5's pre-registration assigns the read (pull request 25; W9): "PD-R4 (the return path, connection 6) and the feed neuter belong to D2 (D.6); not read in D1." Row G5's thread, as relayed on 2026-12-11 (N9): "the return-path charge PD-R4 belongs to D2 (:1229) and has not run." The G3 thread on the posed path's port, as relayed (N11): "C16 exercised only the neuter half; the full charge is not shown." What was read about the port itself is in row P11. By W12 the paths available today "are neither a D1 result nor a registered D2/Part C campaign". The row stays OPEN because the plan's red says what the outcomes mean and the owner's record names the read. | Red G-R5: "neutering the return path leaves the brain's own next answer and attempt unchanged against its time-shuffled twin". |
| P13c | Pruners, mask search, sleep trigger, longer sleep | G6 thread (pull request 24), and the R2 thread for task T103 (pull request 55). Both unconfirmed, owner idle: this thread's read of 2026-12-10 (rule 5). | Plan row G6, (a) to (e) | Row G6's arms, "after R2/R3". The R2 sleep replay test "blocks G6's deciding read, so blocks G9" (census of 12-06, item 1). Read since: on the R2 thread's branch (pull request 55) task T103 is ticked, "T103 MET, cloud platform (P1-P3, 24 seeds)", and it is "not a live-brain claim" (Z30). On the G6 thread's branch a note of 2026-12-06 says "G6 part (b) has no deciding run (no solved posed population exists)" (Z32). | Red G-R6, for example "a mask that unsolves the problem is accepted" and "extended sleep gives no registered held-out capability gain over equal-compute replay/plasticity controls". |
| P14b | T1: a column batch against single neurons, a presized network and random attachment | Section 4, K2 | Section 4, K2 | Section 4, K2 | Section 4, K2 |
| P14c | T2, and T4's wiring half | G4 thread. Unconfirmed, owner idle: this thread's read of 2026-12-10 (rule 5). | The H01 prior against shuffled positions; rule-grown wiring against random attachment | Plan row G4. Read in part (pack part D of `EXCERPTS-join-picking-1210.md`). A closing record of 2026-12-05: "G4 Part B ends REFUSED", read there as "REFUSED. This is a blind instrument, not a null (P8 item 4). Nothing is said about H01's wiring." A dated line of the same day, "decided by reviewers A and B over two rounds, both signed": "the positive control is REFUSED (insensitive instrument) at this design", and "T2 stays NOT RUN". The Part D design, second round: W1 "passes NO partner sets, so the shared-partner term is OFF (beta inert) until Part B2's record". T3 has run (row P14f). | Red G-R4, for example T2: "growth with the H01 prior does not beat the same prior with positions shuffled (the H01 prior is then reverted and the map part of C deleted, the owner told; POLICIES P4d)". |
| P14d | T4's task-score half | G9 campaign. Its re-cut is "owed (coordinator holds it)" (note N10; row P8b has the sentence). | Rule-grown wiring, imposed columns, random attachment | G9. On hold (P18). | Red G-R9 (vii): "rule-grown wiring scores below imposed columns (a decision-C red, under POLICIES P4d's null rule)". |
| P20c | The mechanism that keeps answers across problems | G9 campaign for the engine-level read (for its re-cut, see row P8b). Each guard has its own owner (last column). | This thread read none named as one mechanism. The guards of section 1 are the parts on record, each for one kind of change. | The G9 campaign, which red G-R9 (v) judges on this point. The red is in the plan on `main`, and G9 is on hold (row P18). A plan note of 2026-12-10 adds a procedure. This thread wrote that note on its own branch (pull request 65, not on `main`; section 0's table) on Luan's sentence "Add a retention endpoint to row G9 (decision 3).": "The registered problems are taught to one scratch brain in a registered order, each solved or paused at its budget and followed by its sleep and save. After the last one a fresh process answers the FIRST problem again, with learning OFF, no regrowth and no new teaching." The note's own limit: "No seed is read under this note before the campaign pre-registration carries it." The same note says the deciding path "also measures forgetting on the brain as built before G9 runs (README steps 4 to 6; CI1, T130)". The counted reads in section 1 are on fixture pools, on synthetic streams and on one posed fixture, and each keeps live use out of its claim. d2.3 tagged this row OWED and said that no record this thread read named one read "on the live brain". By the plan's G9 row the campaign is "Run in scratch brains (throwaway homes, never the live lake)". Round 3 pointed out that the row's own cell named the campaign and its red (section 9), so the row is OPEN. | Red G-R9 (v): "an earlier solved problem regresses past its bound". By the same note, the difference between the engine and its presized twin on that score is "a REPORTED contrast", and "It is not a G-R9 clause and it gates nothing: what growth has earned if a presized brain keeps as much is the owner's question, on that evidence." Where each guard's own read stands: G3 thread (section 1, items 1 and 4; rows P5b and P13d), reader thread (item 2; row P9b), join-caller thread (item 3; rows P6c and P20b), G10 thread (item 7; unconfirmed, owner idle), G6 thread (item 8; row P13c; unconfirmed, owner idle). Item 5's widening law is "its own row". Luan's decision 2 bears on all of them (row P20b). |

### 3.4 OWED (5): no record names the read, or none says what its outcomes mean

| Row | Part | What is owed | By whom |
|---|---|---|---|
| P5b | Guard across problems | "Still owed before any live use: the breadth-vs-held-silence row (several solved actors whose held texts overlap P's) and a second fixture." The fixture is described where the row was first owed: "it needs a report-only fixture where several solved actors' held texts overlap P's". No record this thread read says what that row's outcomes mean, and the G3 thread confirmed that on 2026-12-11, as relayed (N11): "a report-only fixture, with no outcome meaning written." | G3 thread, reviewers A and B. "First live use is Luan's." |
| P9e | One reader and one growth form (P2) | Two reader lines exist on branches: the reader thread's event-code reader E.S1, and the posed path's rule `label_margin_v1`. This thread read no record of how they combine or which survives. Three growth forms answer one finding: a reader widened by joined units, grown units inside the readout, and G10's rung C. The growth draft lists "O1: mechanism choice with G3 and G10 rung C (coordinator)." No A/B is written in what this thread read. | The coordinator, who parked it on 2026-12-11 "until the filtered-births guard row and the T4 reader settle" (relay N3). |
| P11b | Who answers when no problem is named (K4) | No record this thread read designs the choice among posed readers for an input that names no problem. | "PARKED by the coordinator until a G5 return-path owner is started" (relay N3, 2026-12-11). |
| P16 | Cost per unit and per answer at scale (K5) | Plan row G11: "Not yet pre-registered." Its red is written: "the instrument must flag a planted dense path and a planted size-refusing restore." | "PARKED by the coordinator; your design carries it as a row with no build" (relay N3, 2026-12-11). |
| P17 | Recursive self-improvement | Plan row G10 adopts the G10 thread's record and ends "Not yet pre-registered." The row names three files on that thread's branch (draft pull request 28). This thread read the third, the index of signed rulings, and the composition design (section 1, item 7), and it quotes one line of the generator contract (K2). It did not read the amendment draft or the campaign, "`g10-prereg-DRAFT.md` (r22, not frozen): the campaign". | G10 thread and its reviewers. Unconfirmed, owner idle: this thread's read of 2026-12-10 (rule 5). |

### 3.5 LUAN (4)

| Row | Part | The decision | Record |
|---|---|---|---|
| P6f | The wiring rule, for the first slice and for a join | "Does decision C have to hold in the first slice?" (review decision 7, not answered). The review adds: "Using plain units first would be a waiver for the slice only". The slice it means is the review's step 4, "a two-connection slice", which this design does not carry as a row. The question stands for whichever slice is built first. A second question is new and unsigned (the connection-picking note, question S): does decision C's wiring rule apply to connections inside the reservoir? | The G7 record says of the feed (pack block D1): "The reservoir needs no position; the label travels with the neuron, so a fed population is attributable per column batch and per label." The draw as built follows a lane ruling of 2026-10-29, the lane integrator's, "ACCEPTED by the launcher (D-86, 2026-10-29 ~19:55), with one condition". It is not a ruling by Luan. Join design r6, a gap named by reviewer C: "`KernelLsmPool.draw_join` draws a uniform random row with a sign and no layer", "The join design as built and decided does not meet that owner decision", "The draw is not changed here: changing it needs its own debated design", and "The coordinator reports the gap to Luan." r7 counts that gap among "Two owner-level items" that "stand between the decided design and a live join", and r8 keeps it: "Item 2 (the layer-blind draw against P4d's wiring rules) stands." (pull request 31; Y3). Background that decides nothing: `join-connection-picking-research-1210.md`. |
| P10 | Correction rule | "When a teacher corrects an answer, does the correction change that one item or the rule?" (review decision 6). The options exist now. Reviewers C and D's joint text, as the coordinator carried it on 2026-12-11 (note N13), says of itself: "D's three points are folded in, and C accepts all three. There is no remaining disagreement." Its four options are "A. A correction changes that one item only.", "B. A correction changes the rule.", "C. Item now, rule by evidence (recommended)." and "D. The teacher marks the scope.", the last being "A later hint feeding C's proposal only, never the mechanism." Its reason for C: "A alone cannot fix a wrong rule. B alone breaks saved answers without decision 2's leave." It ties a rule change to decision 2: "Until decision 2 is answered, a rule change may only change answers that are not saved." And it lists what is "Owed before any build, under C:", namely "the supersede rows, with the measured item read on the reader as built, including the case where it fails;" and "the pre-data line fixing k, the held-out probe key and the scope definition." The coordinator's routing line (N4) says Luan "answers decision 6 with decision 2". Reviewers C and D said on 2026-12-11, as relayed (N10): "no signed file exists." At their request their text is in this folder as `decision-6-options-relayed-1211.md`, copied by script from note N13, unsigned, for them to sign. The review's decision 6 carries the coordinator's shortened version (N4). Luan, 2026-12-10 18:40Z, in this thread: "Add a correction rule to row G5 once decision 6 is answered." That sentence is where this thread read that the plan change waits on Luan's answer. | Signed, block 50050: "Fa cannot accept a correction." And: "Any future replay design or adoption text must say how a deliberate re-teach of the same item replaces the stored one." Plan row G0 (a) landed a correction path for chat only. |
| P13d | Sleep install of a certified answer | "the brain may install what its certificate proves, labelled \"not learned\", or keep only learned solutions" | The design's first draft (G3 thread; copied in `pack/EXCERPTS-other-branches-1210.md` at commit 673d69ebd): "B records this as the losing option. It goes to Luan framed as a choice, never built without both reviewers and Luan's yes." The later record on pull request 23 (Z16): "B confirms r0 as a design, unbuilt until Luan chooses, with four folds. B still records it as the losing option to learning." It has since been built (Z16 to Z18). Section 11 is headed "Build (PR 23; reds 0514d70f in their own commit first; Luan's yes to the build 21:46Z)". The solve it writes carries its own label, "**SOLVED-INSTALLED**, kept apart from SOLVED-LEARNED and from growth". As built: "The door refuses a consolidate row on the live home and outside this method (CONSOLIDATE_ONE_TRANSACTION)". And "the sleep caller that runs `consolidate_posed` at a night" is listed under "Not built here". Its dev gate, as read: at the second attempt "Nothing was installed", and "The refusal measured the copy, not the install." The third attempt was read on dev seed 0 (W4): "Certificate: SEPARABLE_IN_CONE, margin 0.38184 vs threshold D1 0.21125, w_max 4.0", "Label SOLVED-INSTALLED.", a replay that "reaches a byte-equal weight digest", and a fresh process that restarts "from the lake, no fault, no refusal". That record is "Dev only, no counted seed." The G3 thread calls the attempt "read and signed", as relayed (N11); the copy this thread took carries the read and no signature line. The same answer adds, as relayed: "A fixture night phase (N=16) ran in the counted unit-source re-cut 50190-50197, signed INCONCLUSIVE.", and "GUARD_OTHERS now names movers; the copy-invariant plant is done." The record of the rebuilt plant is W27 (section 1). The install then ran in a counted run of 8 seeds, "GROWTH 8 raw, 8 counted", "all on night 1", which reviewers A and B each "signed INCONCLUSIVE, as read" on its registered endpoint (W18; section 1). Still open, as relayed (N11): "the live night caller is not built; first live use is Luan's." Reviewer B, 12-08: "the install's first live use is Luan's". |
| P20b | May a saved answer be disturbed by what comes later | "(a) saved answers are protected, and feeding, sleep plasticity and pruning are barred from the units those answers read; (b) nothing is barred, and old answers are re-checked and repaired after each sleep; (c) measure the damage first." | Review of 12-10, decision 2. Put to Luan again on 12-10 with two readings of option (a) (the connection-picking note, sections 5.3 and 10). One kind of disturbance has been measured since, on the join branch (pull request 31; reviewers C and D, 2026-12-11): re-pointing at a join. With the reader left frozen the read is "HARM in all four cells" (Z1), for joiners drawn by the seed law at the gains it read; the record binds every claim to that scope (Z2). A refit of the reader on its whole training set "RECOVERS (NO-HARM in all four cells)" (Z40), with reviewer C's sentence that this "does not by itself make the coin cost-free", and with half that set or less "a refit holds no more than leaving the readout frozen" (Z45). The ruling (Z50): "Retired permanently: the coin with a frozen readout, and the coin with a refit on fewer rows than features. The live path allows the coin only with a full-coverage refit." Full coverage "cannot be met live while sleep replay keeps no percept records in the lake". What is left to Luan, in the dose read's words: "Under decision 2, a retention cost of re-pointing is Luan's trade." Not measured, by the same records: grown joiners, and what re-pointing buys. |

## 4. Five open questions in more detail

### K1. The reader's rule when label sets share lines (row P9b)

Owner: the reader thread, reviewers C and D. There is no plan row for it: "T131" is a task id used on branches only
(section 7). Nothing below is on `main`.

**Signed.**
- Block 50070 (C and D, at d14af8c3): "FkK64 lost no taught item, and no held-out A item, in the cells where no new
  label is taught after A on the same lines (ladder; doses 0.65 to 0.90; volumes 200 to 400; 20 of 20 dev seeds, maximum
  drop 0.0). When a third task brings new labels on the same lines, it loses A and B almost entirely and falls below
  chance, which means the old labels are overwritten (0 of 20 seeds; drops 0.90 and 0.88; held-out A 1.0 to 0.02). It is
  not a never-forget mechanism on shared output lines."
- Block 50050 (C and D): "Fa keeps the taught items, not the rule." And: "Fa cannot accept a correction."
- On 2026-12-11 the same reviewers marked the overwriting clause of block 50070's wording as "**NOT SHOWN** until the
  d0-6 restricted read reports", because "Full-set accuracy cannot separate old weights overwritten from old labels
  out-voted on shared lines. The rest of the signed wording stands." (Z19).
- The reader row's confirmatory read (C and D, 2026-12-05, 320 seeds; Z21). The reviewers call it a no-loss read and
  not a benefit claim. It is for "Fixture pools of 256 lines only."
- The width ladder (C and D, 2026-12-06 10:55Z, 244 seeds; W3): "all three rungs pass and the claim binds to 16,384
  lines on fixture pools; both recomputed it from the 244 files." The cell is task A, then task B on the same reader.
  The record fixes what a pass is, "A pass means no loss beyond 0.05", and what it is not: it "licenses no live use",
  and "Millions of units need their own rung." Its per-seed tail opened a new row: "There is no first live use at any
  width until that row is pre-registered and read." Section 1 carries the lines that must travel with this result.

**Dev rows, in the thread's words, not signed as a mechanism.** A third task with two new labels on the same lines:
"E.S1, F1L and F1E never learn it in 60 epochs (accuracy 0.0 on 20 of 20 seeds) and keep A and B"; "F2 learns it on 20
of 20 seeds and then answers C/D everywhere, so A and B fall to 0.0". The thread labels its explanation "not a tested
mechanism". Its stop rule then fired: "this reader family on shared pool lines cannot both keep and learn on this
fixture, and the row goes to the growth mechanism as a structural row."

**The read that is running.** The growth row g1, block 50090-50109 (20 seeds, dev, exposed). Judged pairings: E.S1 +
growth and F2 + growth. "A pairing passes only if it passes every bar on both (a) and (b), never on either one alone".
Its status, in the reader thread's words as relayed on 2026-12-11 (N7): "growth is 1,210/1,240 at 00:15Z, still on
the lock; nothing is pushed as of 03:03Z." This thread read no pushed record with that count. The file on pull
request 46 still prints an older one, in the block 50070 result: "Growth block 50090-50109 is 1,104 of 1,240 done
on Luan's machine, queued behind the G3 guard row."

**What its outcomes mean, written by that thread before the block (dated line g1-1).**
- Reviewer C: "If inters passes while GE learns no C, the limit is E.S1's surplus margin on old labels drowning a new
  label, not line capacity. In that case F2 + growth is the real candidate." And: "If inters fails, generic grown lines
  add no usable capacity on this fixture, and what makes a line task-specific is the join rule's job."
- Reviewer D, for every result note: "The judged stand-ins add lines without selection. A fail on (a) or (b) does not
  show that real, selected joins fail. That needs the live re-read."
- The draft's item 5, a sentence for every result and any adoption text: "Real joined units need their own re-read on
  this row's bars on the live join path before any live claim. This row's results are dev results on fixture
  stand-ins; adoption waits for joins being on and for that re-read."

By those sentences the block cannot adopt a reader and cannot show that joins fail. It chooses what that thread reads
next.

**The sized read, and why the row is OPEN again.** The draft's item 6 says "Dev reads choose; any claim needs a sized
part B on fresh seeds". The block above is a dev read. d2.2 tagged the row OWED because this thread had read no record
that names the sized read (round 2, finding I9). The reader thread corrected that on 2026-12-11 (note N7): the sized
read is the tail row's part B, frozen on 2026-12-06 after the ladder showed its per-seed tail (W1). Row P9b quotes its
bar, its block and the only wording a pass may carry. It is held for a candidate: "Block 49568-49967 is held, and a
reader fix is designed first." (W2). The part A result says why a fix comes first. Its label is "EXPLAINED ON DEV:
task B's make-up explains the tail", which the record calls "a dev label, not evidence", and "the link to G10's
shared lines stays a hypothesis." No candidate is named yet (row P9b). The row is open and waiting on a candidate.

**A wider pool.** The pool may pass 256 units (row P6d). What a reader on a wider pool needs was asked of the reader
thread, and its answer is in section 7, item 9.

**A question this thread could not answer, and that no note routes.** Which live path needs one reader to hold
several label sets. On the posed path a reader belongs to one posed actor (the install design writes "Only that
reader's neuron weights"), and the three-task cell is a dev fixture. In this thread's reading, the answer would say
whether K1 bears on the engine or on one fixture. This thread read no record or note that names who answers it. It
suggests the
reader thread or the coordinator, and that is a suggestion only.

**One idea passed on, and taken up.** Two round-1 reviewers, working apart, noted that accuracy below chance does not
tell overwritten weights from old labels being out-voted at the read, and that a read restricted to the old labels'
neurons would. This thread passed it to the reader thread in `note-reader-thread-restricted-read-1210.md`, unsigned.
The reader thread wrote it as its own dated line d0-6, a read that is "report-only, adopts nothing, changes no count
or bar of block 50070". Its folds record that "C and D both said yes". Its status, in the reader thread's words as
relayed on 2026-12-11 (N7): "d0-6 is confirmed by C+D (c52ea75b, PR 46 0673cb9c)." and "Cloud seeds 50070-50075 are
run but unread; PC seeds 50076-50089 are queued after growth; there will be one read of all 80. Until then the clause
stays NOT SHOWN." What the record on pull request 46 carries of that (Z20): "C and D confirmed the build at e4365f17
with three additions, as relayed", and after them "New build sha256 c52ea75b." The second identifier in the relayed
sentence is in no record this thread read, and neither is a line saying that seeds have run: the copied record
still says "nothing run on spent seeds yet".

### K2. Growth against a network built in advance (rows P14b and P4)

Owner: the G3 thread (reviewers A and B) for T1's arms, and the G9 campaign for the engine-level read.

**Signed.** The two sentences in section 3.2, each with its own "Not shown". And reviewer B's sentence for Luan on the
earlier 8-seed run (the counted re-cut of the unit-source row, seeds 50190-50197; W18), whose signed reading against
random units is INCONCLUSIVE: "On one small test problem, over 8 fresh
seeds, growing new neurons let the brain solve a problem it could not solve without them (8 of 8 against 0 of 8). In
every one of those 8 the answer weights were installed at sleep from the brain's own proof that a solution exists, not
learned step by step. Adding random neurons instead also worked on 5 of 8, 4 of them by ordinary learning, so this run
does not show that choosing the neurons beats adding them at random." B's dated line adds that those 4 were
"taught-on-warm-keys learning". The run's record carries a guard label for its installs, which section 1 prints in
full, and reviewer B's line on what would answer the learned-route question: "a learned-route question needs a
pre-registered learned-only comparison of the two unit sets, not a re-read." (W18).

**What kind of problem the counted fixture is.** The G10 generator contract calls i.S1C0 "The state problem". The G2
record reads the same cell this way: "S1C0 plain max 0.5 over 150 epochs", and "S1C0 with explicit history solved after
1 epoch". The presized control of that record "must NOT solve S1C0 plain (no state; exact bound)". Those lines are
about G2's own cells and G2's own control. The G3 thread's sign files name the counted fixture only as "i.S1C0,
cold-key teaching". They do not say that it is G2's plain cell, or what a presized layer does on it. d2.3 drew
that link itself, and the sentence is withdrawn (section 8). What the counted fixture is, in those terms, is the
G3 thread's to say. This thread read no arm with explicit history in the key in the counted rows' records.

**Not shown by the counted rows.** Growth against any network that held its final units from the first presentation;
any second fixture; live use. (Reviewer A's two "Not shown" clauses; ledger rows I3 and C-e4.)

**Two reading rules written since, on the G3 thread's branch (pull request 23).** A null "in an arm that ADMITTED
units reads **INCONCLUSIVE AS TO CAUSE**" (addendum (g), headed a pre-data addendum by reviewer B, 2026-12-05; the
copy carries no signature line; Z12). And "units admitted beyond k* are reported beside every growth result", which
its record words as "Owed, as a design input to this loop" (2026-12-06; what reviewers A and B signed
there, "relayed 04:49Z", is the finding behind it, not the rule; Z15).

**The read, and the reds that judge it (plan, Part F).** T1's arms in row G3, "a column-sized batch vs single neurons
grown next to the worst readouts vs a presized network of the final size vs random attachment, at the same neuron
budget", and row G9's arm "growth OFF at the engine's final size". This thread read no run record for either, and the
G3 thread confirmed that for its arms on 2026-12-11, as relayed (N11; row P3b).
- G-R3: "targeted growth does not beat presized-selected features and random growth on the new mapping
  prospectively". And: "G7's T1, the column-sized batch needs 20% or more extra neurons than single-neuron growth at
  equal accuracy or forgets more (a presized network matching both means growth earns nothing)".
- G-R9: "(i) the engine does not prospectively solve, at the bar, a problem its presized growth-OFF twin fails".

**What a red or a tie means, in P4d's and the plan's words.** "A measured null never deletes an owner-drawn part (the
two networks, the reservoir, the return path): its implementation is reverted, it is not claimed, and the owner decides
on the evidence; a part of decision C whose deciding test reds (plan G7: T1-T4) is deleted and the owner told, as the
brief the owner chose C from states, after the one 10x re-test the P8 null-scale amendment requires" (P4d). On
retention: "what growth has earned if a presized brain keeps as much is the owner's question, on that evidence" (plan
row G9, note of 12-10). Still the owner's: "whether a G-R9 null on an owner-drawn part changes the directive (asked
when one lands)" (plan, the owner-reserved list).

d1 wrote its own tie sentences here. They are cut (section 8). Decision 1 is in section 5. Round 1's proposals for the
missing comparison are in the reports (ledger rows I3, C-e4 and C-g), unsigned, for the G3 thread.

### K3. What the reservoir adds (row P7c)

Owners: the thread that holds task T129 (the stream test), the steps 6-8 thread (reads on the posed fork), the
join-caller thread (the recurrence census), and reviewers C and D (the G9 campaign's posed arms). Candidates: carried
state against a reset twin, and recurrent wiring against none.

**On the live stream.** Plan row G1 records "live D near -0.006 for every candidate, inside band_D", and cautions that
"G1(b)'s candidate comparison did not show live D sensitive to a carrying defect". The README says of it: "The earlier
result on this question was a null on a stream with no usable history." Red G-R1 carries the consequence: "on a null,
\"carried state helps\" is refused; the reservoir is claimed only by G-R9".

**On posed problems (G9 re-cut, reviewers C and D, 2026-12-05; branch `claude/g9-recut-1205`, not on `main`).**
- One-turn problems: "On those problems the reservoir is a fixed random threshold layer over the encoder." They are
  "BLIND on 8 of 8 seeds".
- Three-turn problems: "The i.* and U families are three turns." There "recurrence reaches the read lines; whether it
  changes their answers is NOT YET MEASURED, since no learner solved them."
- Which arms can be read where: "A reservoir-crediting arm counts only on a problem labelled REACHES ANSWERS", and that
  term "means an arm whose contrast is the recurrent wiring, a join or leave, or carried state." An arm that removes or
  swaps the whole pool "stays readable on one-turn problems, but its claim sentence credits the projection, not the
  recurrence."
- "NOT YET REACHABLE is a structural not-read. It carries no null record and deletes nothing (P8's deletion on a null
  does not apply). It re-opens when the read-length row lands or when the three-turn answers are re-read with a solved
  learner."

**What the join branch has read since (pull request 31, not on `main`).**
- The recurrence census of 2026-12-05 (Y29). The five one-turn problems are labelled "**BLIND**": the wiring control
  moved no line and changed no answer. The six three-turn problems are labelled "**REACHES LINES, answers NOT READ**".
  On the one-turn problems the cause is the read and not the size of the weights: "the block is the first tick after
  a reset".
- The answers re-read, signed by C and D on 2026-12-06 (Z33): "Labels stand: all 11 problems answers NOT READ; HELD BY
  STRUCTURE on all five one-turn problems; REACH_CENSUS answers takes nothing; joins stay off." The record also binds
  later texts: "no later text may cite the NEG rates above as a direction." This design cites none.

**The reads, and where each stands as read.**
1. README step 3, "A new carried-versus-settled test" on the raw-frame stream. Task T129 is paused by Luan (row P18):
   "Re-open after the reservoir / encoder input-widening row, with a new version." The pause has a recorded reason,
   quoted in row P18: the planted look-ahead "reads NOT MET through the ENC input map", and "No registered datum was
   read." (W17). Its own prior: "a null is expected; it is recorded with its scale and owes one 10x re-test before any
   deletion."
2. Carried state against reset on a per-episode fork of the reservoir. The G5 pre-registration's amendment AMD-1 words
   what Luan's ruling of 2026-12-05 leaves owed on the posed path: "read a per-episode copy of `brain.reservoir`, never
   the live pool, after measuring keep-state versus reset. This is row F32 with the steps 6-8 thread." (Z23). That
   thread's probe record (pull request 48; Z34) reads: "DECISION RESET. By seed, n 11: mean(carried - reset) -0.1205,
   SE 0.0210, 2SE 0.0421." Its scope, in its own words: "an ungrown pool, and ten uniform random percepts between
   episodes standing in for live state. RESET is decided for that case only; a grown pool and the real tick's percepts
   are not read here." A note of 2026-12-06 by reviewers A and B narrows every such claim: it "holds for the POOL
   only", because the return port's arrivals carry across taught episodes (row P11).
3. Read length by reset (pull request 48; Z35 to Z37). One look on 8 dev seeds, every label marked as a candidate.
   Signed by C and D on 2026-12-07: the one-turn carried cells are "CANDIDATE HARM, NOT RECURRENT", with "Cause not
   found by stage 2: neither recurrence nor presentation order". Their sentence on this route: "on these problems the
   readout's answers do not depend on reservoir recurrence at all, consistent with HELD BY STRUCTURE and with the
   earlier finding that the reservoir adds almost nothing on this route". Owed there: "A look at what K carries
   between epochs on ac1d is owed before any claim about the carry form." The same record says where the harm sits:
   "The harm sits in ac1d (7 of 8) on 3 brain seeds, at the label's floor." (Z37). The steps 6-8 thread, as relayed
   on 2026-12-11 (N8): "the owed ac1d look is not started."
4. The G9 campaign's arms, on hold (row P18). The re-cut's R1.22 gates them as well: "Any leg that needs recurrence or
   a join to change a one-turn posed answer is NOT YET REACHABLE" (W16).
5. The join comparison (row P6c). Its posed rung would read the three-turn problems. The join branch's record reads
   "Nothing of 5b is built or pinned now." (Y23c), and the join thread confirmed on 2026-12-11 that this still holds
   (note N5).

**What a null means.** The reservoir is owner-drawn, so P4d's sentence in K2 applies: its implementation is reverted,
it is not claimed, and Luan decides.

### K4. Who answers when no problem is named (row P11b)

The posed door names the problem. Chat input names none. Plan row G0 landed "The learned route consumed by the reply",
and "The repaired learner is the incumbent every later G row must beat." No record this thread read designs the choice
among posed readers for an unnamed input. The coordinator parked the row on 2026-12-11 "until a G5 return-path owner
is started" (row P11b). Nothing is designed here.

### K5. What the guards and the certificate cost (row P16)

Measured: the staged pair read costs "0.06 to 0.08 s per candidate" (learnability look). On the join branch, "One join
is O(N)", and "at a million units a thousand joins would take hours" (a note for reviewers C and D; Y33).

Debts written by their owners:

- The certificate at 2,048 lines "is owed a timing row before any live use" (install design, section 7).
- For a reader widened per label, "weight memory is labels x total lines", which is "about 2.6 x 10^10 weights" at
  10^4 labels with 256 lines each (growth draft, g1 item 7).
- With the join held back, "feed columns are LONG-LIVED", and "Two costs are now owed as measurements: the per-tick
  feed cost as units accumulate, and the admission journal writing the feed record per event." (G3 pre-registration
  on pull request 23, dated line of 2026-12-05; Z11). The G3 thread confirmed on 2026-12-11, as relayed (N11): "no
  record of either measurement."
- The return port: "`GrownReturnPort.pending` is never pruned", "so cost per event and saved port state both grow with
  history". Its gate is owed with an expiry: "before the first long or counted posed teaching run, or 2026-12-31,
  whichever is first." (pull request 48; Z38). The same file's status table prints the port's boundary row as
  "DECIDED H (A+B); built e214622a; battery owes the 9-file sweep re-run in the final battery" (Z38), a debt the
  steps 6-8 thread repeated in its answer of 2026-12-11 (N8).

Row G11 is the instrument for all of this. It is not pre-registered, and the coordinator parked it (row P16). Nothing
is added here.

## 5. What is Luan's

Nothing in this design assumes an answer to any of these.

1. **A tie with a presized network (review decision 1).** "If a presized twin ties the growing engine on learning,
   retention and cost, what happens to growth?" The reds are written (K2). What Luan does with a tie is not. The
   review recommended deciding when the result is in. A round-1 reviewer argued the reading should be fixed before the
   data. Both are Luan's options. One recorded owner answer sits near this decision. On
   2026-10-29 the owner said that a G9 that reads NOT MET or INCONCLUSIVE "does not count towards Engine done"
   (section 0). That was the answer to the G9 draft's own question, its section 6, item 8, about what counts as
   done. No record this thread read applies it to a tie with a presized twin, and this thread did not read which G9
   leg carries the twin. d2.3 said one part of the decision was answered already, and that is withdrawn (section 8).
2. **May a saved answer be disturbed by what comes later (decision 2).** Row P20b. Section 1 shows what depends on it.
   One kind of disturbance has a measured cost since d2.1, re-pointing at a join, and the record that measured it
   says: "Under decision 2, a retention cost of re-pointing is Luan's trade." (Z1).
3. **Must decision C's wiring hold in the first slice (decision 7), and does it apply inside the reservoir (question S
   of the connection-picking note, new and unsigned).** Row P6f. The join design's r7 lists the layer-blind draw among
   the "owner-level items" before a live join, and r8 keeps it.
4. **Does a correction change one item or the rule (decision 6).** Row P10. Reviewers C and D's four options and
   their recommendation, option C, are in this folder as `decision-6-options-relayed-1211.md`. That file holds their
   joint text as the coordinator carried it (note N13), copied by script, and it is unsigned until they sign it. The
   coordinator's routing line says Luan "answers decision 6 with decision 2" (N4). The plan change Luan asked for in
   row G5 waits on the answer (row P10).
5. **May the brain install an answer its certificate proves, labelled "not learned".** Row P13d. The install is built
   on a branch with "Luan's yes to the build", and as built its door refuses the live home. Its third dev-gate attempt
   installed a certified answer on a dev seed, and it ran in one counted run of 8 seeds (row P13d). Its first live use
   is the part that is open: "Turning it on is Luan's choice" (W24).
6. **First live use.** Of filtered births: "First live use is Luan's." Of the install: "the install's first live use is
   Luan's". Of a join: "The first live join is Luan's own yes." Two lines on the join branch say what Luan would be
   asked, and they are given here in date order. The owed log: "the first-live-join ask to Luan must say in plain
   words: joins go live WITHOUT the coin until read (b) (the NOCOIN arm) says otherwise, so a joined unit gets only
   its feed's place and its own drawn row (its k inputs), and no existing unit's entry is re-pointed at it: no born
   unit hears it" (Z46). The later ruling: "Recommendation to Luan: (a) no live join until the NOCOIN contrast reads."
   (Z50). Three more refusals on the posed path are worded the same way on the G3 thread's branch (pull request 23;
   W21 to W23). The reader band: "Live use still needs Luan's yes." The bind marker: "Live use needs Luan's yes." Cold
   teaching: "Live use needs Luan's yes (it joins the live-restart ask)."
7. **The sign rule past 1,024 units.** "Live joins hold at JOIN_GROWTH_LIMIT = 1,024 (a dated safety hold, never a
   capacity bound) until a ruling: change the sign forcing under 8:1, or accept it on a measured read of mean weight
   vs N that shows no harm." (Z46). The join thread, 2026-12-11 (Z50): "The drift past 1,024 is still unruled and
   still gates any live join above 1,024." The coordinator's note of the same day (N6) worded it differently: "The
   drift past 1,024 is ruled by C+D, and live joins still need Luan's yes." The coordinator then said what that
   meant (N12): "The ruling on the drift past 1,024 is C and D's to make, and it hasn't been made yet. Until it is,
   the drift gates any live join above 1,024, and every live join also needs Luan's yes." Two things in that note are
   the note's and not a record's. That the ruling is the reviewers' to make rests on it alone: the copied records say
   a ruling is owed and that the drift "is still unruled", and none says whose it is (section 7, item 10). And where
   the note says every live join, the records' sentence is "The first live join is Luan's own yes." (Y21), and both
   rung records say that no outcome "licenses the live join, which stays Luan's own yes". What the records make
   Luan's in this item is that first yes (item 6). Note N6 says that this item and the next one both belong in this
   section.
8. **Whether the re-pointing code is deleted.** The reviewers' line for Luan: "The coin=True code stays only as a dev
   arm; deleting it is your call." (Z50).
9. **The build of one guard.** The census of 12-06 says of the out-of-trial deposit guard: "build needs Luan's yes
   (c)". The G3 thread listed it on 2026-12-11 among the guards that are not built, as relayed (N11): "out-of-trial
   deposit guard (gap iii, needs Luan's yes)". This thread did not read the ask that the census calls (c). The
   coordinator, 2026-12-11 (N12): "the out-of-trial deposit guard ask has not reached Luan yet." (New in d2.3.)

Decisions 3 and 4 of the review were answered by Luan on 12-10 and are in the plan (rows G9 and G10). Decision 5 is
closed. The G3 pre-registration on `main` had recorded the owner's answer on 2026-10-29 (row P6d), this thread had not
read it when it asked, and Luan answered again on 12-10 in agreement. The coordinator's note of 2026-12-11: "Decision
5 is answered and comes off Luan's list." The lines in the plan and the policy table that still print the older
sentences are corrected by the battery-owed thread on pull request 66. This thread adds no plan note of its own.

**This list is not a census of what the rows keep open for the owner.** It holds the review's decisions and the
first-live-use lines. The rows' own pre-registrations on `main` hold more. They are dated October, and this thread did
not check which of them a later record answers. G3's has a section "3. Open questions for the owner" (O1 to O9, one of
them marked "RESOLVED in debate"). G2's question list ends four of its five rows "open for the owner". G5's batches
"Q1-Q7 for one owner brief", among them "Who tunes the readout neurons (connection 5)?". Row G5's thread calls that
one "answered by design" (as relayed, N9), on an owner item that its file cites through a worker's note (row P9c).
G6's says "Owner
question Q6 (board #94) is OPEN." Row P6d shows why this matters: an answer of 10-29 sat in one of those files while
the plan's row still said the arm was waiting.

Not in this list: the A/B that leaves one growth form and one reader (row P9e), the cost row (P16) and the
unnamed-input row (P11b). The coordinator parked all three on 2026-12-11 (section 3.4). Its notes say parked, and
they do not say whose decision each would be. That these are not Luan's is this thread's reading.

## 6. What closes the open rows

No change to the README's deciding path, and no new order. The reads below are the ones the rows name, grouped by who
runs them. Each status is what this thread read at the place named in section 0's table. It is not a statement that
nothing else exists there.

| Who | Reads | Where each stands, as read |
|---|---|---|
| Reader thread (pull request 46) | The sized read, the tail row's part B (P9b); growth block g1; the restricted old-label read (K1) | Part B is frozen and held for a candidate. If no fix is pinned by 2026-12-31, it runs on E.S1 as built (row P9b). Growth block, as relayed on 2026-12-11 (N7): "growth is 1,210/1,240 at 00:15Z, still on the lock; nothing is pushed as of 03:03Z." The pushed file still prints the older count (K1). The restricted read: the pushed record says the reviewers confirmed its build "with three additions, as relayed", and by the reader thread's relayed answer (N7) its seeds are part run and unread (K1). |
| G3 thread (pull request 23 and its landing branch) | The breadth-against-held-silence row and a second fixture (P5b); the loop arms (P3b); T1's arms (P14b); the feed arms (P6e); the first-live-use guards (section 1, item 4); the install (P13d) | The first two are "Still owed before any live use". No run record was read for the arms, which the G3 thread confirmed (N11). By that thread's relayed answer (N11) the guards are partly built and dormant, and two are not built; what each built guard's record says is in section 1. The install's third dev-gate attempt reads "Label SOLVED-INSTALLED." on a dev seed, and the install ran in one counted run of 8 seeds, signed INCONCLUSIVE on its registered endpoint (row P13d). Its design lists the night caller under "Not built here". |
| Join-caller thread (pull request 31) | Joined against kept feed-only, with the arm that re-points nothing (P6c); the sign rule past 1,024 units (section 5, item 7) | Frozen on 2026-12-05 and on hold. The deciding block is unspent, and the reason given is "no grown population". The sign rule is "still unruled" in the join thread's words, and section 5, item 7 prints the coordinator's sentence beside them. |
| Steps 6-8 thread (pull request 48) | Carried against reset on a per-episode fork; read length by reset (K3) | "DECISION RESET", for an ungrown pool. Read length: the one-turn carried cells are "CANDIDATE HARM, NOT RECURRENT", signed 2026-12-07, and "A look at what K carries between epochs on ac1d is owed". As relayed on 2026-12-11 (N8): "the owed ac1d look is not started." |
| Whoever holds T129 | The step 3 re-cut (K3) | Paused by Luan until input widening. The recorded reason is in row P18. |
| Plan row G5; its build session is pull request 25 | Tuning port, rule arms, return path (P9c, P9d, P11c) | Amendment AMD-5 of 2026-12-05 "holds the D1 confirmatory block and pauses dev runs". As relayed on 2026-12-11 (N9): "No D1 result exists yet; SOURCE_BINDING still None." The return path's charge "belongs to D2 (:1229) and has not run." |
| G4 thread (unconfirmed, owner idle) | T2 and T4's wiring half (P14c) | "T2 stays NOT RUN"; Part B "ends REFUSED"; T3 has run (P14f) |
| G6 thread (pull request 24; unconfirmed, owner idle) | Sleep reads (P13c) | "G6 part (b) has no deciding run (no solved posed population exists)" (note of 2026-12-06) |
| G9 campaign (its re-cut is "owed (coordinator holds it)", note N10) | Engine arms (P8b, P14d, P20c, K2, K3) | On hold behind the reader row, and gated by the re-cut's reach rule as well (P18). A dated line on the join branch's copy of the campaign draft says "G9 pilots run with joins off (born 256 pool)" (pull request 31; Z9). By reviewers C and D's relayed answer (note N10), main line 370 and two places in the re-cut "still gate on T117a", and the line is owed there (section 7, item 7). |
| Parked by the coordinator | Row G11's pre-registration (P16); the one-growth-form A/B (P9e); who answers an unnamed input (P11b) | Parked 2026-12-11 (section 3.4) |

## 7. What this thread did not read, and what it could not reconcile

**Not read.** Row G4's drafts, beyond the excerpts in pack part D of `EXCERPTS-join-picking-1210.md` and block Z28.
Row G5's drafts, beyond blocks Y16, Z23, Z24 and W7 to W14. Row G6's pre-registration and amendments, beyond blocks
Y17 and Z32. The input rows and the raw-frame records, including the ruling behind README step 2 (row P15). The G10
record beyond
its index and its composition design; its campaign draft is not read (row P17). The one-grower rulings. G3's
open-values list (`g3/G3-OPEN-VALUES-1205.md` in the project library), which holds the budget multiplier. The posed
path's cold-teach, context-witness, newborn-window and survival-draw designs, beyond what the learnability look
quotes. `evidence/g7-organizing-unit.md`, beyond the excerpt in pack block D1. The join branch (pull request 31)
beyond the blocks copied from it (Y3 to Y10, Y18 to Y33, Z1 to Z9, Z33 and Z40 to Z50). G3's pre-registration
(`evidence/g3-growth-loop.md`) beyond its sections 2.4 and 2.6 and blocks Y1, Y2, Y14 and Z10 to Z15. The G9 campaign
draft beyond blocks Y11 to Y13 and Z9, and its re-cut beyond the lines K3 quotes and blocks W15 and W16. Row G2's
pre-registration beyond blocks Y15 and Z25. The reader thread's branch (pull request 46) and the G3 thread's branch
(pull request 23), beyond the blocks this folder's packs copied from them; the W blocks are the newest. Each owning
thread should check its own rows. A correction from an owning thread replaces the line it corrects.

**How fresh the copies are.** `pack/freshness-sweep-1210.md` compares every copied excerpt with the same lines at its
owner's head. At the fourth check (2026-12-10 20:26 CST) 130 of 139 were unchanged and 4 could not be compared. Of
the 5 that had changed, 4 are join-branch blocks that the join thread's own wording fix touched, and this design
quotes the newer blocks Z46 to Z49 in their place. The fifth is an excerpt of the filter design, whose newer version
adds two notes about its scripts. The filter-design sentences quoted here were found again at the G3 landing branch's
head. One owner's head moved between that check and the last fetch in section 0's table: the G3 thread's landing
branch, as the paragraph under that table says.

Fresh copies were not the whole problem. Four of the seven stale lines of d2.2 came from files on the same heads
that this thread had not opened, or from the top of a file whose later sections recorded the build. For a fifth, a
file already in this folder named the read. Two were corrected by the reader thread's relayed answer (N7). The sweep
compares what was copied. It cannot see what was never copied, and only the owning thread can (rule 5).

**Not reconciled.**

1. Two certificates. G3's frozen pre-registration (2.4) defines one. The counted rows report kinds from another, the
   posed path's exact certificate (SEPARABLE_IN_CONE, CAPACITY_IN_BAND and others). This thread did not read how the
   second maps onto the first's five outcomes, or whether both stay.
2. A taught trial's retention refusal and the filter's scoped guard. The G3 pre-registration's amendment (i) of
   2026-12-05 refuses a taught trial "at the commit for retention" when the problem was posed with held problems
   (Z13). The filter design of 12-08 says of births that "the unscoped bound must not gate (it refused every birth,
   silent ones included; 184f75957)". This thread did not read how the two fit, or which read a held problem gets at
   a commit today. Both are the G3 thread's.
   **Answered by the G3 thread on 2026-12-11, as relayed (N11):** "no conflict, different layers." The full answer is
   quoted in section 1, under the guards. Today a held problem gets the item-by-item read "only through
   run_held_arm", and "the plain arm and sequence runners pass no held=."
3. Two gates. Plan row G7 says "Still owed: the label gate". A `gates/unit_label_gate.py` is on `main`, and the policy
   manifest lists it under P4 beside `gates/lake_rebuild_gate.py`. This thread did not read what either covers of
   P4d's gate specification (row P19).
4. G3's pre-registration. Its title on `main` still reads as a draft that is not frozen. Commit 1d99ff461, "docs(g3):
   freeze the T111 pre-registration", is the freeze record this design cites.
5. Claimability. T131 has no plan row and no row in `main`'s tasks.md. The join design, the install design, the filter
   design and its counted rows, the reader thread's blocks and the G9 re-cut are on branches. Under P4c's amendment a
   build that has not reached `main` cannot be claimed. Every "not on main" quote here is a record of a decision or a
   result on a branch, not a project claim. The same holds for four plan notes this design quotes as the plan's:
   rows G10 and G11, row G9's retention read and row G3's two reuse controls. This thread wrote them on 2026-12-10
   on Luan's message of 18:40Z, on its own branch (pull request 65). They are not on `main`, and until d2.4 this
   design did not say so. Found by this thread while folding round 3, not by a reviewer.
6. A hold beside a no-cap reading. The addendum of 10-29 reads the owner's answer as "Reservoir growth is not capped at
   any N" and adds "No code may treat a tested N as a maximum." The join thread's reviewers hold live joins at 1,024
   units and word the hold as "a dated safety hold, never a capacity bound" (Z46). Whether a dated hold on live joins
   is a pause those words allow is theirs to say, and in the end Luan's, whose words the addendum reads.
7. The join and G9's first pilot. The G9 campaign draft on `main` lists, as owed before its freeze, "T117a ticked (the
   reservoir join bound into the live grower; it GATES the first pilot, launcher D-92)". On the join branch's copy of
   that draft a line dated 2026-12-11 withdraws it: "T117a NOT bound: G9 pilots run with joins off (born 256 pool); if
   a contrast later adopts joins, G9 re-gates on G9_POOL_WIDTH_CHANGED first." (Z9). That line is on pull request 31.
   The draft on `main` still carries the older item.
   **Confirmed by reviewers C and D on 2026-12-11, as relayed (N10):** "main line 370 and the re-cut lines near 514
   and 559 still gate on T117a." They ask that the G9 owner carry the withdrawal as one dated line for all three
   places, "with the join-count-0 condition (non-zero refuses via G9_POOL_WIDTH_CHANGED)", and then: "C+D confirm it
   against PR 31, and PR 31's copy is then marked superseded." The same note says: "The G9 re-cut has no running
   owner, so print it as owed (coordinator holds it)." That sentence is about the re-cut as a whole, and rows P8b,
   P14d and P20c and section 6 print it so.
8. The return port and connection 6. A class `GrownReturnPort` is on `main`, and the rule for its arrivals at an
   episode boundary was decided on the steps 6-8 thread's branch (row P11). The plan's return path is connection 6,
   whose charge read row G5 names (row P11c). This thread did not read whether the posed path's port is that
   connection, a part of it, or a separate mechanism. That is for the owner of row G5 and the G3 thread to say.
   **Answered by both on 2026-12-11, as relayed.** Row G5's thread (N9): "GrownReturnPort (growth/grown_code.py:236)
   is PART of connection 6, the mechanism of the declared port (:663-672)." It adds: "Connection 6 is credited only
   by PD-R4 in D2, which has not run." Its answer cites line 1586 of a file it calls the plan for the words "an
   available path, not a result"; that line is in row G5's pre-registration (W12). The G3 thread (N11): "PART of
   connection 6, the posed-path instance. C16 exercised only the neuter half; the full charge is not shown."
9. A reader beside a pool that may grow. The owner's records allow the pool to pass 256 units (row P6d). What a
   reader on a wider pool needs, in the reader thread's words of 2026-12-11 as relayed (N7): "a wider pool needs a
   judged rung at that width in a pre-registered read on the adopted candidate (today tail part B, up to 16,384;
   65,536 not licensed), plus the owed live-path read and Luan's yes. Past 16,384, a new dated rung is required.
   Growth by joins also needs the live re-read, because stand-ins are not real joins." Where the signed reads stand:
   the width ladder passed "256/2,048/16,384 on fixture pools" (N7; the signed record is W3), with "Still no live use
   and no reader adopted." Section 1's table carries the three lines that the tail row says must not be hidden in any
   wording of that pass (W1). d2.2 had asked this as an open question and had cited only the earlier read, which is
   for "Fixture pools of 256 lines only." (Z21); the reader thread called that line stale, and it is replaced here.
10. Two sentences about the sign rule that this thread could not fit together. The lane decision that set the draw,
   as accepted on 2026-10-29 "with one condition": "If |<J>| crosses the threshold, that is a FINDING for the growth
   arc (reported, with the outlier), never a reason to drop Dale's sign." (launcher D-89; pack part A1 of
   `EXCERPTS-join-picking-1210.md`). The join thread's owed ruling of 2026-12-11 names two forms, and the first is
   to "change the sign forcing under 8:1" (Z46). No record this thread read says whether changing the sign forcing
   is dropping the sign in that condition's sense. Nor does a record say who rules. One advocate's line in the
   debate of 10-29 reads: "If `signed` crosses, the owner decides between Dale on recurrent edges and zero mean. It
   never becomes a cap." The coordinator's note N12 says the ruling is reviewers C and D's to make. This thread
   picks neither. A third form, which is this thread's own reading of a published result and which keeps the sign and
   balances the two populations by magnitude, is in `research-round5-digest.md`, section A, as background that
   decides nothing.

## 8. Withdrawn from d1

- **The mean reader (d1's candidate (b)), with its prediction table.** Why, in this thread's own check of the design
  critic's finding. The reader thread's twin re-teaches the same texts with the labels swapped. Under d1's rule a
  label's neuron holds the mean of every code deposited to it. Write S1 and S2 for the summed codes of the texts first
  taught as label 1 and label 2, T for the epochs of the first teaching, and t for the epochs of the swap. Neuron 1
  then holds (T S1 + t S2) / (T + t) and neuron 2 holds (T S2 + t S1) / (T + t), over the same item count. On a text x
  first taught as label 1, the lead of neuron 1 over neuron 2 is ((T - t) / (T + t)) times (S1 - S2) . x. It reaches
  zero only at t = T. With equal epochs the swapped labels end at chance, the twin's task is not learned, and the cell
  reads NOT READ, "which is not a pass" by that thread's rule. A target-only mean cannot take a correction. The same
  reviewer showed that two other predictions held by construction, and that a problem can be separable by some
  weights and not by means, in which case no growth is licensed and the mean reader never learns it.
- **The 3 x 2 offline check.** It could not tell its two factors apart (`debate/d1-round1-fold.md`, row C-c).
- **K1's three outcomes** for the growth block. The reader thread wrote its own before the block.
- **K2's tie sentences** ("growth earns nothing. P4d then deletes"), its three things "growth could still earn", and
  its own choice of a second fixture.
- **K3's premise** that posed problems are one turn long, and its sentence on which arms count.
- **K4's "a computed gate, not a trained one".**
- **Rule B as decided; the single tags on rules C and E; life step 5's "silent on the held texts of other solved
  problems".**
- **Mechanism stories**: the band edge, "broad units are the learnable ones", "a single random unit is enough". Their
  sources call them hypotheses or report-only.
- **Paper-based expectations inside the knots**, and d1's section 7. The two research rounds stay as background in
  `research-round2-digest.md` and `research-round3-digest.md` (29 sources, URLs in `SOURCES.md`). By rule 2 of section 0
  they decide nothing.

**Withdrawn from d2.1.**

- **The lead finding's stronger wording**, that no mechanism for never-forget across problems was decided. Guards are
  signed on branches (section 1). The sentence d2.2 put in its place is withdrawn as well (below).
- **Four status lines that said a run or a record did not exist**: K3's paragraph on an owed re-read, K3's line on
  keep-state against reset, row P11's status word, and the install cited as not built. Each record is quoted now.
- **The review's decision 5 as an open question.** It was answered on 2026-10-29 (row P6d).
- **Section 5's sentence that the coordinator assigns the growth-form A/B.** The coordinator parked it.

**Withdrawn from d2.2.**

- **The lead finding's sentence** that this thread had read no counted result for never-forget across problems, and
  the guards sentence that it had read none for any guard. Two counted records it had not opened bear on both: the
  width ladder, and the counted run in which the install and its guard ran (section 1's table, rows 1 and 6).
- **Seven status lines their owners called stale.** That no record names the reader's sized read (row P9b and K1).
  The growth block's count (K1 and section 6). The restricted read as built with nothing run (K1). The reader's
  result as for 256 lines only (K1 and section 7, item 9). That no later answer on connection 5 was read (row P9c).
  The first-live-use guards as not started (section 1, item 4). That no record of the install's third dev-gate
  attempt was read (row P13d and section 6). Each is replaced by the owner's record, or by the owner's answer marked
  as relayed.
- **Row P9b's OWED tag.** The sized read is named and frozen, so the row is OPEN (section 3.3).
- **A status line printed as a quote.** d2.2 printed this thread's own status line about the join's posed rung as the
  join thread's sentence, in row P6c and in K3. The join branch's own sentence is quoted now (Y23c).
- **Section 5, item 7's sentence** that the record does not say whose ruling the sign rule needs. The join thread's
  sentence and the coordinator's two notes are printed there in its place, and the second note says whose it is.
- **The not-reconciled status of section 7's items 2 and 8.** Their owners answered.

**Withdrawn from d2.3** (round 3; `debate/d2-round3-fold.md` has one row per point).

- **Row P20c's OWED tag**, and its sentence about a read "on the live brain", which no record this thread
  read names. The row's own cell named the G9 campaign and red G-R9 (v). The row is OPEN. Withdrawn with it: the
  requirement of a record of which guards together are the mechanism, which was this thread's own and had no owner.
- **K2's sentence that a presized stateless layer is defined to fail on the counted fixture.** No record of the G3
  thread that this thread read says what that fixture is in G2's terms. The link was this thread's.
- **Section 5, item 1's sentence that one part of the tie decision was already answered.** The owner's answer was
  given to another question.
- **Section 1's sentence that re-pointing harms a frozen readout**, without the scope its record binds it to.
- **Two sentences of section 5, item 7 in this thread's voice**: that every live join needs Luan's yes, and that
  the ruling on the sign rule is the reviewers'. Each is a note's wording, and the records say less.
- **Row P9b's sentence that no line puts the three-task cell into part B.** This folder's copy carried the line.
- **Rule 5's sentence that each owning thread confirmed its lines**, and the sentence, in three places, that every
  record behind a stale line was on a head already fetched. Each said more than section 9's own table.
- **The word signed for the two reading rules in K2**, section 5's heading that three parked rows are not Luan's,
  and the owner named for K1's question about live paths. Each was this thread's wording with no record behind it.
- **The plan's notes of 2026-12-10 quoted as the plan's with no place of reading.** They are on this thread's own
  branch (section 0's table; section 7, item 5).

## 9. Debate record and ambition record

**Round 1, on d1 (2026-12-10).** Reports are verbatim in `debate/`; the fold is `debate/d1-round1-fold.md`.

| Reviewer | Saw | Result |
|---|---|---|
| Scope | d1, the pack, plan and policy | "not settled by its own section 0": 2 blockers, 7 majors |
| Accuracy | d1 sections 1, 2, 3 and 5 against their sources | 14 claims wrong or overstated, 3 of them blocking |
| Independent analyst | Nine pack files, never the design | Out-voting and overwriting are not told apart; growth against a full-size network is "Not shown" |
| Design critic | d1 and eight pack files | 3 blockers: the mean reader's ladder row, rule B, and a growth test that could not fail growth |

All eight blocking findings were re-checked against the records by this thread and hold.

**Round 2, on d2.1 and on the connection-picking note (2026-12-10).** Reports are verbatim in `debate/`; the fold is
`debate/d2-round2-fold.md`.

| Reviewer | Saw | Result |
|---|---|---|
| Register critic | d2.1, the packs, plan and policy | 2 blockers (rows P11b and P14c) and 12 further findings |
| Independent analyst | The records, never the draft | 12 of 13 tags matched d2.1; the reader's rule is OWED, not OPEN |
| Note critic | The connection-picking note's newer parts | 1 blocker and 15 further findings, most of them overtaken by the join thread's own signed texts |

All three blocking findings hold. The round also showed its own limit. The register critic marked the join rows
sound, and they were not, because this folder's copy of the join records was an old snapshot. A reviewer here cannot
read another thread's branch. That is why rule 5 of section 0 exists.

**What an owning thread confirmed (2026-12-11).** This thread sent the join thread eleven status lines and three
questions through the coordinator. The join thread and its reviewers answered within minutes and committed their own
record of the answer (block Z50; the relay is note N5 in `pack/RELAYS-coordinator-1211.md`). Nine lines were correct
as sent. One was correct in outcome and wrong in its reason: the frozen comparison is blocked because there is "no
grown population", not by its construction. One was correct and extended: "The drift past 1,024 is still unruled and
still gates any live join above 1,024." The other owners' lines went to the coordinator in the same form with d2.2.

**What the other owners answered (2026-12-11, notes N6 to N11).** This thread sent 24 labelled status lines, and rows
for four threads that turned out to have no running owner. The answers came back within three minutes. Each is copied
word for word in `pack/RELAYS-coordinator-1211.md`, and `debate/d2-owner-answers-fold.md` has one row per line.

| Who answered | Confirmed | Stale | Questions answered |
|---|---|---|---|
| Coordinator (N6) | 2 | 0 | 1: the sign rule and the re-pointing code both belong under what is Luan's |
| Reader thread (N7) | 0 | 4 | 1: what a reader on a wider pool needs |
| Steps 6-8 thread (N8) | 4, with three additions | 0 | 0 |
| Row G5's thread (N9) | 2 | 1 | 1: the return port is part of connection 6 |
| Reviewers C and D (N10) | 2 | 0 | 0. They asked for decision 6's text as a file. |
| G3 thread (N11) | 4 | 2 | 1: amendment (i) and the filter's guard are different layers. It agreed with row G5's thread on the return port. |

That is 14 confirmed, 7 stale and 4 questions answered. The reader thread's question sat inside one of its stale
lines, which is why the columns add to 25 and the lines to 24. Rows that rest on G4, G6, R2 and G10 were checked by no
one: the coordinator reports no running owner for them.

Two things this round showed. For four of the seven stale lines the record was on a head this thread had already
fetched, and for a fifth it was in a file already in this folder, so for those five the cause was reading too little
of what was at hand, not reading it too early. The other two were corrected by the reader thread's relayed answer (N7).
And several parts of the answers rest on the relay alone, because this thread found no record that carries them.
`debate/d2-owner-answers-fold.md` lists them, and the design marks each one as relayed.

**Two notes after d2.3's first push (N12 and N13).** d2.3 (commit 7af5fcfc0) went to the coordinator with the first
decision 6 file. N12 says whose ruling the sign rule past 1,024 units is, and that the ask about one guard's build
has not reached Luan (section 5, items 7 and 9). N13 says reviewer C would not sign the first decision 6 file: "it
holds my shortened relay, not their text." That file had said what it held, and that was not enough. A file for
signature has to hold the signers' own words. It now holds the reviewers' text as N13 carried it (row P10).

**Round 3, on d2.3 at commit 83bfb0ebb (2026-12-10, 22:14 to 23:24 CST).** The reports are in `debate/`, typed from
the reviewers' hand-back messages, and the fold is `debate/d2-round3-fold.md`.

| Reviewer | Saw | Result |
|---|---|---|
| Fold check | d2.3, the owner-answers ledger, the notes and the packs | No blocker; 22 notes |
| Independent analyst | Only `pack/`, never the design | Tags for seven rows from the records, six of them matching d2.3; nine counted reads, all in section 1's table; 15 points |
| Attribution check | d2.3 against the packs, row by row | 3 blockers and 22 notes |

This thread read each of the 62 points against the lines it names. All three blockers hold, and each is fixed in d2.4:
row P20c's tag, K2's sentence on the counted fixture, and section 5, item 1's sentence on the tie decision (item 1 of
the last list in this document's head; section 8). On row P20c the two reviewers who gave a tag disagreed: the
independent analyst read OWED from the packs, and the attribution check read OPEN from the row's own cell. The
second is right. Most notes are the same kind of error as
before: a sentence in this thread's voice that is wider than its record, or a record's own limit left out of a
quote.

What round 3 leaves open about this document. Rule 4 of section 0 says the document is finished when a fresh round
finds no blocker. Round 3 found three, so by that rule d2.3 was not finished. d2.4 fixes them, and round 3 did not
read the text d2.4 changed. The stop this thread set before the round covered only a round with no blocker, so it
does not apply here, and Luan's instruction asks for debate rounds until the design is settled (this document's
head). What happens next is written here before its result. One reviewer, with the lens that found the three
blockers, reads every line d2.4 changed against the records, under the same definition of a blocker.

- If it finds no blocker: round 3 read the text that did not change, and one reviewer read the text that did. That is
  not a fresh round, and this document will claim no more than that.
- If it finds a blocker: the fix is to cut a sentence back, delete it or move a tag. No new sentence in this thread's
  own voice is written for it, and the status stays a corrected draft.
- Its notes are listed in `debate/d2-round3-fold.md` and are not folded. Folding the notes of round 3 is what made
  this many changed lines.
- Either way, no further read follows in this thread. The rows that are OPEN, OWED or Luan's close in their owners'
  runs and in Luan's decisions, not here.

**The result (2026-12-11, 00:07 CST).** The reviewer reported no blocker and 17 notes. Its report, as typed, is
`debate/d2-round3-changed-lines.md`, and its points are listed in `debate/d2-round3-fold.md`, section D. By the lines
above, the notes are not folded: the sentences they name stand in this document as d2.4 wrote them, and a reader
should take section D with them. This thread did not re-derive the 17 notes from the records. Round 3 read the text
that did not change, and one reviewer read the text that did. That is not a fresh round. The reviewer could not check
the git statements in the changed text (the heads and fetch time in section 0's table, the count of commits on the
landing branch, and that four plan notes are not on `main`). Those rest on this thread's own commands. After the
read, this document changed in three places only: this paragraph, and the two sentences in its head that said no
reviewer had read d2.4. That was draft d2.4 as commit 8e5a464dd.

**The fold of the 17 notes (2026-12-11, d2.5).** Luan wrote at 00:17 CST: "fold". d2.5 cuts each sentence back, or
puts the record's own words in its place. `debate/d2-round3-fold.md`, section E, has one row per note with the record
it was read against. Two counts are corrected: the reviewers of round 3 in this document's head, and the legs in
section 1's table. One paragraph is new, under section 0's table, on a head that moved. What happens next is written
here before its result. One reviewer reads every line d2.5 changed against the records, under section 0's definition
of a blocker.

- If it finds no blocker: one reviewer has read the changed text of d2.4 and of d2.5, and round 3 read the rest. That
  is not a fresh round, and this document claims no more than that.
- If it finds a blocker: the sentence is cut back or deleted, the cut is listed in the ledger, and it is not read
  again.
- Its notes are listed in the ledger and are not folded unless Luan asks.
- No further read follows in this thread unless Luan asks.

**The result of the read of d2.5 (2026-12-11, 00:40 CST).** The reviewer reported no blocker and 9 notes. Its report,
as typed, is `debate/d2-d25-changed-lines.md`, and its points are listed in `debate/d2-round3-fold.md`, section F. By
the lines above the notes are not folded, and no further read follows unless Luan asks. This thread did not re-derive
the 9 notes from the records. Three of them are about the paragraph on pull request 31 under section 0's table, which
d2.5 added in this thread's own voice. A reader should take that paragraph with notes E6 to E8, and with the result
recorded under note N19 in `pack/RELAYS-coordinator-1211.md`. The reviewer could check that no tag moved only from the
diff, and could not check the git statements. One reviewer has read the changed text of d2.4 and of d2.5, and round 3
read the rest. That is not a fresh round. After this read the document changed in three places only: this paragraph,
and two sentences in its head that said the read was still to come.

**The delete pass (2026-12-11, d2.6).** Luan wrote at 01:19 CST: "delete". The nine noted passages are removed from
this document, with no word added to them. `debate/d2-round3-fold.md`, section G, lists each removal. Besides the
removals, d2.6 adds this paragraph and two sentences in the document's head, and changes the draft number. No reviewer
has read d2.6.

**Luan's ruling on a readout that forgets (2026-12-11, d2.7).** Luan wrote in the project chat at 02:15 CST: "Readout
that forgets by design is not acceptable, offline search loop needs more review to see if it fits the SNDL Engine"
(note N23 in `pack/RELAYS-coordinator-1211.md`). The first half is the owner's ruling. What prompted it was piece C of
the advice reviewed in `research-round7-digest.md`: a readout with a forgetting factor below one, which the advice
wants "so the readout gradually forgets old dynamics" (note N20). That option is dropped. It was never a row of this
register, so no row is removed, none is added and no tag moves. The second half of Luan's message is answered in
`research-round8-search-loop.md`. Besides this paragraph, d2.7 adds two sentences in the document's head and changes
the draft number. The plan is not edited. No reviewer has read d2.7.

**Adopted (2026-12-11, d2.8).** Luan wrote in the project chat at 03:20 CST: "Proceed with the revised SNDL Engine
plan, save that plan as the ultimate goal" (note N27 in `pack/RELAYS-coordinator-1211.md`). The message replies to the
coordinator's chat message of 03:16 CST, which reports two overnight results: this thread's on the search loop, with
the readout ruling, and the self-improvement thread's on the reservoir's settings. It names no file. The coordinator
reads "the revised plan" as this design at d2.7 (N27). This thread reads it as two documents together, because rule 3
of section 0 makes this one a diff against the plan and not a second plan: the plan of record
(`PLAN-FINAL-2026-09-02.md`, rows G0 to G11) with the four notes of 2026-12-10 that this branch carries, and this
design as the register of where each part stands. The two readings name the same engine, and on either one d2.8 is the
adopted design.

What adoption does not change:

- No tag moves. Of the 46 rows, 23 stay OPEN, OWED or Luan's. They close by the reads in section 6, not by this
  message.
- The nine items of section 5 stay Luan's. This thread does not read the message as an answer to any of them.
- The owner's recorded test for when the engine counts as done stands as section 0 prints it.
- It approves no run, no build, no push to `main`, no live use and no restart.

One earlier owner sentence about the goal stands beside this one. Plan row G10, as this branch carries it, says of
recursive self-improvement: "The owner made this the engine plan's most important goal on 2026-12-05". The same row
calls it "the arc after the engine". This document ranks neither sentence above the other.

Three places in this document are older than records now on other branches, and they are not rewritten here:

1. Section 5, item 7 prints the sign rule past 1,024 units as unruled. The join thread's closing record (pull request
   31 at 5f5383989, not on `main`): "No forcing rule is adopted." It adds: "JOIN_GROWTH_LIMIT stays 1,024, joins stay
   off, the coin stays held, and live joins remain Luan's yes." It reopens "only when a live join past 1,024 is
   actually in view".
2. Section 0's table prints pull request 31 at bea314b3a.
3. Row P17 was written before the G10 thread's draft put the reservoir's own settings outside the values the brain
   may write (pull request 28 at 6d590aabf, not on `main`; note N26).

The research notes of rounds 6 to 8 are separate files in this folder and are not rows here: by rule 2 a paper moves
no tag. How the adopted design reaches the plan files is in `landing-list-2026-12-11.md`. Besides these paragraphs,
d2.8 changes the status line and adds two sentences to the head. No reviewer has read d2.8.

**After adoption (2026-12-11, 03:45 CST; the draft number stays d2.8).** Luan wrote two standing rules in the project
chat (note N32 in `pack/RELAYS-coordinator-1211.md`). At 03:30 CST: "my approval is automatic for builds that goes
through the test-selection tool's battery". At 03:31 CST: "I approve of any decision as recommended, save that as a
rule too." Three things in this document are older than those two sentences and are not rewritten here:

1. Row P10 and section 5, item 4 print the correction question (review decision 6) as Luan's and unanswered. On the
   second rule the coordinator settled it as reviewers C and D recommend, option C (N32). The correction rule is in
   plan row G5 on this branch, in a dated note of 2026-12-11. Their options file in this folder is still unsigned.
2. Row P20b and section 5, item 2 print decision 2 as Luan's. This thread read no recommendation of reviewers C and
   D for it. The review of 2026-12-10, which this thread wrote, recommended its option (c), to measure the damage
   first. Whether the second rule settles decision 2 on that is not this thread's to say.
3. The adoption paragraph above says adoption approves no push to `main`. The first rule now says how a build
   reaches `main`. This thread still pushes to its own branch only.

No tag is moved by this note, and no reviewer has read it.

Added 2026-12-11, 03:47 CST. Two statements in the note above are already older. Reviewers C and D have signed their
options file, as relayed (note N33). They have also given a joint recommendation on decision 2, and the coordinator
settled it under the same rule: saved answers are protected as an outcome rule, by a trial on a copy and not by
barring units. It is a dated note in the plan on this branch, placed before the paragraph on order and limits. Row
P20b is older than that and is not rewritten here.

**Research round 5 (2026-12-10, during round 3).** Luan wrote at 22:50 CST: "Consider external sources as well using
/webgrab". Round 3 worked from the project's records only. This thread then read nine
published sources on the rows that are still OPEN, OWED or Luan's, where the earlier rounds had left a gap. The notes
are `research-round5-digest.md`, and the list is in `SOURCES.md`. No reviewer saw them. By rule 2 of section 0 they
move no tag and enter no row. They give four questions, each for a named owner, and section 7, item 10 points at one
of them.

**Ambition record.** Axis: depth. Rung picked: a register in which every row is backed by a quoted record or says what
is owed, checked by reviewers who re-derive each quote from its source. The rung above is pre-registering the owed
reads themselves. It was not picked because sample size and seeds belong to the owning threads' pre-registrations and
their reviewers (P1 amendment), not to a design note. Outside judge: the quoted records, a fresh debate round held
to the blocker definition in section 0, and since d2.2 the owning thread for each status line (rule 5).
