# SNDL Engine: plan check, debate record and next steps (2026-12-10)

Status: DRAFT r3, after three debate rounds with five independent reviewers. The last reviewer passed it as a
research plan with fixes; the factual fixes are folded in and the open points are listed in section 8. Their reports are in `debate/`,
verbatim. This is a research plan and a set of questions for Luan (the project owner). It is not a design:
the debate showed that the evidence does not yet support choosing one. Nothing here is built, run,
pre-registered or adopted, and it edits no policy, plan or code.

**Correction, 2026-12-10, later the same day.** Luan approved the plan changes in section 9. Each was then checked
against what the project already has, and this review turned out to have read too little: the September plan file
and the evidence copies in `pack/`, and not the README's deciding path, the task rows after T118, the ticket folders
or the drafts on other branches. What it missed:

- **Gap 2 was overstated.** Part F's G-R9 (v) already fails the engine when an earlier solved problem regresses past
  its bound. The G9 campaign draft (`g9-campaign-prereg-DRAFT.md` on branch `claude/g9-recut-1205`) counts it as a
  constructed red. The README's deciding path measures forgetting on the brain as built at steps 4 to 6 (CI1, task
  T130, and CI0) before G9 runs. What the G9 row really lacked is a procedure and a reading per arm.
- **Gap 1 was right that no row is on main, and section 6 was wrong about the design.** The G10 design was decided on
  2026-12-05 by two reviewers: `rsi-top-goal-amendment-DRAFT-2026-12-05.md` (r4.3), `g10-prereg-DRAFT.md` (r22) and the
  later signed rulings listed in `g10-INDEX-after-r22-2026-12-10.md`, all on branch `claude/project-thread-zyf1rq`.
  Its rungs are not section 6's: rung 2 is the brain setting its own learning settings, rung 3 is its chooser
  improving, and "reasoning with itself" has a designed test (self-directed multi-step problem solving). Section 6 is
  withdrawn.
- **Gap 4 ignored Phase 3.** The plan already measures bytes per unit by a slope method (S2, task T065), and it
  built paging and deleted it on a cost null (S5, task T068). Step 7's remark that most units would be kept on disk
  re-opens that null without saying so.
- **Section 5 proposed an order without the deciding path.** The project's order of experiments is the README's eight
  steps. Section 5 has to be re-cut against it.
- **Finding 7 is out of date.** The filter's check row has been read.

The plan changes were entered as short pointers to those records (branch commits `8b00e24a2` to `980444916`). The
design that follows this review is `engine-design-2026-12-10.md` in this folder; it re-cuts section 5 against the
deciding path. This file stays as the record of the review and its three debate rounds.

Luan asked (2026-12-10) for research and design for the whole engine, a check that the plan makes sense, and a
debate to settle the best design.

## The answer in short

1. **The debate did not settle a design. It settled what has to be measured first.** Two drafts each recommended
   a design and each was overturned by reviewers using the project's own evidence files. What survived both
   rounds is in section 4.
2. **The engine Luan drew is not contradicted by any result.** It is also not yet supported against its simplest
   rival: a network built at full size from the start, with a better reader rule and no growth. Plan row G3 already
   has presized arms, with the written consequence that a match means growth earns nothing. None has been read,
   and none of the reader experiments below carries one. Section 5 asks for that read early.
3. **The main open question is whether a new unit must carry its problem's signal, and if so how it gets it.** New input lines let the
   reader learn a third task and keep the first two only when the new lines carried the new task's signal.
   One seed says plain new lines do not help. A 20-seed block that tests this is 89% run and unread.
4. **The plan has four real gaps** (section 3): no row for recursive self-improvement; the end-to-end row does
   not ask whether problem 1 is still answered after problems 2 and 3; no rule for how a correction replaces an
   answer; no cost row for scale.
5. **Seven decisions are Luan's** (section 7). Three can be answered now (decisions 3, 4 and 5). Three more matter most later: whether a tie with the full-size rival would
   change the engine; whether saved answers may ever be disturbed by later feeding, sleep or pruning; and
   whether a correction changes one item or the rule.

## 1. Terms

- **Engine diagram**: Luan's drawing, recorded in `docs/POLICIES.md` section P4d. Six connections: (1) the brain
  makes new neurons; (2) they are fed into a separate spiking reservoir; (3) the brain transports weights to
  it; (4) a readout reads the reservoir; (5) the brain tunes the readout; (6) the readout's answer returns to
  the brain. The loop grows until the problem is solved or a budget pauses it. Sleep prunes and saves.
- **Reservoir** or **pool**: the separate spiking network of connection 2. Today it has 256 units.
- **Lines**: the reservoir's output signals, one per unit, which the reader takes as input.
- **Reader**: the readout. One output neuron per answer label; each has one weight per line.
- **Lake**: the brain's one durable store on disk.
- **Red**: the result that would make a test fail. Policy P8 requires every new method to have one that can
  really occur, and a control that is not the method itself.
- **Presized twin**: a network given the engine's final number of units from the start, with no growth. Policy
  P4d names it as the engine's control.
- **Plan rows**: the plan of record (`specs/022-unified-brain-arc/PLAN-FINAL-2026-09-02.md`) has rows G0 to G9
  for the engine. G3 is growth, G5 the readout, G6 sleep and save, G9 the end-to-end test, which runs last.
- **Decision C**: Luan's ruling in P4d that grown neurons form columns on an anatomical map, wired by layer,
  distance and shared partners. Its parts are removed only if their own tests fail and one re-test at ten times the size confirms it.
- **Readers tested so far**, all variants of one local rule (strengthen the taught answer's weights on the
  lines that are active; weaken a wrong answer's):
  - *Unbounded*: strengthens on every teaching, with no limit. In the files: E.S1.
  - *Thin-margin*: strengthens only when wrong or barely right. In the files: F2, and Fb with a slightly wider
    margin.
  - *Replay-all*: stores every taught item and replays it. In the files: Fa.
  - *Replay-bounded*: stores 16 items per label. In the files: FkK64.
- **Tasks A, B, C**: three tasks taught one after another in the reader experiments. In most cells task C is 160
  randomly labelled items, a memory test. In the **structured cell**, task C has a real rule.

Evidence grades: **signed** (a block read once and signed by two reviewers); **dev** (exposed seeds, not
evidence for adoption); **smoke** (one seed); **lit** (published work, abstract only; a lead, never a result
for this brain); **not supplied** (read by this review from the project library, not copied into `pack/`).

## 2. What the evidence says

Evidence files live on other branches, not on main. Copies are in `pack/`. Web sources are listed in `SOURCES.md`; the saved pages stay local and are not committed.

| # | Finding | Grade | Source |
|---|---|---|---|
| 1 | Third task, same lines. The unbounded reader keeps A and B and cannot learn C, even when the tasks are mixed (0 of 20). The thin-margin readers learn C and lose A and B (0 of 20). Replay-all passes (20 of 20) by memorising items. | dev, 20 seeds | `pack/T131-TAIL-FIX-DESIGN-DRAFT-1206.md`, block 49968-49987 |
| 2 | Third task, 256 new lines that carry C's signal and are silent on old items. The unbounded reader learns C and keeps A and B on 20 of 20. Thin-margin readers manage 3 and 8 of 20. | dev, report-only | same file |
| 3 | Third task, new lines that are not specific to C. The unbounded reader keeps A and B and does not learn C (0.0). The 20-seed block for this (50090-50109) is 1,104 of 1,240 runs done and unread. | smoke, one seed | `pack/T131-GROWTH-ROW-PREDATA-DRAFT-1206.md`; `pack/T131-TAIL-FIX-BLOCK50070-RESULT-1210.md` |
| 4 | Replay keeps taught items, not the rule: held-out accuracy on the old task falls from 1.0 to 0.50. It also resists a deliberate correction (0.47 on both sides). | dev, wording signed; the two reads used different twins | tail-fix draft, block 50050-50069 |
| 5 | Replay-bounded passes every two-task cell and fails three tasks on 0 of 20: C is learned, A and B drop about 0.9, held-out A falls from 1.0 to 0.02. The loss does not follow how often replay fires. | dev, 20 seeds, wording signed | block 50070 result |
| 6 | On a task that cannot be solved without a new unit, growth solves 8 of 8 and no growth 0 of 8. Every solve was installed at sleep by a certificate; none was learned online. Targeted against sham units: 3 seeds for, 0 against, inconclusive. | signed, 8 seeds; not supplied | unit-source reviews, 2026-12-08 |
| 7 | Random births into the pool let the reader learn on 23 of 24 seeds. A single random birth (the sham) also gives 23 of 24, so the method has no gain over its sham. A targeted method gave 0 of 24. Harm on 9 of 24. A filter's check row is still running. | signed, 24 seeds; not supplied | pool-births review, 2026-12-09 |
| 8 | Selection among grown units: the control solved 0 of 64, so the read is at a floor and shows nothing either way. Grown units fire on all four items or on none. | dev, signed | `pack/g10-selection-s1-RESULT-2026-12-07.md` |
| 9 | Usable candidate units exist in 51 of 64 runs and the learning rule uses them in 3 runs. Five causes are named and not yet told apart. The source says the 51 of 64 figure was not re-checked. | relayed | `pack/selection-learning-research-2026-12-06.md` |
| 10 | A learnability check of one composition route, on planted parts with recorded answers (nothing was marked solved), failed on 16 of 16 (8 seeds, 2 starting points). Half never fired. The file names credit assignment for the rest and marks the read as taken before a later fix. | dev | `pack/g10-alpha-learnability-RESULT-1206.md` |
| 11 | No result compares growth with a presized twin on the engine's own tasks. An earlier null (growth on plateau did not beat presized) was on a stream where learning alone would have sufficed. | plan record | plan row G3 |

What this supports, and no more:
- **Every reader tried that does not store every item fails three tasks on shared lines**, in one of two ways: it refuses the new
  task (unbounded rule) or it loses the old ones (thin-margin, replay-bounded). Findings 1 and 5.
- **Lines and rule both matter, and they are not separated.** With task-specific new lines the unbounded rule
  works and the thin-margin rules mostly do not (finding 2). No run changes one factor at a time.
- **New lines helped where they carried the new task's signal** (finding 2), and one seed says plain new lines
  do not (finding 3). A second reading is not excluded: the unbounded rule's margin on old labels drowns a new
  label whatever the lines carry. The files pre-wrote both readings; the unread block decides. Finding 7 is a different
  task, where the pool already holds the pieces of the answer.
- **Growth is necessary on one task** (finding 6). That is not the same as growth beating a presized twin, which
  is untested (finding 11).
- **Nothing here supports any composition mechanism** (findings 8 to 10).

Published work, abstract level: the fruit fly's odour memory pairs a sparse code with a rule that changes only
synapses from active cells to the taught output (arXiv 2107.07617). Random expansion plus a
simple readout gives no-forgetting class learning, but in those papers it sits on a pre-trained backbone trained
by backpropagation, which this project does not permit (arXiv 2307.02251,
arXiv 2403.15751). Spiking work that grows neurons per task credits shared structure as well as new
neurons (arXiv 2308.04749). One GPU has run 4.13e6 neurons and 2.42e10 synapses with frozen
wiring generated on demand; that says nothing about plastic or grown wiring (Knight and Nowotny 2021).

## 3. Does the plan make sense

Row by row, yes: the rows that build the engine (G1, G3 to G6, G9) follow the diagram's connections, each with a
red and a control. More of
Luan's goals are already in it than the threads suggest. Row G3 has a loop that grows only while a certificate
says the problem is unsolved, and a reuse contract (teach A, then B, then A+B; shared units must beat
task-exclusive units on held-out transfer without losing the old tasks). Rows G3 and G6 have retention arms.
Rows G6 and G9 require a fresh process to answer a saved problem.

Gaps:

- **Gap 1. The top goal has no row.** "G10" and "recursive self" appear nowhere in the plan, the task list or
  the spec on main (the same search finds "G9" 23, 6 and 3 times). The recursive self-improvement drafts live on
  branches. Under P4c's amendment, work that is not on main cannot be claimed.
- **Gap 2. The end-to-end row has no retention endpoint.** G9 judges solving and recall of the same problem. It
  does not ask whether problem 1 is still answered after problems 2 and 3, which is the result the threads keep
  hitting.
- **Gap 3. No correction rule for the engine's reader.** Row G0 landed a correction path for chat. No row says
  how a deliberate re-teach replaces an old answer in the reader or in a replay store (finding 4).
- **Gap 4. No cost row.** The goal is millions to billions of neurons. The pool is 256 units, the reader is a
  dense labels-by-lines matrix, and the restore step refuses a pool whose size changed
  (`pack/reservoir-ruling-research-2026-12-05.md`).

Three process problems, which need no plan row:

- **The presized rival has not been read.** Row G3 has the arms; the reader experiments that produced every
  finding above do not.
- **Two growth forms answer the same finding**: units joined to the pool (with the reader widened to read them),
  and grown units inside the readout. Policy P2 allows one survivor, chosen by an A/B. The growth draft lists
  the choice as an open item for the coordinator.
- **A diagnosis step was skipped.** The selection research asked for one measurement before any mechanism was
  chosen. Rows were opened on mechanisms instead.

## 4. What the debate settled

Round 1 (scope reviewer, inventive reviewer) read draft r0. Round 2 (design critic, naive reader) read draft r1.
Round 3 (a fresh scope reviewer) read draft r2 and is folded into this text.

**Overturned:**

- *r0: give each problem random new lines and freeze the rest.* The evidence does not show that plain new lines
  help (finding 3). The proposed rule was nearly the existing unbounded rule. Taken with its scale section it was the
  presized twin under another name.
- *r1: one read separates "lines" from "rule".* The structured cell already gives task C its own lines, so a
  pass there cannot show that separate lines are unneeded. The proposed bounded rule was not distinguished from
  one already tested (Fb), which failed.
- *r1: a saved answer's code must never move.* As written this forbids three things Luan drew or ruled: fed
  neurons driving the reservoir, plasticity during sleep, and pruning. It is now decision 2 in section 7.
- *r1: the presized reserve "may return only as a costing device".* That decided an owner question in prose. It
  is now decision 1.

**Survived both rounds:**

- The four plan gaps.

- Growth should be judged on retention and cost against a presized twin of equal size, and that test must come
  early.

- One accepted setting change is tuning. "Recursive" is earned only when a self-made change improves the making
  of later changes.
- Reporting which units an answer used is not self-reasoning. Its red cannot occur.
- A thin end-to-end slice is worth more than further isolated rows.

**Still contested. Candidates and claims only; none is recommended:**

- *Why old answers are lost.* Round 1: the new answer's neuron wins the read on old items, so a design must say
  who may answer. Round 2: untested; the signed wording says old labels are overwritten, which is weight damage.
  Step 3's new arm tests it.
- *Two reuse controls* (round 2, not yet reviewed): a brain given the same number of units that saw the same
  inputs with shuffled labels, and an equal-count silencing of units that were not reused. The plan already has
  the second as criterion SC-012b in row G9.

- *Keyed branches* (round 1): each solved problem gets its own frozen branch on its answer neuron, switched on by
  that problem's own units, and free to read older lines. Round 2: this is gating; it needs units that are
  already selective, which is the open question; every problem then grows, against "grow only when needed"; and
  it is task-exclusive, against the reuse contract in G3.
- *A learned birth recipe* (round 1): the way units are made earns credit from survival and use, and becomes the
  thing self-improvement improves. Round 2: the credit is a global signal, which should be declared against the
  local-rules goal; per-unit silencing does not scale.
- *Corrections as item-specific exceptions* (round 1). Round 2: that memorises items, and a teacher correcting a
  wrong rule wants the correction to generalise. Decision 6.
- *A sparse code by adopting an existing module* (`src/snn_data_lake/plasticity/intrinsic_plasticity.py`,
  `src/snn_data_lake/plasticity/homeostatic_plasticity_stack.py`, `src/snn_data_lake/plasticity/inhibitory_stdp.py`,
  `src/snn_data_lake/reasoning/spiking_som.py`). Unchecked against code. Round 1's objection stands: a threshold that
  keeps adapting changes the code of items whose answers are already saved.
- *A content index that loads old units from the lake.* Needed only once units are kept cold.

## 5. Recommended next steps

In order. Steps 1 and 2 read or measure what exists. Step 3 adds one reader arm and one task variant, and no
new mechanism. Steps 1 and 3 list what their outcomes mean; the other steps do not yet.

1. **Read what has already run.**
   - The growth block 50090-50109, once its last runs finish. Use the readings the growth draft wrote before the run: if the capacity
     control passes while the unbounded reader learns no C, the limit is that reader's margin and the thin-margin
     reader plus growth is the candidate; if the capacity control fails, plain grown lines add no usable capacity
     and what makes a line task-specific is the join rule's job. Its selected-lines cell is report-only. This
     block already holds the unbounded and thin-margin rules with plain new lines on the structured task, so
     step 3 need not repeat those cells.
   - The structured-cell runs for block 49968, if they ran. The copy of the file read here orders them and
     shows no result rows for them.
   - The filter's check row from finding 7.
2. **Run the diagnosis the selection research asked for** on the selection testbed: per-unit eligibility, each
   weight change split into its two terms, forced-output, mask-overlap and weights-at-bound checks. This tells the
   five causes of finding 9 apart. It informs composition (step 6), not steps 3 to 5.
3. **One reader run that changes one factor at a time**, on existing tasks. Factors: reader rule (unbounded,
   thin-margin, and one new arm on the thin-margin base that stops weakening old answers' weights; its exact
   change to the rule, and how it differs from Fb, is still to be written); lines (shared; new and
   task-specific; new and plain); and a presized arm with the same total line count from the start. Task C
   structured, with its signal on lines A and B also use. What it means:
   - Presized arm matches the new-lines arms on learning C and keeping held-out A and B: at this size, when lines
     arrive does not matter. This is a dev read, and with lines that are silent on old items a tie is expected by
     construction, so it does not settle decision 1. The read that can is step 4's twin or row G3's arms.
   - Only task-specific new lines work: the engine needs a unit source that produces them.
   - A rule change alone works on shared lines: the reader rule is the fix, and lines are only capacity.
   - Nothing works when C's signal shares lines with A and B, or lines and rule both matter: the unit-source and
     read-competition questions both stay open, and step 4 waits for a unit source.
4. **Then a two-connection slice** in a scratch brain: a new label arrives; units are made and joined
   (connection 2); the reader reads them (connection 4); sleep saves; a fresh process answers; problem 1 is
   asked again after problems 2 and 3. Arms: the engine, and a presized twin of equal final size. It cannot
   inform connections 3 and 6. It needs three things that do not exist yet: a rule from step 3 and a unit source, which steps 1 and 3 can
   show is needed but cannot supply; a restore that accepts a grown pool; and a caller for the join path. Growing
   the pool past 256 units is the arm row G3 holds for Luan's ratification (decision 5). It is not small.

   *Dated correction, 2026-12-11 (UTC).* Pool growth past 256 units does not wait for a ratification. The owner's
   growth target was on record from 2026-10-29, and Luan answered again on 2026-12-10 (section 7, decision 5). The
   build work this step names is unchanged.
5. **Then choose among the contested candidates** on what steps 1 to 4 showed, one row each.
6. **Composition last.** Re-read finding 10 on the fixed code, with a per-output error signal against the scalar
   reward as control, after step 2.
7. **In parallel, one cost row** (gap 4): cost per unit and per answer at 1e4, 1e5 and 1e6 units, and a check
   that no dense labels-by-lines matrix and no size-refusing restore sit on the path. For scale: 1e6 units with
   100 stored inputs each at 8 bytes is 0.8 GB; 1e9 units is 800 GB, more than one machine holds, so at that size
   most wiring would have to be generated and not stored, and most units kept on disk. The reader's own
   weights add to this and are not counted here.

## 6. Recursive self-improvement as a plan row

Proposed as row G10, to fold in the generator contract and selection drafts once they reach main.

- **Rung 0, shake-down.** The contract's first stream: separable problems, no growth. Shows the loop runs. The contract says it fills no rung.
- **Rung 1, compounding.** On a stream whose problems need growth and share structure, later problems need fewer
  new units. Controls: a fresh brain per problem; a brain given the same number of units per problem that saw
  the same inputs with shuffled labels; an equal-count silencing of units the solve did not reuse. Red: growth
  per problem does not fall below the controls, or silencing reused units costs no more than silencing the
  others. P4d sets the growth budget relative to a running baseline; the row must either hold it fixed for this read, and
  declare that departure, or show the baseline did not move. Precondition: a stream whose
  control is not at floor. None exists today.
- **Rungs 2 and 3 are named, not designed**: the brain proposes problems built from its own solved ones, scored
  from outside; the brain changes how it makes units, kept only if rung 1's slope improves against a twin frozen
  earlier.
- **Self-reasoning** has no test in this project. A candidate that can fail: before a read, the brain predicts
  whether it will be right and what it would answer with a named group of units silenced, scored against the
  real silencing and against a base-rate guess. Not designed here.

The five safety files are never a target of any rung.

## 7. Decisions that are Luan's

Decisions 3, 4 and 5 can be answered now. Decisions 1, 2 and 7 are put here so they are not decided by default;
their recommendations are to wait for a named read. Decision 6 needs options from the reviewers first.

*Dated note, 2026-12-11 (UTC).* Decisions 3 and 4 were answered by Luan on 2026-12-10 and are in the plan (rows G9
and G10). Decision 5 is closed: see the dated correction under it. Decision 6 has the reviewers' options now, as
relayed: see under it. The coordinator's note says Luan answers decision 6 together with decision 2.

1. **If a presized twin ties the growing engine on learning, retention and cost, what happens to growth?** P4d
   says a part of the diagram that fails its test is not claimed and Luan decides on the evidence. Options: (a)
   keep growth as drawn and keep testing at larger sizes; (b) treat growth as switching on reserved units, which
   makes it the same object as the twin; (c) decide when the result is in. Option (b) removes the control P4d names. Recommended: (c), which is P4d's standing rule; the ask for now is
   only that the presized arm be read early (step 4, or row G3's arms).
2. **May a saved problem's answer be disturbed by what comes later?** Fed neurons drive the reservoir, sleep
   plasticity applies to every plastic circuit, and pruning removes units. Each can change the signal an old
   answer reads. Options: (a) saved answers are protected, and feeding, sleep plasticity and pruning are barred
   from the units those answers read; (b) nothing is barred, and old answers are re-checked and repaired after
   each sleep; (c) measure the damage first. Row G6 already bars a prune that unsolves a problem. Recommended: (c); step 4 would need a
   sleep-plasticity and prune leg for this, which it does not have yet.

   *Dated note, 2026-12-11 (UTC).* One kind of disturbance has been measured since this was written: re-pointing
   at a join. The join thread's reviewers signed the reads and a ruling on 2026-12-11. They are set out in the
   design (`engine-design-2026-12-10.md`, row P20b) and in `join-connection-picking-research-1210.md`, section 0.
   The record that measured the cost leaves the trade to Luan under this decision.
3. **Should the end-to-end row G9 gain a retention endpoint** (problem 1 asked again after problems 2 and 3)?
   Recommended: yes.
4. **Should recursive self-improvement become plan row G10** as in section 6? Recommended: yes, rungs 0 and 1
   specified, rungs 2 and 3 as placeholders.
5. **May new units be born inside the reservoir?** Row G3 holds that arm until Luan ratifies it. The diagram has
   the brain make neurons and then feed them. Step 4 as written grows the pool, so it needs this answer: either ratify
   pool growth for a scratch-brain slice only, or step 4 runs with a fixed pool and new reader lines. Recommended:
   ratify for the scratch slice only.

   *Dated correction, 2026-12-11 (UTC).* This question had an answer on record when it was asked, and this thread
   had not read it. The G3 pre-registration on `main` carries a "DATED ADDENDUM 2026-10-29 (owner growth target for
   the N > 256 arm; pre-data; no G3 data read)". It records the owner's answer, "Grow steadily to build new neurons
   to eventually gain cognition and consciousness", and the launcher's binding reading of it: "The target is STEADY
   growth with NO CEILING. Reservoir growth is not capped at any N." Luan answered again on 2026-12-10 at 21:03Z, in
   agreement: "The reservoir may grow past its current 256 units when new neurons join it". The coordinator's note of
   2026-12-11: "Decision 5 is answered and comes off Luan's list." The recommendation above is withdrawn. What neither
   owner sentence states is listed in the design (`engine-design-2026-12-10.md`, row P6d) and is not asked here. The
   records are copied in `pack/EXCERPTS-after-d21-1210.md` (blocks Y1 and Y2) and `pack/RELAYS-coordinator-1211.md`.
6. **When a teacher corrects an answer, does the correction change that one item or the rule?** No options are
   offered yet; the reviewers should draft them. It sets the correction rule's test (gap 3).

   *Options, added 2026-12-11 (UTC).* Reviewers C and D, who signed block 50050, have agreed four options and a
   recommendation. The text below is the coordinator's relay of 01:00:58Z, word for word (note N4 in
   `pack/RELAYS-coordinator-1211.md`). This thread read no signed file for them. When the reviewers write one, that
   file replaces this copy. The relay also says: "Luan answers decision 6 with decision 2 at catch-up."

   ````text
   A. Item only. The re-teach writes an append-only supersede row (item, old label, new label, teacher, time) in the replay store and the adopted records, and readers take the newest. The item red is a measured read on the reader as built: count every saved answer before and after and name any loss outside the item, with such losses going to decision 2. If it can't pass on shared lines (block 50070), A is not buildable now and the plan says so. A wrong rule needs item-by-item fixes.
   B. Rule. A closed-form (Santurkar-family) rewrite changes similar items. It disturbs saved answers by design, so it is decision 2's question and collides with P4b; "similar" can't be known from one example; it needs the install's guards plus a scope test.
   C (recommended). Item now, rule by evidence. A applies. A rule change is proposed when at least k = 3 corrections on distinct items move the same old label to the same new label (k fixed pre-data). It is trialled at sleep on a copy and adopted only if it (1) fixes the corrected items, (2) fixes held-out probes from never-taught items under a keyed rule, and (3) loses no saved answer outside scope (scope defined in the line). Otherwise it is held and journaled. Until decision 2 is answered, it may change only unsaved answers.
   D. The teacher's scope mark: a later hint into C only.
   Owed under C: supersede rows plus the measured item read (including its failure case), and a pre-data line for k, the probe key and scope. Feature-based rules (not label-based) would need their own amendment.
   ````

   *Dated note, 2026-12-11 03:55Z.* The text above is the coordinator's shortened version of the options. Reviewers
   C and D's own joint text reached this thread later (note N13 in the same file). It is in
   `decision-6-options-relayed-1211.md`, with their reasons for recommending C, and it is unsigned until they sign
   it. Where the two differ in wording, theirs holds.

   Recommended: C, which is the reviewers' own recommendation. This review adds nothing to their text.
7. **Does decision C have to hold in the first slice?** Step 4 can use plain random units, or units wired by
   decision C's rules. Using plain units first would be a waiver for the slice only; decision C's own tests still
   decide its parts. Recommended: wait for steps 1 and 3; if plain units cannot learn the task, the question changes.

Not Luan's, but needs an owner: one thread to run the A/B that reduces the three growth forms to one (P2). The
project's coordinator can assign it after step 3.

*Dated note, 2026-12-11 (UTC).* The coordinator parked this A/B "until the filtered-births guard row and the T4
reader settle" (note N3 in `pack/RELAYS-coordinator-1211.md`).

## 8. Risks

- Step 3 may show lines and rule both matter. Then the unit-source problem and the read-competition problem
  both stay open.
- Every reader result here is on one family of rule, on 2,048 to 2,816 lines built from 256-unit pools.
- Most evidence is dev-grade and off main. This review ran no experiment and re-derived no number. Findings 6
  and 7 were read from the project library and are not in `pack/`.
- Two rounds overturned two drafts. The third passed this one with fixes and left these open: step 3's new arm
  is not yet an exact rule change; steps 2 and 4 to 7 have no outcome table; step 4 has no unit source; rung 1
  of section 6 presumes growth survives decision 1; nobody has yet said who approves the order in section 5.
- Rungs 2 and 3, the self-reasoning sketch and the byte arithmetic in step 7 are placeholders; the last reviewer
  would cut them.

## 9. Plan changes this would lead to (each needs Luan's or the reviewers' approval; none is made here)

- Add row G10 (decision 4).
- Add a retention endpoint to row G9 (decision 3).
- Add the two reuse controls to row G3's reuse contract. That contract was saved by Luan on 2026-09-27, so this
  is Luan's to approve.
- Add a correction rule to row G5 once decision 6 is answered.
- Add one cost row (gap 4).
