Independent reviewer report, debate round 3 (2026-12-10), verbatim. It reviewed draft r2.

PERSONA READ: Core Mandates (Universal Goldfish Context)

Mode: REVIEW, Stage 8 zoom-out. Read-only; nothing was run.

## Verdict in short

r2 passes as a research plan once a short list of fixes is made. All eight earlier Blockers are fixed or recorded in form; one (round 1, adaptive thresholds) lost its objection on the way. The main remaining problems are:
- one claim the plan contradicts (when the presized rival is tested);
- one item filed under "survived both rounds" that round 2 contested;
- a step 3 whose presized arm can only tie or lose by construction in two of its three line conditions;
- decisions 1, 5, 6 and 7, which are deferrals or contradict step 4.

## Review limits

- **Read in full:** persona, zoom-out standard, target, all four debate reports, all ten pack files, POLICIES P4d (541-620), P8 and its amendment (899-1038), the P4c amendment header, and plan lines 1535-2094 (rows G0-G9, OG1, the order).
- **Not checked:**
  - Findings 6 and 7 ("not supplied").
  - `SOURCES.md` and the `sources/` pages; the literature paragraph was checked only against the earlier reports' abstract checks.
  - No reader or reservoir code.
- **Checkout caveat:** the local checkout may be behind origin/main, as the pack itself says.

## A. Factual errors

### A1. Major. "The presized rival is tested only at the end" (Answer 2; section 3, first process problem)

- **Target:** "No test that could let the rival win runs before the last row of the plan." and "The presized rival is tested only at the end. G9 runs after G1, G3, G5 and G6."
- **Plan G3, arms (1818-1820):** "presized frozen features; presized features SELECTED at the same search budget; targeted growth; random growth; a sham expansion".
- **Plan G3, loop (1833-1836):** "each against the presized and random arms at matched final size. L2's grow-on-plateau null is disclosed: a literal-loop gain that the presized twin matches is L2's null again, not a growth gain."
- **Plan G3, growth unit (1839-1841):** "T1's arms run here: a column-sized batch vs single neurons ... vs a presized network of the final size".
- **Engine-structure T1:** "A presized network matching both means growth itself earns nothing."
- **Why it matters:** the plan already puts the rival in G3, with a written consequence. Round 1 zoom-out finding 8 said the same. What is true is narrower: no presized result has been read yet (finding 11), and none of the reader threads carries a presized arm.
- **Fix:** restate, and say why G3's arms do not already serve, or use them.

### A2. Major. Section 4 lists a contested claim under "Survived both rounds"

- **Target:** "Protecting old weights is not the same as protecting old answers. Old answers are lost when the new answer's neuron wins the read on old items."
- **Round 2 design critic, M2:** "The premise is untested ... No pack arm froze old rows. The family gives '-1 to the wrong answer', so old rows are depressed. The signed FkK64 wording says 'the old labels are overwritten'."
- **Round 2 naive reader:** "Summary 4 ('the new answer's neuron wins on old items') has no evidence row."
- **Signed pack wording (block 50070):** "falls below chance, which means the old labels are overwritten".
- **Internal conflict:** step 3's new arm ("stops weakening old answers' weights") exists to test this premise, so the document itself treats it as open.
- **Fix:** move it to "Still contested".
- **Related Nit:** the two reuse controls (shuffled labels, equal-count silencing) were introduced in round 2 as replacements for round 1's. No round has reviewed them, so they did not "survive both rounds".

### A3. Major. The "lines must carry the task's signal" reading is stated as settled

- **Target, section 4:** "The evidence says new lines must carry the task's signal."
- **Target, section 2:** "New lines helped only when they carried the new task's signal (findings 2 and 3)."
- **Pack, growth-row g1 build:** the basis is one smoke seed ("On one seed ... behaves like E.S1 on shared lines").
- **Pack, g1-1 pre-written reading:** "If inters passes while GE learns no C, the limit is E.S1's surplus margin on old labels drowning a new label, not line capacity. In that case F2 + growth is the real candidate."
- **Pack, result wording rule:** "A fail on (a) or (b) does not show that real, selected joins fail."
- **Pack, d0-3 smoke:** "E0 `inters` never learns C' (0.0) even with its own planted block, interleaved". Signal-carrying lines did not help the unbounded rule there.
- **Internal conflict:** section 2's own second bullet says lines and rule "are not separated".
- **Fix:** state it as one of two unseparated readings everywhere. The Answer-in-short item 3 already hedges correctly.

### A4. Major. Section 8: "one pool of 256 units"

- **Target:** "Every reader result here is on one family of rule and one pool of 256 units."
- **Pack, tail-fix draft:** "Dev result at 2,048"; ladder cells "at 256 and 2,048; at 16,384"; "the 2,560-line A and B items ... a 2,816-line reader".
- **Pack, growth draft:** "`pools(seed, N/256 + E)`".
- **Why it matters:** the reader results are on 2,048 or more lines built from several 256-unit pools. 256 is the live reservoir's size. The scale caveat should name the real width.

### A5. Nit. Finding 10: "Composing two solved problems"

- **Pack, alpha design section 7:** "planted parts A and B with recorded answer streams (no learning in the parts)".
- **Pack, alpha design 12a:** the fixture "marks NOTHING solved".
- It was a learnability check of one return route on planted parts.

### A6. Nit. Section 3, "Three threads ... three growth forms"

- **Pack, growth draft section 1:** `widen` "is not a second growth mechanism. It is the reader half of the join path".
- **Pack, growth draft g1 item 8:** "whatever supplies the lines ... the reader half is this `widen`".
- By the pack that leaves two forms (joined pool units with `widen`, and grown units inside the readout). The pack already assigns the choice: "O1: mechanism choice with G3 and G10 rung C (coordinator)". That conflicts with "No thread owns it".

### A7. Nit. Gap 3: "No row says how a deliberate re-teach replaces an old answer"

- **Plan G0(a):** "An external correction path into `learn_turn(feedback=...)`, with provenance: an authoritative correction vs a superseded self-label", landed PASS.
- The gap is real for the engine's reader and for replay, but "no row" overstates it. Section 9's change to G5 should cite G0(a) as the incumbent.

### A8. Nit. Section 3: "G0 to G9 follow the diagram one connection at a time, each with a red and a control"

- G0 is "repair the chat channel", G2 is the problem set, G7 a decision record, G8 a repository reorganisation. Only some rows map to connections.

### A9. Nit. Section 6 against the generator contract and P4d

- **Target, rung 0:** "The contract already says this never earns 'recursive'."
- **Contract Q2:** that phrase is about the self-tuning rung read on v1. The shake-down "fills no rung".
- **Target, rung 1:** "The growth budget is held fixed".
- **P4d:** "each problem's growth spends a budget relative to a persisted running baseline (P1)", an owner decision. Holding it fixed is a departure the row would have to declare.

### A10. Nits on the table and Terms

- **Finding 4 grade:** "dev", but the pack heads it "signed findings (C and D)". Grade it as finding 5 is ("dev, wording signed"). It also omits that the two reads used different twins (held-out on the old twin, correction on the new).
- **Finding 9:** the source's un-rechecked pair is "the 51/64 and 7x numbers", not 51 and 3.
- **Terms, Decision C:** omits P4d's "after the one 10x re-test the P8 null-scale amendment requires".
- **"Every bounded-memory reader tried":** this set includes the reader the Terms section names "Unbounded". The naive reader flagged the collision in r1 and it survives reworded.
- **Gap 1 count:** "G10" and "recursive self" are 0 in plan, tasks and spec, as stated. "G9" is 23 in the plan and 3 in the spec, as stated, but 8 in the local tasks.md against the target's 6. Possibly the stale checkout.
- **Rows that matched the pack on every number:** findings 1, 2, 3, 5 and 8, the Terms entries for the diagram, readers, tasks and the presized twin, and step 7's arithmetic.

## B. Earlier Blockers

- **Round 1 catalyst 1** (rule nearly the incumbent; no competition at the read): recorded, under "Overturned" and the "who may answer" item. See A2 for its misfiling.
- **Round 1 catalyst 2** (adaptive threshold against never-forget): **Major, objection dropped.**
  - The contested candidate "A sparse code by adopting an existing module" names `intrinsic_plasticity.py` and `homeostatic_plasticity_stack.py`. Those are adaptive-threshold mechanisms.
  - Its only recorded caveat is "Unchecked against code". The four paths do exist in the local tree.
  - Round 1's objection is absent: an adapting threshold moves old codes under frozen weights, against the growth-row red "set once ... and never changed afterwards".
  - Decision 2 covers feeding, sleep plasticity and pruning, not this.
  - Fix: one sentence under that candidate.
- **Round 1 zoom-out 1** (central thesis): fixed, with the overcorrection in A3.
- **Round 1 zoom-out 6** (owner decisions): fixed, as decisions 5 and 7.
- **Round 2 B1** (confounded step): fixed in form. See C1 and C2.
- **Round 2 B2** (alternatives rule): fixed in form, as step 3, step 4 and decision 1. See C1 and D1.
- **Round 2 B3** (saved code never moves): recorded as decision 2. The recurrence cost of one-way wiring is no longer mentioned.
- **Round 2 B4** (rung 1): fixed. The red is reachable, the controls are replaced, and "None exists today" is stated.

No Blocker is left wholly unaddressed.

## C. Step 3 and the steps' outcomes

### C1. Major. The presized arm cannot win in two of step 3's three line conditions

Step 3 can produce a tie, so the rival's observation is nominally reachable. Three reasons the tie would mean little:

- **A tie on task-specific lines is by construction.**
  - With lines that are silent on old items, a reader that deposits only on active lines and widens with weight 0 is near-identical whether the lines exist from the start or are appended. The growth draft says so: "new lines weight 0 on every neuron, so every old drive is unchanged".
  - The design critic noted that the structured fixture "is a presized code with three planted blocks" and that the plain-lines stand-in is "a presized pool activated lazily".
  - The fixture, not growth, plants the signal in both arms.
- **A tie on plain lines is likely at floor.**
  - The smoke gave 0.0 for plain grown lines.
  - Finding 8 records that a floor read "shows nothing either way".
- **Cost is equal by construction** at "the same total line count". The "and cost" leg cannot separate the arms in a reader-only run.

So step 3 tests when lines arrive, not growth-to-solve. Two further conflicts with "decision 1 applies":

- The target's own grade for such a read is "dev (exposed seeds, not evidence for adoption)".
- The P8 amendment says an underpowered result "is INCONCLUSIVE, not a null".

The observation that could let the rival win is step 4's twin, or plan G3's arms (A1).

Fix: state what the presized arm's extra lines carry and which rules it is crossed with. Route the decision 1 trigger to step 4 or to a pre-registered read.

### C2. Major. Step 3's new arm has no base rule

- "One new arm that stops weakening old answers' weights" is not placed on a base rule.
- On the unbounded base the -1 fires only when wrong and A and B are already kept. That is close to r0's rule, which section 4 lists as overturned for being "nearly the existing unbounded rule".
- It is informative only on the thin-margin base.
- Round 2 B1 asked for an exact change to `interact`, distinct from Fb. That is still owed.

### C3. Major. Outcomes do not map to different next actions

- **The opening claim is false.** "Each step lists what its outcomes mean before it is read" holds only for the growth-block bullet of step 1 and for step 3. Two of step 1's three reads list none, and steps 2, 4, 5, 6 and 7 list none.
- **Step 3's outcomes are not exclusive and not complete.**
  - The first and second can both hold.
  - "Nothing works on the shared-signal variant" is not listed.
  - "Both matter" appears in section 8 with no next action.
  - Step 4 runs whatever step 3 shows.
- **Step 1's readings replace the pack's without saying so.**
  - The pack's g1-1 readings turn on the capacity control (`inters`). The target's turn on the selected-lines cell.
  - The pack says of that cell: "This cell is report-only. It cannot rescue a fail of any judged pairing."
  - The design critic flagged its 0.10 gap as passable on noise labels without a held-out gap or shuffled-label control.
  - Either use the pre-written readings or mark the new ones as post hoc for a block that is 89% run.
- **Step 1 does not say which step 3 cells it already answers.** Block 50090 already holds unbounded and thin-margin rules with plain new lines on the structured task.
- **Ordering loop on the unit source.**
  - Step 4 needs "a unit source from steps 1 and 3". Steps 1 and 3 can say one is needed, but cannot supply one.
  - The unit-source candidates are chosen in step 5, after step 4.
  - If step 3 lands on "only task-specific lines work", step 4 has nothing to run.

## D. The seven decisions

1. **Presized tie. Major.**
   - It is the owner's, but (c) is not a decision; it is the standing rule. Engine-structure section 5 lists it as open: "the question is asked when one lands".
   - Deferring the consequence leaves the rival's test with no pre-committed effect. Round 2 B2 objected to exactly that.
   - Option (b) does not say it removes P4d's control. Round 1 zoom-out 7 made that point.
   - The real ask is "approve the presized arm", and it is hidden in the recommendation. A dev arm probably does not need the owner.
2. **Disturbing saved answers. Nit.**
   - The owner's, and answerable.
   - It should cite the bounds the plan already has: G6(b)'s hard constraint ("a mask that unsolves the problem is infeasible") and G6(e)'s retention read.
   - Step 4 as written has no sleep-plasticity or prune leg, so the endpoint that (c) relies on is not there.
3. **G9 retention endpoint. Nit.** Answerable, and the recommendation matches. No pass bar or added cost is given.
4. **Row G10. Major.**
   - Answerable, and the recommendation matches.
   - Rung 1 is defined by "fewer new units" per problem. That presumes growth survives decision 1 and that a unit source exists.
   - Its stream does not exist, and its inputs are off main. Gap 1 itself says off-main work cannot be claimed.
   - Recommend rung 0 specified and the rest as placeholders, or state the dependency.
5. **Births inside the reservoir. Major, contradiction with step 4.**
   - The recommendation leaves the arm unratified "for step 4".
   - Step 4 needs "a restore that accepts a grown pool" and "a caller for the join path".
   - In the plan, a pool that grows past N = 256 is the arm that "waits for the owner to ratify".
   - Either step 4 needs ratification, or it does not need a grown-pool restore. As written the owner cannot tell which.
6. **Correction semantics. Major.**
   - The recommendation is "ask this of the reviewers first", so it is not a decision for Luan now and the recommendation does not answer the question.
   - No options or consequences are given.
   - Move it out of the seven, or give options.
7. **Decision C waiver. Major.**
   - The owner's.
   - The waiver is for "plain random units", which the document's own open question says may not let C be learned (finding 3).
   - The recommended second arm enlarges a slice the document calls "not small".
   - It is premature before steps 1 and 3 report.

**Outside the seven. Nit.** Section 9 says the G3 reuse-contract change "is Luan's to approve", but it is not among the seven. Who approves section 5's order is still unstated; the naive reader raised this.

## E. Cuts (at most three)

1. **Section 6's rungs 2 and 3 and the self-reasoning sketch.** They are "named, not designed" and "Not designed here". That is speculative content in a plan whose rung 1 has no stream. One sentence saying they are placeholders is enough.
2. **Step 7's byte arithmetic and the GPU sentence in section 2.** Scale detail before anything works past a few thousand lines. Round 1 called it premature, and the cost row itself can stay as one line. The reader matrix, which the pack puts at about 2.6e10 weights at 1e4 labels, is the larger term and is left out anyway.
3. **Decision 7's second arm (decision C wiring in the first slice), and decisions 1 and 6 as owner items.** That leaves four decisions the owner can actually answer now.

One reuse note, not a cut: the "equal-count silencing" control already exists in the plan as SC-012b (G9, line 2046; Part F C-R3). Cite it; do not present it as new.

## Files

- Target: D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\engine-design-review-2026-12-10.md
- Debate reports: D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\debate\
- Pack: D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\pack\
- Policies: D:\AI-project\spiking-neural-data-lake\docs\POLICIES.md
- Plan: D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\PLAN-FINAL-2026-09-02.md

PASS WITH FIXES as a research plan.
