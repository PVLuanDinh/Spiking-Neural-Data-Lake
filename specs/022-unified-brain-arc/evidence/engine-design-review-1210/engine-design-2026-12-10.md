# SNDL Engine design, part by part (2026-12-10)

Status: DRAFT d2.1. Docs only. UNCERTIFIED. Nothing here is built, run, frozen or adopted, and no seed is claimed. It
edits no policy, plan row, frozen text or code. Draft d1 is commit b5289081d. Draft d2, rewritten after debate round
1, is commit fa64f8110.

Why it exists: Luan wrote on 2026-12-10, "Keep going through research (use /webgrab) and debate rounds until the full
SNDL Engine design is settled". Round 1 (four reviewers, eight blocking findings, all upheld) is in `debate/`, with one
row per finding in `debate/d1-round1-fold.md`.

How d2 differs from d1: it is shorter on purpose. Three drafts in a row were overturned on content this thread wrote
itself. d2 carries signed sentences, policy lines and plan lines. It writes no reading for a read another thread owns,
and it withdraws this thread's own reader proposal (section 8).

What d2.1 changes, and nothing else. Luan's ruling of 2026-12-10 21:03Z moves pool growth to DECIDED (row P6d), and the
wiring question it leaves open becomes its own row (P6f). The join rows (section 1 item 3, rows P6a to P6c, section 6)
now quote the join design's decided third round and the lane ruling of 2026-10-29. d2 had read two items of that round
and quoted the second round as if it stood. Row P14c gains what this thread has since read. Sections 5 and 7 follow.
The background is `join-connection-picking-research-1210.md`, which decides nothing.

## 0. What "settled" means here (changed from d1, openly)

1. Every row of the register in section 3 carries exactly one tag.
   - **FIXED**: `docs/POLICIES.md` or the plan of record fixes it. The line is cited.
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

A finished document is not a settled engine. Of the 45 rows, 22 are FIXED or DECIDED. 13 are OPEN and close only when
their owners run the named reads. 6 are OWED. 4 are Luan's, and section 5 adds one more decision that is no single
part. No further debate round in this thread can close any of those 23 rows.

## 1. The finding to lead with: never-forget across problems has no decided mechanism

Three round-1 reviewers reached this separately, and the records agree with them.

**Decided, inside one problem only.** Reviewer A's signed sentence for the filtered-birth row ends "with no admitted
neuron narrowing another pair" (full text in section 3.2). That count is zero by construction: "Harm is impossible by
construction under FILTERED: a nonzero count is an instrument fault, not a finding" (filter design, r3 fold 4).
Reviewer B's signed wording: "the row shows the filter costs no solves, not that it adds any."

**Fixed as criteria, not yet run.** The plan's reds fail the engine when "an earlier solved problem regresses past its
bound" (G-R9 (v)), when "a mask that unsolves the problem is accepted" (G-R6), and when "the old mapping regresses
past its bound" (G-R3). The lake never drops a record (P4b). The README's steps 4 to 6 measure forgetting on the brain
as built.

**Not decided, across problems.**

1. Admission of a new unit. "the scoped door read is the guard; the unscoped bound must not gate (it refused every
   birth, silent ones included; 184f75957)" (filter design, r2). The door therefore judges a birth on its own problem.
   The cross-problem row is owed "before any live use": "the breadth-vs-held-silence row (several solved actors whose
   held texts overlap P's) and a second fixture" (reviewer A, 12-10).
2. Teaching a reader on shared lines. The one signed sentence about it says the bounded-replay reader "is not a
   never-forget mechanism on shared output lines" (section 4, K1).
3. Joins. Under the lane ruling of 2026-10-29 a join re-points entries of the existing pool: "each such entry is
   retargeted to pre = N with probability 2/(N+1)". The decided join design (r3, reviewer level; row P6b) guards
   earlier problems by design: "The join is applied first on a copy inside the sleep transaction and commits only if
   the solved predicate and the retention bound on earlier problems hold." It also stages the join: "If the join shows
   nothing, it is not built into the live path (P8)." This thread found no record that the guard or the contrast has
   run. The contrast draft says "Nothing is frozen and nothing has run", and the ruling's two deciding comparisons
   "each owe a Sample size (P1) section ... before either can decide" (its Amendment 1). A leave is a mask, and "No
   path reverses a leave yet" (r5). "First run on the live brain stays Luan's own yes." (Rows P6b, P6c, P6d and P6f.)
4. The guards for first live use. "Fork first-live-use guards: retention read over every solved actor", an
   "out-of-trial deposit guard", and a third row: "Nominal owner G3, not started" (census of 12-06, item 3).
5. The install guard. Its design asks that "every other posed actor's held_out.v1 record is byte-equal on the staged
   copy". That design is a first draft and its switch is Luan's (row P13d).
6. Sleep plasticity and pruning. Row G6's reads (row P13c). P4d lists "a sleep-pruning or sleep-plasticity benefit"
   under "Not claimed".
7. Luan's decision 2 (row P20b) is open.

d1's rule B said never-forget "is kept by guards at the door" and that a change is "refused if it moves" a solved
answer. That was one option of decision 2 written as a rule. It is withdrawn.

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
6. **Slept.** Prune and save (P13a, P13c). A kept unit joins the reservoir (P6b, P6c, P6d, P6f). A certified answer is
   installed only if Luan says so (P13d).
7. **Returned** to the brain (P11, P11c).
8. **Restarted.** A fresh process answers from lake rows alone (P1).

Luan's four goals for the engine, and the rows that hold them:

- **Never forget.** Section 1 and rows P20a to P20c.
- **Recursive self-improvement and self-directed problem solving.** Row P17. Plan row G10 adopts the G10 thread's
  record as it stands: "none on `main`, so nothing in this row is claimable yet", and "Not yet pre-registered."
- **Compose first, grow only when needed.** Growth needs a certificate (P3a). Composition is rung C of G10, which the
  plan row records as "blocked on routing". Which growth form survives is owed (P9e).
- **Scale to millions and billions.** Row P16. Plan row G11 is "Not yet pre-registered."

## 3. The register: 45 rows, one tag each

### 3.1 FIXED (15)

| Row | Part | What fixes it |
|---|---|---|
| P1 | One lake, one journal, restart from rows | P4b. P4d: "Units are journaled into the lake when grown"; the reservoir's "seed, learned deltas, transport record and fed-in neurons are lake records, and a restart rebuilds it exactly". Reds G-R9 (iv) and (vi). |
| P2 | A problem, its solved test, its budget | P4d: the solved test is "fixed when the problem is posed and scored on data the growth did not fit". Plan row G2: "Each problem pre-registers its SOLVED predicate and its growth budget before any run." |
| P3a | First growth needs a certificate; contradictory labels never grow | Plan row G3, "Trigger": "A MULTICLASS inseparability certificate matched to the learner's argmax", and "Contradictory labels are a data diagnosis, not growth." P4d: "Grow only while a problem's solved predicate fails". |
| P6a | Fed units go into the one reservoir | P4d: the brain "feeds them into the LIQUID RESERVOIR". Status on 12-05: "today no grown unit drives `Brain.reservoir` at all" (join design, second round). The confirmations after its third round add: "What is still missing is F32 landing and the posed-door pools retiring." |
| P7a | The reservoir, as a part | P4d. It is owner-drawn, so a null never deletes it (quoted in section 4, K2). |
| P8a | Weight transport is permitted | P4d: "Weight transport into the reservoir (copied values or driving activity) feeds its activations; the e-prop invariant's transport stays forbidden." |
| P9a | Readout neurons, as a part | P4d. Plan row G5, "Readout neurons (connections 4-5; added 2026-09-25)". |
| P11 | The return path, as a part | P4d. Plan row G5: readout neurons project back "through a declared port (FR-012) with plastic synapses, never into the action gate". Unbuilt: it "Needs G3's feed (a solved posed population) and the D10 Path X/Y ruling" (census of 12-06, item 7). |
| P12 | Pause at the budget | P4d: "at the limit the brain reports UNSOLVED, stops growing, and keeps the problem OPEN to retry after sleep or new teaching". |
| P13a | After a solve, sleep prunes and saves | P4d: "a prune removes a unit from the active network, never its lake record"; "the solve requests sleep from the daemon's one scheduler". Plan row G6 (d). |
| P14a | Organizing unit: grown columns on an anatomical map | P4d, "owner decision C". Plan row G7. |
| P14e | An unlabeled grown neuron is refused | P4d's provenance check: "an unlabeled unit is refused". Red G-R7. |
| P18 | Order of experiments | README, "The deciding path", steps 1 to 8, ending "The full-engine test (G9), last". Two standing pauses. Step 3: "PAUSED 2026-12-02 (owner, verbatim: \"Pause step 3 and go to step 4\")" (tasks.md, T129). G9: "G9 does not freeze and spends no confirmatory seed until the new readout-encoding row (\"Redesign how posed problems read the reservoir\") decides" (G9 re-cut, R1.21, "reviewers C and D, reversible"). |
| P19 | The engine's own gates | P4d, "Gate specification": an engine-works red, a reservoir rebuild check, a provenance check, and the drawn connections as manifest ports. "Count each before promoting". |
| P20a | Retention is a pass-or-fail criterion | Reds G-R9 (v), G-R6 and G-R3, quoted in section 1. |

### 3.2 DECIDED (7), each in its record's own words

| Row | Part | The record |
|---|---|---|
| P4 | Unit source: the default draw, on one fixture | Reviewer A, 2026-12-09: "On 24 fresh seeds of one fixture (i.S1C0, cold-key teaching, no nights in the teach phase, dev brain seed 0), growing new neurons from random-feedback births with a random pick let the brain's own reader learn and hold the problem on 23 of 24 seeds, against 0 of 24 for today's per-text witness target (exact one-sided McNemar p = 1.2e-7). Not shown: that these births beat a single random birth (SHAM, report-only, also 23/24); any other fixture or scale; live use." Consequence, same file: the per-text target "loses the P2 comparison and retires as the default draw". Not on `main`. |
| P5a | Guard inside one problem: the pair filter, on one fixture | Reviewer A, 2026-12-10: "On 24 fresh seeds of one fixture (i.S1C0, cold-key teaching, no nights in the teach phase), growing new neurons from random-feedback births, keeping only a birth that separates the stuck pair without narrowing any other pair, let the brain's own reader learn and hold the problem on 24 of 24 seeds, with no admitted neuron narrowing another pair. Growth was refused at 3 of 27 offers and those seeds solved at a later draw. Not shown: that the filter adds solves over unfiltered random births (SHAM, report-only, also 24/24); any other fixture or scale; live use." Reviewer B: "On this fixture and platform key, filtered births keep the learned solve on 24 of 24 seeds; SHAM (report-only) also reads 24 of 24, so the row shows the filter costs no solves, not that it adds any." Not on `main`. |
| P6b | When a fed unit joins, and that it can leave | Join design r3, "DECIDED (reviewers C and D, two rounds, each argued the other's side)", a "Reviewer-level decision under Luan's standing debate rule of 2026-12-05 08:39Z (reported to Luan after)": "A fed unit joins at the first sleep review that keeps it." And: "Leaving exists. An append-only \"leave\" row applies a reversible mask." Its fifth round adds: "No path reverses a leave yet." Its third round ends: "First run on the live brain stays Luan's own yes." Not on `main`. |
| P6d | Pool size: the reservoir may grow past 256 units by joins | Luan, 2026-12-10 21:03Z, in the project chat, relayed to this thread by the coordinator: "The reservoir may grow past its current 256 units when new neurons join it". This thread reads it as the answer to the review's decision 5 for growth by joins. Plan row G3 had held that arm, "A separate arm lets a fed neuron also become a reservoir unit, so the reservoir grows past G1's N = 256", for the owner "to ratify a growth target inside the reservoir". Not stated by the sentence: a size or a cap; a scratch-only or a live scope (the review had recommended "ratify for the scratch slice only"); units born inside the reservoir without a join; how a joined unit is wired (row P6f). On the cap, a lane record of 2026-10-29 read earlier owner words as "steady, uncapped"; that reading is the lane's. The sentence is in no plan row and in no repository file outside this folder. |
| P7b | Which pool, and its form | Luan, 2026-12-05 04:56Z: "I approve all 3 as recommended", read in that record as: posed problems "run on a per-episode `copy.deepcopy(brain.reservoir)` with the live pool and the lake unchanged". Form, plan row G1: "selection record 0bd1de7: winner g1 LSM {k 8, w 0.25, lambda 0.9, g 4, T_in 1}". |
| P13b | No automatic replay at sleep | Plan row G6 (a), dated 2026-10-28 "(owner #1039)": "the three capabilities retired on 2026-10-13 (automatic replay/deposit, Benna-Fusi rest/rebind, automatic `attractor.sleep` learning) are not incumbents to measure here". |
| P15 | Input: raw frames | README step 2: "A fixed 700-channel frame source on a dedicated brain, an owner-ruled change that also versions the lake's percept encoding." This thread did not read its records. |

### 3.3 OPEN (13): the owner's read, and the outcome readings already written

| Row | Part | Owner | Candidates | The read, and where it stands | What its outcomes mean, quoted |
|---|---|---|---|---|---|
| P3b | Repeat rule inside the loop | G3 thread | "the literal loop (grow after every unsolved attempt, the owner's rule) and a certificate-gated loop (grow only while the certificate still fires on the augmented code, otherwise attempt again)" | G3's loop arms, "each against the presized and random arms at matched final size" (plan row G3; pre-registration 2.6, frozen on `main` by commit 1d99ff461). Not run. | Plan: "a literal-loop gain that the presized twin matches is L2's null again, not a growth gain." Red G-R3: "the loop reports solved on a constructed unsolvable problem or does not pause at its budget". |
| P6c | Join form: joined, or kept feed-only | Join-caller thread | "joined vs kept feed-only" (r3 item 6). The contrast draft's arms are FEED, JOIN and JOIN-RAND, "the control that is not the method". The second round's options J1, J2 and J3 are not quoted here: r3 "supersedes the recommendations above where they differ". | r3 item 6: "The join is staged behind a named, pre-registered dev-seed contrast (joined vs kept feed-only, plus a same-process re-read)." That contrast's pre-registration is draft r1: "Nothing is frozen and nothing has run." Unsigned proposals for that draft (one more arm and a retention read) are in the connection-picking note, section 9. | r3 item 6: "If the join shows nothing, it is not built into the live path (P8)." The draft's rule: "Otherwise: NOT MET; the join is not wired live; the seam's deletion is proposed (P8)." |
| P6e | Feed charge (connection 2) | G3 thread | "fed; the same neurons read directly by the readout (no reservoir); a feed from norm-matched random units" | Plan row G3's feed arms. Not run. | Red G-R3: "the fed arm (connection 2) does not beat the same neurons read directly and a norm-matched random feed". |
| P7c | What carried state or recurrence changes | Section 4, K3 | Section 4, K3 | Section 4, K3 | Section 4, K3 |
| P8b | Transport form and charge | G9 campaign | Copied values, or driving activity: "both forms as arms" | G9's arm: "the transport neutered (a norm-matched random matrix for the copy form; the brain's drive time-shuffled for the activity form)". G9 is on hold (P18). | "P2 keeps one transport form." Transport "lapses only on its own measured failure, the whole engine failing G-R9 (i) or G-R9 (ii)'s transport neuter changing nothing" (P4d). |
| P9b | Reader rule when label sets share lines | Section 4, K1 | Section 4, K1 | Section 4, K1 | Section 4, K1 |
| P9c | Tuning port (connection 5) | G5 thread | None named | "a neuter-A/B on that port shows the brain's tuning charges the readout (P3)" (plan row G5). The G5 designs are pre-data (census, item 7). | Red G-R5: "neutering the brain's tuning port leaves the readout unchanged". P4d: "A connection that charges nothing is reverted, reported, and stays build work (P0)". |
| P9d | Which tuning rule | G5 thread | Each "an arm against `OnlineReadout` (delta)": a trace-delta challenger; STDP with L1b's controls; predictive coding "by ADOPTING `readout/predictive_coding.py` (P2)"; topographical clustering by adopting `reasoning/spiking_som.py` | Plan row G5's arms. Not run. | Red G-R5: "the challenger loses to the delta readout, or its gain survives a shuffled teaching signal or neutered coupling". P4d: "one tuning rule per readout job". |
| P11c | Return path charge (connection 6) | G5 thread; G9 campaign | None named | "neuter the return path, and the brain's own next answer and next attempt must change, measured against a time-shuffled return" (plan row G5). Unbuilt (P11). | Red G-R5: "neutering the return path leaves the brain's own next answer and attempt unchanged against its time-shuffled twin". |
| P13c | Pruners, mask search, sleep trigger, longer sleep | G6 thread | Plan row G6, (a) to (e) | Row G6's arms, "after R2/R3". The R2 sleep replay test "blocks G6's deciding read, so blocks G9" (census, item 1). Not read by this thread. | Red G-R6, for example "a mask that unsolves the problem is accepted" and "extended sleep gives no registered held-out capability gain over equal-compute replay/plasticity controls". |
| P14b | T1: a column batch against single neurons, a presized network and random attachment | Section 4, K2 | Section 4, K2 | Section 4, K2 | Section 4, K2 |
| P14c | T2, T3, and T4's wiring half | G4 thread | The H01 prior against shuffled positions; a Gaussian against the exponential and flat models; rule-grown wiring against random attachment | Plan row G4. Read in part for the connection-picking note (pack part D of `EXCERPTS-join-picking-1210.md`). A closing record of 2026-12-05: "G4 Part B ends REFUSED", read there as "REFUSED. This is a blind instrument, not a null (P8 item 4). Nothing is said about H01's wiring." The Part D design, second round: W1 "passes NO partner sets, so the shared-partner term is OFF (beta inert) until Part B2's record". The rest of row G4's drafts is not read. | Red G-R4, for example T2: "growth with the H01 prior does not beat the same prior with positions shuffled (the H01 prior is then reverted and the map part of C deleted, the owner told; POLICIES P4d)". |
| P14d | T4's task-score half | G9 campaign | Rule-grown wiring, imposed columns, random attachment | G9. On hold (P18). | Red G-R9 (vii): "rule-grown wiring scores below imposed columns (a decision-C red, under POLICIES P4d's null rule)". |

### 3.4 OWED (6): no record names the read, or none says what its outcomes mean

| Row | Part | What is owed | By whom |
|---|---|---|---|
| P5b | Guard across problems | "Still owed before any live use: the breadth-vs-held-silence row (several solved actors whose held texts overlap P's) and a second fixture." No record says what that row's outcomes mean. | G3 thread, reviewers A and B. "First live use is Luan's." |
| P9e | One reader and one growth form (P2) | Two reader lines exist on branches: the reader thread's event-code reader E.S1, and the posed path's rule `label_margin_v1`. This thread found no record of how they combine or which survives. Three growth forms answer one finding: a reader widened by joined units, grown units inside the readout, and G10's rung C. The growth draft lists "O1: mechanism choice with G3 and G10 rung C (coordinator)." No A/B is written. | The review of 12-10: "needs an owner: one thread to run the A/B that reduces the three growth forms to one (P2)." The coordinator assigns it. |
| P11b | Who answers when no problem is named (K4) | No record this thread read designs the choice among posed readers for an input that names no problem. | No owner named. Nearest: the G5 thread's return-path design (census, item 7). |
| P16 | Cost per unit and per answer at scale (K5) | Plan row G11: "Not yet pre-registered." Its red is written: "the instrument must flag a planted dense path and a planted size-refusing restore." | No thread owns row G11 yet. |
| P17 | Recursive self-improvement | Plan row G10 adopts the G10 thread's record: "Not yet pre-registered." | G10 thread and its reviewers. |
| P20c | The mechanism that keeps answers across problems | Section 1. No record decides one. | G3 thread (section 1, items 1 and 4), reader thread (item 2), join-caller thread (item 3), G6 thread (item 6), after Luan's decision 2. |

### 3.5 LUAN (4)

| Row | Part | The decision | Record |
|---|---|---|---|
| P6f | The wiring rule, for the first slice and for a join | "Does decision C have to hold in the first slice?" (review decision 7, not answered). The review adds: "Using plain units first would be a waiver for the slice only". A second question is new and unsigned (the connection-picking note, section 4, question S): does decision C's wiring rule apply to connections inside the reservoir? | The draw as built follows a lane ruling of 2026-10-29 (the lane integrator's, accepted by the launcher; not a ruling by Luan). Join design r6, a gap named by reviewer C: "`KernelLsmPool.draw_join` draws a uniform random row with a sign and no layer", "The join design as built and decided does not meet that owner decision", "The draw is not changed here: changing it needs its own debated design", and "The coordinator reports the gap to Luan." Background that decides nothing: `join-connection-picking-research-1210.md`. |
| P10 | Correction rule | "When a teacher corrects an answer, does the correction change that one item or the rule?" (review decision 6; asked 12-10, not yet answered) | Signed, block 50050: "Fa cannot accept a correction." And: "Any future replay design or adoption text must say how a deliberate re-teach of the same item replaces the stored one." Plan row G0 (a) landed a correction path for chat only. |
| P13d | Sleep install of a certified answer | "the brain may install what its certificate proves, labelled \"not learned\", or keep only learned solutions" | Install design r0: "B records this as the losing option. It goes to Luan framed as a choice, never built without both reviewers and Luan's yes." Reviewer B, 12-08: "the install's first live use is Luan's". |
| P20b | May a saved answer be disturbed by what comes later | "(a) saved answers are protected, and feeding, sleep plasticity and pruning are barred from the units those answers read; (b) nothing is barred, and old answers are re-checked and repaired after each sleep; (c) measure the damage first." | Review of 12-10, decision 2. Put to Luan again on 12-10 with two readings of option (a), which are set out, unsigned, in the connection-picking note (sections 5.3 and 10). |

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

**Dev rows, in the thread's words, not signed as a mechanism.** A third task with two new labels on the same lines:
"E.S1, F1L and F1E never learn it in 60 epochs (accuracy 0.0 on 20 of 20 seeds) and keep A and B"; "F2 learns it on 20
of 20 seeds and then answers C/D everywhere, so A and B fall to 0.0". The thread labels its explanation "not a tested
mechanism". Its stop rule then fired: "this reader family on shared pool lines cannot both keep and learn on this
fixture, and the row goes to the growth mechanism as a structural row."

**The read.** The growth row g1, block 50090-50109 (20 seeds, dev, exposed). Judged pairings: E.S1 + growth and F2 +
growth. "A pairing passes only if it passes every bar on both (a) and (b), never on either one alone". Not published
when this was written (reader branch head 3fcbafc00, fetched 2026-12-10 14:50 CST).

**What its outcomes mean, written by that thread before the block (dated line g1-1).**
- Reviewer C: "If inters passes while GE learns no C, the limit is E.S1's surplus margin on old labels drowning a new
  label, not line capacity. In that case F2 + growth is the real candidate." And: "If inters fails, generic grown lines
  add no usable capacity on this fixture, and what makes a line task-specific is the join rule's job."
- Reviewer D, for every result note: "The judged stand-ins add lines without selection. A fail on (a) or (b) does not
  show that real, selected joins fail. That needs the live re-read."
- In every result: "Real joined units need their own re-read on this row's bars on the live join path before any live
  claim. This row's results are dev results on fixture stand-ins; adoption waits for joins being on and for that
  re-read."

By those sentences the block cannot adopt a reader and cannot show that joins fail. It chooses what that thread reads
next.

**Owed, and not this thread's to write.** Which live path needs one reader to hold several label sets. On the posed
path a reader belongs to one posed actor (the install design writes "Only that reader's neuron weights"), and the
three-task cell is a dev fixture. The answer decides whether K1 blocks the engine or one fixture. Owner: the reader
thread or the coordinator.

**One idea passed on.** Two round-1 reviewers, working apart, noted that accuracy below chance does not tell
overwritten weights from old labels being out-voted at the read, and that a read restricted to the old labels' neurons
would. It is in `note-reader-thread-restricted-read-1210.md`, unsigned, for C and D to take or leave.

### K2. Growth against a network built in advance (rows P14b and P4)

Owner: the G3 thread (reviewers A and B) for T1's arms, and the G9 campaign for the engine-level read.

**Signed.** The two sentences in section 3.2, each with its own "Not shown". And reviewer B's sentence for Luan on the
earlier 8-seed run, whose signed reading against random units is INCONCLUSIVE: "On one small test problem, over 8 fresh
seeds, growing new neurons let the brain solve a problem it could not solve without them (8 of 8 against 0 of 8). In
every one of those 8 the answer weights were installed at sleep from the brain's own proof that a solution exists, not
learned step by step. Adding random neurons instead also worked on 5 of 8, 4 of them by ordinary learning, so this run
does not show that choosing the neurons beats adding them at random." B's dated line adds that those 4 were
"taught-on-warm-keys learning".

**What kind of problem the counted fixture is.** The G10 generator contract calls i.S1C0 "The state problem". The G2
record reads the same cell this way: "S1C0 plain max 0.5 over 150 epochs", and "S1C0 with explicit history solved after
1 epoch". The presized control of that record "must NOT solve S1C0 plain (no state; exact bound)". So on this fixture
a presized stateless layer is defined to fail, and the counted rows hold no arm with explicit history in the key.

**Not measured.** Growth against any network that held its final units from the first presentation; any second
fixture; live use. (Reviewer A's two "Not shown" clauses; ledger rows I3 and C-e4.)

**The read, and the reds that judge it (plan, Part F).** T1's arms in row G3, "a column-sized batch vs single neurons
grown next to the worst readouts vs a presized network of the final size vs random attachment, at the same neuron
budget", and row G9's arm "growth OFF at the engine's final size". Not run.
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

Owners: the thread that holds task T129 (the stream test), and reviewers C and D (the G9 campaign's posed arms).
Candidates: carried state against a reset twin, and recurrent wiring against none.

**On the live stream.** Plan row G1 records "live D near -0.006 for every candidate, inside band_D", and cautions that
"G1(b)'s candidate comparison did not show live D sensitive to a carrying defect". The README says of it: "The earlier
result on this question was a null on a stream with no usable history." Red G-R1 carries the consequence: "on a null,
\"carried state helps\" is refused; the reservoir is claimed only by G-R9".

**On posed problems (G9 re-cut, reviewers C and D, 2026-12-05).**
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

**An owed link.** Since that ruling a learner does solve a three-turn problem: i.S1C0, 24 of 24 (section 3.2). That is
the condition the ruling's second fold names for a re-read, and its labels are "bound to the posed reader at 9ae29fd4
and to one-tick reset reads". This thread found no record that anyone has re-read them. Owner: reviewers C and D. One
related line from the G3 thread, on i.S1C0 with every grown unit removed, gives the pair separations as "1.0583, 1.0427
(the reservoir already separates them), 0.0211 and 0.0596 (hard)". The file does not say whether that carry is
recurrent wiring.

**The reads, and where each stands.**
1. README step 3, "A new carried-versus-settled test" on the raw-frame stream. Task T129 is paused by Luan (row P18):
   "Re-open after the reservoir / encoder input-widening row, with a new version." Its own prior: "a null is expected;
   it is recorded with its scale and owes one 10x re-test before any deletion."
2. Luan's ruling of 12-05, item 3: "keep-state versus reset on that copy is measured (with replay determinism) before
   the F32 build." The ruling was routed to the G5 instrument thread and the steps 6-8 thread. Not run, as far as this
   thread read.
3. The G9 campaign's arms, on hold (row P18).
4. The join contrast (row P6c).

**What a null means.** The reservoir is owner-drawn, so P4d's sentence in K2 applies: its implementation is reverted,
it is not claimed, and Luan decides.

### K4. Who answers when no problem is named (row P11b)

The posed door names the problem. Chat input names none. Plan row G0 landed "The learned route consumed by the reply",
and "The repaired learner is the incumbent every later G row must beat." No record this thread read designs the choice
among posed readers for an unnamed input. Nothing is designed here.

### K5. What the guards and the certificate cost (row P16)

Measured: the staged pair read costs "0.06 to 0.08 s per candidate" (learnability look). Debts written by their owners:
the certificate at 2,048 lines "is owed a timing row before any live use" (install design, section 7); and for a reader
widened per label, "weight memory is labels x total lines", which is "about 2.6 x 10^10 weights" at 10^4 labels with
256 lines each (growth draft, g1 item 7). Row G11 is the instrument and is not pre-registered. Nothing is added here.

## 5. What is Luan's

Nothing in this design assumes an answer to any of these.

1. **A tie with a presized network (review decision 1).** "If a presized twin ties the growing engine on learning,
   retention and cost, what happens to growth?" The reds are written (K2). What Luan does with a tie is not. The
   review recommended deciding when the result is in. A round-1 reviewer argued the reading should be fixed before the
   data. Both are Luan's options.
2. **May a saved answer be disturbed by what comes later (decision 2).** Row P20b. Section 1 shows what depends on it.
3. **Must decision C's wiring hold in the first slice (decision 7), and does it apply inside the reservoir (question S
   of the connection-picking note, new and unsigned).** Row P6f.
4. **Does a correction change one item or the rule (decision 6).** Row P10. Asked on 12-10, not yet answered. The
   plan change Luan approved for row G5 waits on it.
5. **May the brain install an answer its certificate proves, labelled "not learned".** Row P13d.
6. **First live use.** Of filtered births: "First live use is Luan's." Of the install: "the install's first live use is
   Luan's". Of a join: "First run on the live brain stays Luan's own yes."

Decisions 3 and 4 of the review were answered by Luan on 12-10 and are in the plan (rows G9 and G10). Decision 5 was
answered on 12-10 for growth by joins (row P6d). No plan row records that answer yet, and this design edits none.

Not Luan's, and without an owner: the A/B that leaves one growth form and one reader (row P9e). The coordinator
assigns it.

## 6. What closes the open rows

No change to the README's deciding path, and no new order. The reads below are the ones the rows name, grouped by who
runs them.

| Who | Reads | Where each stands |
|---|---|---|
| Reader thread | Growth block g1 (K1) | Run; not published when this was written |
| G3 thread | The breadth-against-held-silence row and a second fixture (P5b); the loop arms (P3b); T1's arms (P14b); the feed arms (P6e); the first-live-use guards (section 1, item 4) | Owed; arms not run; guards "not started" on 12-06 |
| Join-caller thread | Joined against kept feed-only, with the same-process re-read (P6c) | Draft r1: "Nothing is frozen and nothing has run." |
| G5 instrument thread and steps 6-8 thread | Keep-state against reset on the posed copy (K3, read 2) | Not run, as far as this thread read |
| Whoever holds T129 | The step 3 re-cut (K3, read 1) | Paused by Luan until input widening |
| Reviewers C and D | A re-read of the recurrence labels, now that a three-turn problem is solved (K3) | No record found |
| G5 thread | Tuning port, rule arms, return path (P9c, P9d, P11c) | Pre-data; needs a solved posed population and the D10 ruling |
| G4 thread | T2, T3, T4 wiring (P14c) | Read in part: Part B "ends REFUSED"; the rest is not read by this thread |
| G6 thread | Sleep reads (P13c) | After R2/R3 |
| G9 campaign | Engine arms (P8b, P14d, K2, K3) | On hold behind the reader row |
| Nobody yet | Row G11's pre-registration (P16); the one-growth-form A/B (P9e); who answers an unnamed input (P11b) | Owed |

## 7. What this thread did not read, and what it could not reconcile

**Not read.** Row G4's drafts, beyond the excerpts in pack part D of `EXCERPTS-join-picking-1210.md`. Row G5's drafts.
Row G6's pre-registration and amendments. The input rows and the raw-frame records. The G10 record beyond its index.
The one-grower rulings. G3's open-values list (`g3/G3-OPEN-VALUES-1205.md` in the project library), which holds the
budget multiplier. The posed path's cold-teach, context-witness, newborn-window and survival-draw designs, beyond what
the learnability look quotes. `evidence/g7-organizing-unit.md`, beyond the excerpt in pack block D1. The join's code
and tests, beyond the excerpts in pack part B. Each owning thread should check its own rows; a correction from an
owning thread replaces the line it corrects.

**Not reconciled.**

1. Two certificates. G3's frozen pre-registration (2.4) defines one. The counted rows report kinds from another, the
   posed path's exact certificate (SEPARABLE_IN_CONE, CAPACITY_IN_BAND and others). This thread did not read how the
   second maps onto the first's five outcomes, or whether both stay.
2. The install. Its design header reads "Design r0, NOT BUILT, design only" (12-07). Reviewer B's note of 12-08 records
   that "all 8 GROWTH solves are certificate INSTALLS on night 1". This thread did not read the build record between
   the two.
3. Two gates. Plan row G7 says "Still owed: the label gate". A `gates/unit_label_gate.py` is on `main`, and the policy
   manifest lists it under P4 beside `gates/lake_rebuild_gate.py`. This thread did not read what either covers of
   P4d's gate specification (row P19).
4. G3's pre-registration. Its title on `main` still reads as a draft that is not frozen. Commit 1d99ff461, "docs(g3):
   freeze the T111 pre-registration", is the freeze record this design cites.
5. Claimability. T131 has no plan row and no row in `main`'s tasks.md. The join design, the install design, the filter
   design and its counted rows, the reader thread's blocks and the G9 re-cut are on branches. Under P4c's amendment a
   build that has not reached `main` cannot be claimed. Every "not on main" quote here is a record of a decision or a
   result on a branch, not a project claim.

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
- **The 3 x 2 offline check.** It could not tell its two factors apart (ledger row C-c).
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

## 9. Debate record and ambition record

**Round 1, on d1 (2026-12-10).** Reports are verbatim in `debate/`; the fold is `debate/d1-round1-fold.md`.

| Reviewer | Saw | Result |
|---|---|---|
| Scope | d1, the pack, plan and policy | "not settled by its own section 0": 2 blockers, 7 majors |
| Accuracy | d1 sections 1, 2, 3 and 5 against their sources | 14 claims wrong or overstated, 3 of them blocking |
| Independent analyst | Nine pack files, never the design | Out-voting and overwriting are not told apart; growth against a full-size network is "Not shown" |
| Design critic | d1 and eight pack files | 3 blockers: the mean reader's ladder row, rule B, and a growth test that could not fail growth |

All eight blocking findings were re-checked against the records by this thread and hold.

**Round 2, on d2.** To be added.

**Ambition record.** Axis: depth. Rung picked: a register in which every row is backed by a quoted record or says what
is owed, checked by reviewers who re-derive each quote from its source. The rung above is pre-registering the owed
reads themselves. It was not picked because sample size and seeds belong to the owning threads' pre-registrations and
their reviewers (P1 amendment), not to a design note. Outside judge: the quoted records, and a fresh debate round held
to the blocker definition in section 0.
