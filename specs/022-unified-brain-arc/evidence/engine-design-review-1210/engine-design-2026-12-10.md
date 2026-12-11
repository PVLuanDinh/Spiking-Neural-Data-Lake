# SNDL Engine design, part by part (2026-12-10)

Status: DRAFT d2.2. Docs only. UNCERTIFIED. Nothing here is built, run, frozen or adopted, and no seed is claimed. It
edits no policy, plan row, frozen text or code. Draft d1 is commit b5289081d. Draft d2, rewritten after debate round
1, is commit fa64f8110. Draft d2.1 is commit b6137fa12.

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

What d2.2 changes, and why. After d2.1 was pushed, this thread read the owning threads' own branches. Until then it
had read this folder's copies of their records, and some of those copies were old. The newer copies are in
`pack/EXCERPTS-after-d21-1210.md` (blocks Y1 to Y33) and `pack/EXCERPTS-sweep-1210.md` (blocks Z1 to Z50). A tag such
as (Y21) or (Z50) in the text names one of those blocks.

1. Four statements of d2.1 said that a run or a record did not exist, and each was wrong: two in K3, one in row P11
   and one in row P13d. The records are quoted now, and section 0 gains a rule for status lines (rule 5).
2. The join rows were written from a snapshot of the join design on a third branch. The join thread's own branch
   holds a comparison frozen on 12-05 and put on hold, a decision of 12-05 at 11:33Z, three reads signed on
   2026-12-11 (UTC), and a ruling on re-pointing (section 1; rows P6a to P6f and P20b).
3. The lead finding is reworded. d2.1 said no mechanism for never-forget across problems was decided. Guards for it
   are signed on branches. What this thread has not read is a counted result (section 1).
4. The growth target past 256 units was answered on 2026-10-29, on `main`. The review's decision 5 asked Luan a
   question that already had an answer. It is closed (row P6d, section 5).
5. T3 has run, so it gets its own row (P14f). The reader's rule on shared lines is owed, not open (row P9b). Two rows
   move to FIXED (P13b and P15). Three rows without an owner are parked by the coordinator (P9e, P11b and P16).
6. The owner's definition of "engine done" is on `main` (section 0), and the rows' own pre-registrations keep
   questions open for the owner that section 5 did not list (section 5; row P9c).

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
   folder's copies and not the owner's branch (`debate/d2-round2-fold.md`). The join thread confirmed its lines on
   2026-12-11 (section 9). The other owners' lines are sent to the coordinator for the same check. Until an owner
   answers, they are this thread's reading of what it fetched. (New in d2.2.)

Where each owner's records were read for this draft. Times are Central time on 2026-12-10.

| Owner (signers) | Where | Head | Last fetched | On `main` |
|---|---|---|---|---|
| Join-caller thread (reviewers C and D) | pull request 31 | bea314b3a | 21:01 | no |
| Reader thread (reviewers C and D) | pull request 46 | 33ca19cd0 | 21:01 | no |
| G3 thread (reviewers A and B) | pull request 23 | f9492207b | 21:01 | no |
| G3 thread, landing branch | `claude/land-g3-main-1210` | 2d709726d | 21:01 | no |
| Steps 6-8 thread (reviewers A and B; C and D for read length) | pull request 48 | ae2306a69 | 21:01 | no |
| Battery-owed thread | pull request 66 | 4e11567cd | 21:01 | no |
| G5 build session | pull request 25 | 59fdf84de | 21:01 | no |
| G2 and steps 6-8 thread | pull request 19 | 5fa64d47e | 21:01 | no |
| G6 thread | pull request 24 | 83392dc3a | 21:01 | no |
| R2 thread | pull request 55 | 815445e0e | 21:01 | no |
| G9 re-cut (reviewers C and D) | `claude/g9-recut-1205` | 20a6612ae | 21:01 | no |
| Plan, policies, README, pre-registrations | `origin/main` | 6380fd807 | 21:01 | yes |

A finished document is not a settled engine. Of the 46 rows, 23 are FIXED or DECIDED. 12 are OPEN and close only when
their owners run the named reads. 7 are OWED. 4 are Luan's, and section 5 lists those with the decisions that belong
to no single row. No further debate round in this thread can close any of the 23 rows that are OPEN, OWED or Luan's.

What "engine done" means is recorded, and it is not this document's to set. The G9 campaign draft on `main` quotes the
owner's standing order as counting the engine done at "all rows + G9 on origin/main". It records the owner's answer of
2026-10-29, verbatim: "a NOT MET or INCONCLUSIVE G9 does not count towards Engine done, you should start a research and
debate loop right using /webgrab right away if you run into any novel problems." The draft's reading is that engine
done "needs a G9 **MET** disposition of record on origin/main". That draft "stays pre-freeze", and G9 is on hold
(row P18).

## 1. The finding to lead with: this thread read no counted result for never-forget across problems

Three round-1 reviewers reached this separately, and d2.1 led with it in a stronger form: that no mechanism for it
was decided. That form is withdrawn (section 8). Guards for it are signed on branches, and they are listed below.
What this thread has not read is a counted result that measures any of them.

**Decided, inside one problem only.** Reviewer A's signed sentence for the filtered-birth row ends "with no admitted
neuron narrowing another pair" (full text in section 3.2). That count is zero by construction: "Harm is impossible by
construction under FILTERED: a nonzero count is an instrument fault, not a finding" (filter design, r3 fold 4).
Reviewer B's signed wording: "the row shows the filter costs no solves, not that it adds any."

**Fixed as criteria.** The plan's reds fail the engine when "an earlier solved problem regresses past its
bound" (G-R9 (v)), when "a mask that unsolves the problem is accepted" (G-R6), and when "the old mapping regresses
past its bound" (G-R3). The lake never drops a record (P4b). The README's steps 4 to 6 measure forgetting on the brain
as built. This thread read no run record for these reds.

**Signed as guards on branches. Each is a refusal at a commit. This thread read no counted result for any of them.**

- A taught trial (G3 thread, pull request 23; Z13). For "a problem posed with held problems", amendment (i) of the G3
  pre-registration ends a run "when two trials IN A ROW are refused at the commit for retention", and it counts "an
  attempt alone whose teaching lost a held item". It is "Signed in form by reviewers A and B". How this sits with the
  filter's scoped guard (item 1 below) is not reconciled (section 7, item 2).
- A join (join-caller thread, pull request 31). The decided design, r3: "The join is applied first on a copy inside
  the sleep transaction and commits only if the solved predicate and the retention bound on earlier problems hold."
  As built there the check "is per join, before and after", and "Nothing is compared against a score taken at save"
  (the join thread's checks of 2026-12-11; Y4).
  That branch's census limits what the check can show today (Y29): "a join or leave row's held read judges nothing
  about the wiring today and may not be cited as no-harm evidence; a lost held item still holds the join or leave."
- An install (G3 thread, pull request 23). Its design asks that "every other posed actor's held_out.v1 record is
  byte-equal on the staged copy". It is built, and its door refuses the live home (row P13d). The one time this guard
  fired at the dev gate, the record reads: "The refusal measured the copy, not the install."

**Not decided, across problems.**

1. Admission of a new unit. "the scoped door read is the guard; the unscoped bound must not gate (it refused every
   birth, silent ones included; 184f75957)" (filter design, r2). The door therefore judges a birth on its own problem.
   The cross-problem row is owed "before any live use": "the breadth-vs-held-silence row (several solved actors whose
   held texts overlap P's) and a second fixture" (reviewer A, 12-10).
2. Teaching a reader on shared lines. The one signed sentence about it says the bounded-replay reader "is not a
   never-forget mechanism on shared output lines" (section 4, K1).
3. Re-pointing at a join. Under the lane ruling of 2026-10-29 a join re-points entries of the existing pool: "each
   such entry is retargeted to pre = N with probability 2/(N+1)". The join thread measured what that does to a reader
   that is not retrained, and its reviewers C and D signed the reads on 2026-12-11 (pull request 31, not on `main`):
   "HARM in all four cells" with the reader frozen, and a recovery only when the reader is refitted on its whole
   training set (row P20b). Their ruling: "Retired permanently: the coin with a frozen readout, and the coin with a
   refit on fewer rows than features." On the live path re-pointing is off, and the live join "REFUSES coin=True
   unless refit_coverage is 1.0 (no live full-coverage refit exists, so the live caller passes neither)". A join
   without re-pointing "has NO connection 2 at all", and the reviewers recommend "no live join until the NOCOIN
   contrast reads" (Z50). As built, "no live caller is wired (joins are off)" (Y4), and the decision of 2026-12-05
   reads: "The join stays unwired on the live path until a contrast exists."
   A leave is a mask, and "No path reverses a leave yet" (r5). (Rows P6b, P6c, P6d, P6f and P20b.)
4. The guards for first live use. "Fork first-live-use guards: retention read over every solved actor", an
   "out-of-trial deposit guard", and a third row: "Nominal owner G3, not started" (census of 12-06, item 3, as
   printed that day).
5. Earlier readers on a grown pool. In the join's transaction the readout is read "with a zero weight for the new
   unit, by name". Elsewhere, the design says, "refused until rebuilt" stands, a rule it takes from the G9 re-cut.
   The decision of 2026-12-05 at 11:33Z makes the rest its own row: "A widening law for the rank-coded learner is
   its own row (G9's widening needs it); it is not this contrast." As built on the join branch then, "no
   readout-widening rule was chosen or coded" (Y21).
6. Copy-form transport. The join design names it as a blocker: "copy-form transport (`transported_encoder`)
   overwriting a joined row" (rows P6b and P8b).
7. Return weights in a composed problem. The G10 composition design answers its owed retention line for composite
   rows and says: "It does NOT answer it for bare-label rows, where that owed line stands."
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
| P11 | The return path, as a part | P4d. Plan row G5: readout neurons project back "through a declared port (FR-012) with plastic synapses, never into the action gate". Read on `main`: a class `GrownReturnPort`, "Plastic afferents on ACTUAL born targets; the frozen input/out tables remain distinct." (Z39). Read on the steps 6-8 thread's branch (pull request 48; Z38): reviewers A and B decided the port's rule at an episode boundary on 2026-12-06, option H, "carry across TAUGHT episodes by design; every JUDGED read starts from a reset port on a rollback copy", and it is "built e214622a on PR 48". The census of 12-06 lists the plan's return-path build as work that "Needs G3's feed (a solved posed population) and the D10 Path X/Y ruling" (item 7). Whether the posed path's port is the plan's connection 6 is not reconciled (section 7, item 8). |
| P12 | Pause at the budget | P4d: "at the limit the brain reports UNSOLVED, stops growing, and keeps the problem OPEN to retry after sleep or new teaching". |
| P13a | After a solve, sleep prunes and saves | P4d: "a prune removes a unit from the active network, never its lake record"; "the solve requests sleep from the daemon's one scheduler". Plan row G6 (d). |
| P13b | The three sleep capabilities retired on 2026-10-13 are not incumbents for G6's reads | Plan row G6 (a), dated 2026-10-28 "(owner #1039)": "the three capabilities retired on 2026-10-13 (automatic replay/deposit, Benna-Fusi rest/rebind, automatic `attractor.sleep` learning) are not incumbents to measure here". The plan line fixes only that. |
| P14a | Organizing unit: grown columns on an anatomical map | P4d, "owner decision C". Plan row G7. |
| P14e | An unlabeled grown neuron is refused | P4d's provenance check: "an unlabeled unit is refused". Red G-R7. |
| P15 | "Raw-frame input (CI-IN)" | README, "The deciding path", step 2: "A fixed 700-channel frame source on a dedicated brain, an owner-ruled change that also versions the lake's percept encoding." The ruling's own record was not read by this thread (section 7). |
| P18 | Order of experiments | README, "The deciding path", steps 1 to 8, ending "The full-engine test (G9), last". The order is what is FIXED. Two pauses are status, each with its source. Step 3: "PAUSED 2026-12-02 (owner, verbatim: \"Pause step 3 and go to step 4\")" (tasks.md, T129). G9: "G9 does not freeze and spends no confirmatory seed until the new readout-encoding row (\"Redesign how posed problems read the reservoir\") decides" (G9 re-cut, R1.21, "reviewers C and D, reversible"; branch `claude/g9-recut-1205`, not on `main`). |
| P19 | The engine's own gates | P4d, "Gate specification": an engine-works red, a reservoir rebuild check, a provenance check, and the drawn connections as manifest ports. "Count each before promoting". |
| P20a | Retention is a pass-or-fail criterion | Reds G-R9 (v), G-R6 and G-R3, quoted in section 1. |

### 3.2 DECIDED (6), each in its record's own words

| Row | Part | The record |
|---|---|---|
| P4 | Unit source: the default draw, on one fixture | Reviewer A, 2026-12-09: "On 24 fresh seeds of one fixture (i.S1C0, cold-key teaching, no nights in the teach phase, dev brain seed 0), growing new neurons from random-feedback births with a random pick let the brain's own reader learn and hold the problem on 23 of 24 seeds, against 0 of 24 for today's per-text witness target (exact one-sided McNemar p = 1.2e-7). Not shown: that these births beat a single random birth (SHAM, report-only, also 23/24); any other fixture or scale; live use." Consequence, same file: the per-text target "loses the P2 comparison and retires as the default draw". Not on `main`. |
| P5a | Guard inside one problem: the pair filter, on one fixture | Reviewer A, 2026-12-10: "On 24 fresh seeds of one fixture (i.S1C0, cold-key teaching, no nights in the teach phase), growing new neurons from random-feedback births, keeping only a birth that separates the stuck pair without narrowing any other pair, let the brain's own reader learn and hold the problem on 24 of 24 seeds, with no admitted neuron narrowing another pair. Growth was refused at 3 of 27 offers and those seeds solved at a later draw. Not shown: that the filter adds solves over unfiltered random births (SHAM, report-only, also 24/24); any other fixture or scale; live use." Reviewer B: "On this fixture and platform key, filtered births keep the learned solve on 24 of 24 seeds; SHAM (report-only) also reads 24 of 24, so the row shows the filter costs no solves, not that it adds any." Not on `main`. |
| P6b | When a fed unit joins, that it can leave, and that joins are held back | All on the join branch (pull request 31), not on `main`. Join design r3, "DECIDED (reviewers C and D, two rounds, each argued the other's side)", a "Reviewer-level decision under Luan's standing debate rule of 2026-12-05 08:39Z (reported to Luan after)": "A fed unit joins at the first sleep review that keeps it." And: "Leaving exists. An append-only \"leave\" row applies a reversible mask." Its fifth round adds: "No path reverses a leave yet". The same reviewers' decision of 2026-12-05 at 11:33Z (Y21): "The join stays unwired on the live path until a contrast exists. The timing rule stands (join at the first sleep review that keeps the unit). The first live join is Luan's own yes." Their ruling of 2026-12-11 on re-pointing is in row P20b. The r3 design names a blocker that is not its own to clear: "copy-form transport (`transported_encoder`) overwriting a joined row" (row P8b). |
| P6d | Pool size: the reservoir may grow past 256 units when fed units join it | Two owner records, in date order. (1) The G3 pre-registration on `main`, "DATED ADDENDUM 2026-10-29 (owner growth target for the N > 256 arm; pre-data; no G3 data read)" (Y2). Its "Owner answer, verbatim", which it says was "relayed by the launcher from the owner's chat", is: "Grow steadily to build new neurons to eventually gain cognition and consciousness". It gives "the launcher's binding reading": "The target is STEADY growth with NO CEILING. Reservoir growth is not capped at any N." (2) Luan, 2026-12-10 21:03Z, in the project chat, relayed to this thread by the coordinator: "The reservoir may grow past its current 256 units when new neurons join it". The plan row on `main` still says the arm waits for the owner "to ratify a growth target inside the reservoir", and the policy table still says "growth INTO the reservoir awaits an owner-ratified target". The battery-owed thread corrects both on pull request 66 (Z26, Z27; not on `main`), and its plan note adds: "The determinism red applies at EVERY tested N (C15)." Its list of what is still owed: "the fed-unit-joins-the-reservoir build; the second hard N = 256 in reservoir/recurrent_pool.py _encoder_shaped (addendum's last line), if not yet removed; and the determinism red at each measured N (257, 512)". Neither owner sentence states three things, which are listed here and not asked: a scratch-only or a live scope; units born inside the reservoir without a join; how a joined unit is wired (row P6f). One hold sits beside the addendum (section 5, item 7; section 7, item 6). |
| P7b | Which pool, and its form | Luan, 2026-12-05 01:19Z, in the project chat, answering the coordinator's question whether the every-tick reservoir is the reservoir: "I approve all as recommended". The ruling note's reading of what that settles: "THE reservoir is `Brain.reservoir`, the pool `make_reservoir(seed)` builds and the default tick drives (since D14)." Luan, 2026-12-05 04:56Z: "I approve all 3 as recommended". The record's reading of that, which is the coordinator's and not Luan's words: posed problems "run on a per-episode `copy.deepcopy(brain.reservoir)` with the live pool and the lake unchanged". Form, plan row G1: "selection record 0bd1de7: winner g1 LSM {k 8, w 0.25, lambda 0.9, g 4, T_in 1}". |
| P14f | T3: the form of the distance kernel | G4 record on `main`, "RECORD 2026-10-07 -- T3 campaign (P2): planted stage holds, H01 reads RED-exp, K = mixture" (Z28): "**T3 reads RED-exp (K = mixture, upgraded from the exponential, a = +1).**" And: "Under the owner's item 7 the literal clause reads RED-exp: the Gaussian is deleted as the attachment rule's kernel FORM, the mixture is adopted, the owner is told (Q2)." What it leaves gated: "Part B, B2 and C stay gated by A13 (T3 READ, K != none: met)." |

Rows P4 and P5a were read on the G3 thread's landing branch (section 0's table).

### 3.3 OPEN (12): the owner's read, and the outcome readings already written

| Row | Part | Owner | Candidates | The read, and where it stands | What its outcomes mean, quoted |
|---|---|---|---|---|---|
| P3b | Repeat rule inside the loop | G3 thread | "the literal loop (grow after every unsolved attempt, the owner's rule) and a certificate-gated loop (grow only while the certificate still fires on the augmented code, otherwise attempt again)" | G3's loop arms, "each against the presized and random arms at matched final size" (plan row G3; pre-registration 2.6, frozen on `main` by commit 1d99ff461). This thread read no run record for them. A dependency logged on the G3 thread's branch on 2026-12-05 (reviewers C and D; Z14): the eligibility screen "must be RERUN under whichever reader is adopted before any grown-arm contrast is read, or growth may be credited for the reader's gain". | Plan: "a literal-loop gain that the presized twin matches is L2's null again, not a growth gain." Red G-R3: "the loop reports solved on a constructed unsolvable problem or does not pause at its budget". For a null, K2 quotes two reading rules signed since. |
| P6c | Join form: joined, or kept feed-only | Join-caller thread, reviewers C and D (pull request 31) | Arms "FEED, JOIN, JOIN-RAND, and **JOIN-PERM**" (contrast text r2; Y20). Two more by a signed amendment of 2026-12-11 (Y28): JOIN-NOCOIN, a join that re-points nothing, and FEED-KEPT, which the reviewers call "instrument-only". | Frozen on 2026-12-05 (Y18) and on hold. Its deciding block is unspent. The decision of 11:33Z that day (Y21) takes the comparison off one-turn problems, "JOIN vs FEED is NOT run there", and splits it into a pool-level rung and a posed rung. Of the pool-level rung the decision says "it cannot by itself license the live join as a benefit". That rung has run (Y25, Y26). Its reads are on the pool's memory capacity, and each is labelled NO-HARM on both streams: "**32 joins cost less than 10% of capacity on two synthetic streams.**" (43 seeds), and at 320 joins the born units lose "less than 10% of capacity on two synthetic streams, on the five-gain mean and at gain 1.0" (165 seeds), where "A real loss of up to 0.026 at gain 1.0, about 8% of that gain's capacity, is not excluded." Both records say that no outcome "licenses the live join, which stays Luan's own yes". What re-pointing costs "an already-fitted readout" is a different read (row P20b). For the posed rung the join thread confirmed on 2026-12-11: "Rung 5b (the posed rung): nothing built or pinned." The reason nothing can be read on the frozen comparison today, in its reviewers' words: "no grown population" (Z50). | Contrast r2: "A null writes a NULL-RECORD with scale axis **m = joined units** and owes ONE 10x retest on that axis before any deletion proposal". On one-turn problems: "No NULL-RECORD is written, and a one-turn null never counts toward dropping the join." For re-pointing as one part: "Whether it earns its place is the NOCOIN contrast's question" (Z50). |
| P6e | Feed charge (connection 2) | G3 thread | "fed; the same neurons read directly by the readout (no reservoir); a feed from norm-matched random units" | Plan row G3's feed arms. This thread read no run record for them. | Red G-R3: "the fed arm (connection 2) does not beat the same neurons read directly and a norm-matched random feed". |
| P7c | What carried state or recurrence changes | Section 4, K3 | Section 4, K3 | Section 4, K3 | Section 4, K3 |
| P8b | Transport form and charge | G9 campaign | Copied values, or driving activity: "both forms as arms" | G9's arm: "the transport neutered (a norm-matched random matrix for the copy form; the brain's drive time-shuffled for the activity form)". G9 is on hold (P18). A blocker named in the join design's r3 (pull request 31): "copy-form transport (`transported_encoder`) overwriting a joined row". | "P2 keeps one transport form." Transport "lapses only on its own measured failure, the whole engine failing G-R9 (i) or G-R9 (ii)'s transport neuter changing nothing" (P4d). |
| P9c | Tuning port (connection 5) | Plan row G5. Its build session's branch is pull request 25. The census of 12-06 prints "G5 thread finished" beside the return-path and Part C designs (item 7). | None named | "a neuter-A/B on that port shows the brain's tuning charges the readout (P3)" (plan row G5). G5's pre-registration on `main` keeps an owner question open: "Who tunes the readout neurons (connection 5)?" Today "the signal is the teacher's external reward d", and "Until the owner answers, Part D's claim is limited". This thread read no later answer. As read on pull request 25: amendment AMD-5 of 2026-12-05 "holds the D1 confirmatory block and pauses dev runs" (Z24), and under AMD-1 "A D1 result read under AMD-1 holds only until growth into the pool (T117a) lands on main." (Z23). | Red G-R5: "neutering the brain's tuning port leaves the readout unchanged". P4d: "A connection that charges nothing is reverted, reported, and stays build work (P0)". |
| P9d | Which tuning rule | Plan row G5 (see P9c) | Each "an arm against `OnlineReadout` (delta)": a trace-delta challenger; STDP with L1b's controls; predictive coding "by ADOPTING `readout/predictive_coding.py` (P2)"; topographical clustering by adopting `reasoning/spiking_som.py` | Plan row G5's arms. This thread read no run record for them. The D1 confirmatory block is held (row P9c). | Red G-R5: "the challenger loses to the delta readout, or its gain survives a shuffled teaching signal or neutered coupling". P4d: "one tuning rule per readout job". |
| P11c | Return path charge (connection 6) | Plan row G5 (see P9c); G9 campaign | None named | "neuter the return path, and the brain's own next answer and next attempt must change, measured against a time-shuffled return" (plan row G5). This thread read no run record for it. What was read about the port itself is in row P11. | Red G-R5: "neutering the return path leaves the brain's own next answer and attempt unchanged against its time-shuffled twin". |
| P13c | Pruners, mask search, sleep trigger, longer sleep | G6 thread (pull request 24) | Plan row G6, (a) to (e) | Row G6's arms, "after R2/R3". The R2 sleep replay test "blocks G6's deciding read, so blocks G9" (census of 12-06, item 1). Read since: on the R2 thread's branch (pull request 55) task T103 is ticked, "T103 MET, cloud platform (P1-P3, 24 seeds)", and it is "not a live-brain claim" (Z30). On the G6 thread's branch a note of 2026-12-06 says "G6 part (b) has no deciding run (no solved posed population exists)" (Z32). | Red G-R6, for example "a mask that unsolves the problem is accepted" and "extended sleep gives no registered held-out capability gain over equal-compute replay/plasticity controls". |
| P14b | T1: a column batch against single neurons, a presized network and random attachment | Section 4, K2 | Section 4, K2 | Section 4, K2 | Section 4, K2 |
| P14c | T2, and T4's wiring half | G4 thread | The H01 prior against shuffled positions; rule-grown wiring against random attachment | Plan row G4. Read in part (pack part D of `EXCERPTS-join-picking-1210.md`). A closing record of 2026-12-05: "G4 Part B ends REFUSED", read there as "REFUSED. This is a blind instrument, not a null (P8 item 4). Nothing is said about H01's wiring." A dated line of the same day, "decided by reviewers A and B over two rounds, both signed": "the positive control is REFUSED (insensitive instrument) at this design", and "T2 stays NOT RUN". The Part D design, second round: W1 "passes NO partner sets, so the shared-partner term is OFF (beta inert) until Part B2's record". T3 has run (row P14f). | Red G-R4, for example T2: "growth with the H01 prior does not beat the same prior with positions shuffled (the H01 prior is then reverted and the map part of C deleted, the owner told; POLICIES P4d)". |
| P14d | T4's task-score half | G9 campaign | Rule-grown wiring, imposed columns, random attachment | G9. On hold (P18). | Red G-R9 (vii): "rule-grown wiring scores below imposed columns (a decision-C red, under POLICIES P4d's null rule)". |

### 3.4 OWED (7): no record names the read, or none says what its outcomes mean

| Row | Part | What is owed | By whom |
|---|---|---|---|
| P5b | Guard across problems | "Still owed before any live use: the breadth-vs-held-silence row (several solved actors whose held texts overlap P's) and a second fixture." The fixture is described where the row was first owed: "it needs a report-only fixture where several solved actors' held texts overlap P's". No record this thread read says what that row's outcomes mean. | G3 thread, reviewers A and B. "First live use is Luan's." |
| P9b | Reader rule when label sets share lines (K1) | A sized read on fresh seeds. The block that is running is a dev read, and "Dev reads choose; any claim needs a sized part B on fresh seeds". This thread read no record that names the sized read (K1). | Reader thread, reviewers C and D. |
| P9e | One reader and one growth form (P2) | Two reader lines exist on branches: the reader thread's event-code reader E.S1, and the posed path's rule `label_margin_v1`. This thread read no record of how they combine or which survives. Three growth forms answer one finding: a reader widened by joined units, grown units inside the readout, and G10's rung C. The growth draft lists "O1: mechanism choice with G3 and G10 rung C (coordinator)." No A/B is written in what this thread read. | The coordinator, who parked it on 2026-12-11 "until the filtered-births guard row and the T4 reader settle" (relay N3). |
| P11b | Who answers when no problem is named (K4) | No record this thread read designs the choice among posed readers for an input that names no problem. | "PARKED by the coordinator until a G5 return-path owner is started" (relay N3, 2026-12-11). |
| P16 | Cost per unit and per answer at scale (K5) | Plan row G11: "Not yet pre-registered." Its red is written: "the instrument must flag a planted dense path and a planted size-refusing restore." | "PARKED by the coordinator; your design carries it as a row with no build" (relay N3, 2026-12-11). |
| P17 | Recursive self-improvement | Plan row G10 adopts the G10 thread's record and ends "Not yet pre-registered." The row names three files on that thread's branch (draft pull request 28). This thread read the third, the index of signed rulings, and the composition design (section 1, item 7), and it quotes one line of the generator contract (K2). It did not read the amendment draft or the campaign, "`g10-prereg-DRAFT.md` (r22, not frozen): the campaign". | G10 thread and its reviewers. |
| P20c | The mechanism that keeps answers across problems | A counted result. Guards are signed on branches, and this thread read no counted result for any of them (section 1). | G3 thread (section 1, items 1 and 4), reader thread (item 2), join-caller thread (items 3 and 5), G6 thread (item 8). Luan's decision 2 bears on all of them (row P20b). |

### 3.5 LUAN (4)

| Row | Part | The decision | Record |
|---|---|---|---|
| P6f | The wiring rule, for the first slice and for a join | "Does decision C have to hold in the first slice?" (review decision 7, not answered). The review adds: "Using plain units first would be a waiver for the slice only". The slice it means is the review's step 4, "a two-connection slice", which this design does not carry as a row. The question stands for whichever slice is built first. A second question is new and unsigned (the connection-picking note, question S): does decision C's wiring rule apply to connections inside the reservoir? | The G7 record says of the feed (pack block D1): "The reservoir needs no position; the label travels with the neuron, so a fed population is attributable per column batch and per label." The draw as built follows a lane ruling of 2026-10-29, the lane integrator's, "ACCEPTED by the launcher (D-86, 2026-10-29 ~19:55), with one condition". It is not a ruling by Luan. Join design r6, a gap named by reviewer C: "`KernelLsmPool.draw_join` draws a uniform random row with a sign and no layer", "The join design as built and decided does not meet that owner decision", "The draw is not changed here: changing it needs its own debated design", and "The coordinator reports the gap to Luan." r7 counts that gap among "Two owner-level items" that "stand between the decided design and a live join", and r8 keeps it: "Item 2 (the layer-blind draw against P4d's wiring rules) stands." (pull request 31; Y3). Background that decides nothing: `join-connection-picking-research-1210.md`. |
| P10 | Correction rule | "When a teacher corrects an answer, does the correction change that one item or the rule?" (review decision 6). The options exist now. As relayed by the coordinator on 2026-12-11 (note N4; this thread read no signed file for them), they are "AGREED by C+D": A, item only; B, rule; "C (recommended). Item now, rule by evidence."; and D, "The teacher's scope mark: a later hint into C only." The review's decision 6 carries them in full. The same note says Luan "answers decision 6 with decision 2". | Signed, block 50050: "Fa cannot accept a correction." And: "Any future replay design or adoption text must say how a deliberate re-teach of the same item replaces the stored one." Plan row G0 (a) landed a correction path for chat only. |
| P13d | Sleep install of a certified answer | "the brain may install what its certificate proves, labelled \"not learned\", or keep only learned solutions" | The design (G3 thread, pull request 23; Z16 to Z18): "B records this as the losing option. It goes to Luan framed as a choice, never built without both reviewers and Luan's yes." It has since been built. Section 11 is headed "Build (PR 23; reds 0514d70f in their own commit first; Luan's yes to the build 21:46Z)". The solve it writes carries its own label, "**SOLVED-INSTALLED**, kept apart from SOLVED-LEARNED and from growth". As built: "The door refuses a consolidate row on the live home and outside this method (CONSOLIDATE_ONE_TRANSACTION)". And "the sleep caller that runs `consolidate_posed` at a night" is listed under "Not built here". Its dev gate, as read: at the second attempt "Nothing was installed", and "The refusal measured the copy, not the install." Section 15 is headed "answered before attempt 3 is read", and this thread read no record of attempt 3. Reviewer B, 12-08: "the install's first live use is Luan's". |
| P20b | May a saved answer be disturbed by what comes later | "(a) saved answers are protected, and feeding, sleep plasticity and pruning are barred from the units those answers read; (b) nothing is barred, and old answers are re-checked and repaired after each sleep; (c) measure the damage first." | Review of 12-10, decision 2. Put to Luan again on 12-10 with two readings of option (a) (the connection-picking note, sections 5.3 and 10). One kind of disturbance has been measured since, on the join branch (pull request 31; reviewers C and D, 2026-12-11): re-pointing at a join. With the reader left frozen the read is "HARM in all four cells" (Z1). A refit of the reader on its whole training set "RECOVERS (NO-HARM in all four cells)" (Z40), and with half that set or less "a refit holds no more than leaving the readout frozen" (Z45). The ruling (Z50): "Retired permanently: the coin with a frozen readout, and the coin with a refit on fewer rows than features. The live path allows the coin only with a full-coverage refit." Full coverage "cannot be met live while sleep replay keeps no percept records in the lake". What is left to Luan, in the dose read's words: "Under decision 2, a retention cost of re-pointing is Luan's trade." Not measured, by the same records: grown joiners, and what re-pointing buys. |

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

**Dev rows, in the thread's words, not signed as a mechanism.** A third task with two new labels on the same lines:
"E.S1, F1L and F1E never learn it in 60 epochs (accuracy 0.0 on 20 of 20 seeds) and keep A and B"; "F2 learns it on 20
of 20 seeds and then answers C/D everywhere, so A and B fall to 0.0". The thread labels its explanation "not a tested
mechanism". Its stop rule then fired: "this reader family on shared pool lines cannot both keep and learn on this
fixture, and the row goes to the growth mechanism as a structural row."

**The read that is running.** The growth row g1, block 50090-50109 (20 seeds, dev, exposed). Judged pairings: E.S1 +
growth and F2 + growth. "A pairing passes only if it passes every bar on both (a) and (b), never on either one alone".
As read in the block 50070 result on pull request 46: "Growth block 50090-50109 is 1,104 of 1,240 done on Luan's
machine, queued behind the G3 guard row."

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

**Why the row is OWED and not OPEN.** The draft's item 6 says "Dev reads choose; any claim needs a sized part B on
fresh seeds". The block above is a dev read. This thread read no record that names the sized read, so no named read
closes the row yet (round 2, finding I9).

**Owed, and not this thread's to write.** Which live path needs one reader to hold several label sets. On the posed
path a reader belongs to one posed actor (the install design writes "Only that reader's neuron weights"), and the
three-task cell is a dev fixture. The answer decides whether K1 blocks the engine or one fixture. Owner: the reader
thread or the coordinator.

**One idea passed on, and taken up.** Two round-1 reviewers, working apart, noted that accuracy below chance does not
tell overwritten weights from old labels being out-voted at the read, and that a read restricted to the old labels'
neurons would. This thread passed it to the reader thread in `note-reader-thread-restricted-read-1210.md`, unsigned.
The reader thread wrote it as its own dated line d0-6, a read that is "report-only, adopts nothing, changes no count
or bar of block 50070". Its folds record that "C and D both said yes". As read on pull request 46 it is built, with
"nothing run on spent seeds yet" (Z20).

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

**Not shown by the counted rows.** Growth against any network that held its final units from the first presentation;
any second fixture; live use. (Reviewer A's two "Not shown" clauses; ledger rows I3 and C-e4.)

**Two reading rules signed since, on the G3 thread's branch (pull request 23).** A null "in an arm that ADMITTED units
reads **INCONCLUSIVE AS TO CAUSE**" (addendum (g), reviewer B, 2026-12-05; Z12). And "units admitted beyond k* are
reported beside every growth result" (a design input of 2026-12-06 whose finding reviewers A and B signed; Z15).

**The read, and the reds that judge it (plan, Part F).** T1's arms in row G3, "a column-sized batch vs single neurons
grown next to the worst readouts vs a presized network of the final size vs random attachment, at the same neuron
budget", and row G9's arm "growth OFF at the engine's final size". This thread read no run record for either.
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
   "Re-open after the reservoir / encoder input-widening row, with a new version." Its own prior: "a null is expected;
   it is recorded with its scale and owes one 10x re-test before any deletion."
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
   between epochs on ac1d is owed before any claim about the carry form."
4. The G9 campaign's arms, on hold (row P18).
5. The join comparison (row P6c). Its posed rung would read the three-turn problems. The join thread confirmed on
   2026-12-11: "Rung 5b (the posed rung): nothing built or pinned."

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
  on pull request 23, dated line of 2026-12-05; Z11).
- The return port: "`GrownReturnPort.pending` is never pruned", "so cost per event and saved port state both grow with
  history". Its gate is owed with an expiry: "before the first long or counted posed teaching run, or 2026-12-31,
  whichever is first." (pull request 48; Z38).

Row G11 is the instrument for all of this. It is not pre-registered, and the coordinator parked it (row P16). Nothing
is added here.

## 5. What is Luan's

Nothing in this design assumes an answer to any of these.

1. **A tie with a presized network (review decision 1).** "If a presized twin ties the growing engine on learning,
   retention and cost, what happens to growth?" The reds are written (K2). What Luan does with a tie is not. The
   review recommended deciding when the result is in. A round-1 reviewer argued the reading should be fixed before the
   data. Both are Luan's options. One part is already answered, by the owner on 2026-10-29: a G9 that reads NOT MET or
   INCONCLUSIVE "does not count towards Engine done" (section 0). Which G9 leg carries the presized twin is in the
   campaign's own draft and re-cut, which this thread did not read for that. What a tie means for growth as a part is
   still open.
2. **May a saved answer be disturbed by what comes later (decision 2).** Row P20b. Section 1 shows what depends on it.
   One kind of disturbance has a measured cost since d2.1, re-pointing at a join, and the record that measured it
   says: "Under decision 2, a retention cost of re-pointing is Luan's trade." (Z1).
3. **Must decision C's wiring hold in the first slice (decision 7), and does it apply inside the reservoir (question S
   of the connection-picking note, new and unsigned).** Row P6f. The join design's r7 lists the layer-blind draw among
   the "owner-level items" before a live join, and r8 keeps it.
4. **Does a correction change one item or the rule (decision 6).** Row P10. The reviewers' four options and their
   recommendation are in the review now, as relayed. The coordinator's note says Luan "answers decision 6 with
   decision 2". The plan change Luan approved for row G5 waits on it.
5. **May the brain install an answer its certificate proves, labelled "not learned".** Row P13d. The install is built
   on a branch with "Luan's yes to the build", and as built its door refuses the live home. Its first live use is the
   part that is open.
6. **First live use.** Of filtered births: "First live use is Luan's." Of the install: "the install's first live use is
   Luan's". Of a join: "The first live join is Luan's own yes." Two lines on the join branch say what Luan would be
   asked, and they are given here in date order. The owed log: "the first-live-join ask to Luan must say in plain
   words: joins go live WITHOUT the coin until read (b) (the NOCOIN arm) says otherwise, so a joined unit gets only
   its feed's place and its own drawn row (its k inputs), and no existing unit's entry is re-pointed at it: no born
   unit hears it" (Z46). The later ruling: "Recommendation to Luan: (a) no live join until the NOCOIN contrast reads."
   (Z50).
7. **The sign rule past 1,024 units.** "Live joins hold at JOIN_GROWTH_LIMIT = 1,024 (a dated safety hold, never a
   capacity bound) until a ruling: change the sign forcing under 8:1, or accept it on a measured read of mean weight
   vs N that shows no harm." (Z46). The record does not say whose ruling it is, and this thread does not say either.
8. **Whether the re-pointing code is deleted.** The reviewers' line for Luan: "The coin=True code stays only as a dev
   arm; deleting it is your call." (Z50).

Decisions 3 and 4 of the review were answered by Luan on 12-10 and are in the plan (rows G9 and G10). Decision 5 is
closed. The G3 pre-registration on `main` had recorded the owner's answer on 2026-10-29 (row P6d), this thread had not
read it when it asked, and Luan answered again on 12-10 in agreement. The coordinator's note of 2026-12-11: "Decision
5 is answered and comes off Luan's list." The lines in the plan and the policy table that still print the older
sentences are corrected by the battery-owed thread on pull request 66. This thread adds no plan note of its own.

**This list is not a census of what the rows keep open for the owner.** It holds the review's decisions and the
first-live-use lines. The rows' own pre-registrations on `main` hold more. They are dated October, and this thread did
not check which of them a later record answers. G3's has a section "3. Open questions for the owner" (O1 to O9, one of
them marked "RESOLVED in debate"). G2's question list ends four of its five rows "open for the owner". G5's batches
"Q1-Q7 for one owner brief", among them "Who tunes the readout neurons (connection 5)?" (row P9c). G6's says "Owner
question Q6 (board #94) is OPEN." Row P6d shows why this matters: an answer of 10-29 sat in one of those files while
the plan's row still said the arm was waiting.

Not Luan's: the A/B that leaves one growth form and one reader (row P9e), the cost row (P16) and the unnamed-input row
(P11b). The coordinator parked all three on 2026-12-11 (section 3.4).

## 6. What closes the open rows

No change to the README's deciding path, and no new order. The reads below are the ones the rows name, grouped by who
runs them. Each status is what this thread read at the place named in section 0's table. It is not a statement that
nothing else exists there.

| Who | Reads | Where each stands, as read |
|---|---|---|
| Reader thread (pull request 46) | Growth block g1; the restricted old-label read (K1) | "Growth block 50090-50109 is 1,104 of 1,240 done on Luan's machine, queued behind the G3 guard row." The restricted read is built, with "nothing run on spent seeds yet". |
| G3 thread (pull request 23 and its landing branch) | The breadth-against-held-silence row and a second fixture (P5b); the loop arms (P3b); T1's arms (P14b); the feed arms (P6e); the first-live-use guards (section 1, item 4); the install's dev gate (P13d) | The first two are "Still owed before any live use". No run record was read for the arms. The census of 12-06 printed the guards as "not started". The install's second dev-gate attempt is "a stopped attempt with nothing read", and no record of a third was read. |
| Join-caller thread (pull request 31) | Joined against kept feed-only, with the arm that re-points nothing (P6c); the sign rule past 1,024 units (section 5, item 7) | Frozen on 2026-12-05 and on hold. The deciding block is unspent, and the reason given is "no grown population". The sign rule is "still unruled". |
| Steps 6-8 thread (pull request 48) | Carried against reset on a per-episode fork; read length by reset (K3) | "DECISION RESET", for an ungrown pool. Read length: the one-turn carried cells are "CANDIDATE HARM, NOT RECURRENT", signed 2026-12-07, and "A look at what K carries between epochs on ac1d is owed". |
| Whoever holds T129 | The step 3 re-cut (K3) | Paused by Luan until input widening |
| Plan row G5; its build session is pull request 25 | Tuning port, rule arms, return path (P9c, P9d, P11c) | Amendment AMD-5 of 2026-12-05 "holds the D1 confirmatory block and pauses dev runs" |
| G4 thread | T2 and T4's wiring half (P14c) | "T2 stays NOT RUN"; Part B "ends REFUSED"; T3 has run (P14f) |
| G6 thread (pull request 24) | Sleep reads (P13c) | "G6 part (b) has no deciding run (no solved posed population exists)" (note of 2026-12-06) |
| G9 campaign | Engine arms (P8b, P14d, K2, K3) | On hold behind the reader row (P18). Its pilots run with joins off (section 7, item 7) |
| Parked by the coordinator | Row G11's pre-registration (P16); the one-growth-form A/B (P9e); who answers an unnamed input (P11b) | Parked 2026-12-11 (section 3.4) |

## 7. What this thread did not read, and what it could not reconcile

**Not read.** Row G4's drafts, beyond the excerpts in pack part D of `EXCERPTS-join-picking-1210.md` and block Z28.
Row G5's drafts, beyond blocks Y16, Z23 and Z24. Row G6's pre-registration and amendments, beyond blocks Y17 and Z32.
The input rows and the raw-frame records, including the ruling behind README step 2 (row P15). The G10 record beyond
its index and its composition design; its campaign draft is not read (row P17). The one-grower rulings. G3's
open-values list (`g3/G3-OPEN-VALUES-1205.md` in the project library), which holds the budget multiplier. The posed
path's cold-teach, context-witness, newborn-window and survival-draw designs, beyond what the learnability look
quotes. `evidence/g7-organizing-unit.md`, beyond the excerpt in pack block D1. The join branch (pull request 31)
beyond the blocks copied from it (Y3 to Y10, Y18 to Y33, Z1 to Z9, Z33 and Z40 to Z50). G3's pre-registration
(`evidence/g3-growth-loop.md`) beyond its sections 2.4 and 2.6 and blocks Y1, Y2, Y14 and Z10 to Z15. The G9 campaign
draft beyond blocks Y11 to Y13 and Z9. Row G2's pre-registration beyond blocks Y15 and Z25. Each owning thread should
check its own rows. A correction from an owning thread replaces the line it corrects.

**How fresh the copies are.** `pack/freshness-sweep-1210.md` compares every copied excerpt with the same lines at its
owner's head. At the fourth check (2026-12-10 20:26 CST) 130 of 139 were unchanged and 4 could not be compared. Of
the 5 that had changed, 4 are join-branch blocks that the join thread's own wording fix touched, and this design
quotes the newer blocks Z46 to Z49 in their place. The fifth is an excerpt of the filter design, whose newer version
adds two notes about its scripts. The filter-design sentences quoted here were found again at the G3 landing branch's
head. No owner's head moved between that check and the last fetch in section 0's table.

**Not reconciled.**

1. Two certificates. G3's frozen pre-registration (2.4) defines one. The counted rows report kinds from another, the
   posed path's exact certificate (SEPARABLE_IN_CONE, CAPACITY_IN_BAND and others). This thread did not read how the
   second maps onto the first's five outcomes, or whether both stay.
2. A taught trial's retention refusal and the filter's scoped guard. The G3 pre-registration's amendment (i) of
   2026-12-05 refuses a taught trial "at the commit for retention" when the problem was posed with held problems
   (Z13). The filter design of 12-08 says of births that "the unscoped bound must not gate (it refused every birth,
   silent ones included; 184f75957)". This thread did not read how the two fit, or which read a held problem gets at
   a commit today. Both are the G3 thread's.
3. Two gates. Plan row G7 says "Still owed: the label gate". A `gates/unit_label_gate.py` is on `main`, and the policy
   manifest lists it under P4 beside `gates/lake_rebuild_gate.py`. This thread did not read what either covers of
   P4d's gate specification (row P19).
4. G3's pre-registration. Its title on `main` still reads as a draft that is not frozen. Commit 1d99ff461, "docs(g3):
   freeze the T111 pre-registration", is the freeze record this design cites.
5. Claimability. T131 has no plan row and no row in `main`'s tasks.md. The join design, the install design, the filter
   design and its counted rows, the reader thread's blocks and the G9 re-cut are on branches. Under P4c's amendment a
   build that has not reached `main` cannot be claimed. Every "not on main" quote here is a record of a decision or a
   result on a branch, not a project claim.
6. A hold beside a no-cap reading. The addendum of 10-29 reads the owner's answer as "Reservoir growth is not capped at
   any N" and adds "No code may treat a tested N as a maximum." The join thread's reviewers hold live joins at 1,024
   units and word the hold as "a dated safety hold, never a capacity bound" (Z46). Whether a dated hold on live joins
   is a pause those words allow is theirs to say, and in the end Luan's, whose words the addendum reads.
7. The join and G9's first pilot. The G9 campaign draft on `main` lists, as owed before its freeze, "T117a ticked (the
   reservoir join bound into the live grower; it GATES the first pilot, launcher D-92)". On the join branch's copy of
   that draft a line dated 2026-12-11 withdraws it: "T117a NOT bound: G9 pilots run with joins off (born 256 pool); if
   a contrast later adopts joins, G9 re-gates on G9_POOL_WIDTH_CHANGED first." (Z9). That line is on pull request 31.
   The draft on `main` still carries the older item.
8. The return port and connection 6. A class `GrownReturnPort` is on `main`, and the rule for its arrivals at an
   episode boundary was decided on the steps 6-8 thread's branch (row P11). The plan's return path is connection 6,
   whose charge read row G5 names (row P11c). This thread did not read whether the posed path's port is that
   connection, a part of it, or a separate mechanism. That is for the owner of row G5 and the G3 thread to say.
9. A reader read at 256 lines beside a pool that may grow. The reader row's signed result is for "Fixture pools of 256
   lines only.", and it ends that no width "above 256 is licensed." (Z21). The owner's records allow the pool to pass
   256 units (row P6d). This thread read no record that names the read which would license a reader on a wider pool.
   That is the reader thread's.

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

**Withdrawn from d2.1.**

- **The lead finding's stronger wording**, that no mechanism for never-forget across problems was decided. Guards are
  signed on branches (section 1). What this thread has not read is a counted result.
- **Four status lines that said a run or a record did not exist**: K3's paragraph on an owed re-read, K3's line on
  keep-state against reset, row P11's status word, and the install cited as not built. Each record is quoted now.
- **The review's decision 5 as an open question.** It was answered on 2026-10-29 (row P6d).
- **Section 5's sentence that the coordinator assigns the growth-form A/B.** The coordinator parked it.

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
still gates any live join above 1,024." The other owners' lines go to the coordinator in the same form with this
draft. Until an owner answers, they are unconfirmed.

**Ambition record.** Axis: depth. Rung picked: a register in which every row is backed by a quoted record or says what
is owed, checked by reviewers who re-derive each quote from its source. The rung above is pre-registering the owed
reads themselves. It was not picked because sample size and seeds belong to the owning threads' pre-registrations and
their reviewers (P1 amendment), not to a design note. Outside judge: the quoted records, a fresh debate round held
to the blocker definition in section 0, and since d2.2 the owning thread for each status line (rule 5).
