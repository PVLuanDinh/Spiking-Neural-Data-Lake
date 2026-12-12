Independent reviewer report, debate round 2 (2026-12-10), verbatim. It reviewed draft r1.

PERSONA READ: Core Mandates (Universal Goldfish Context)

Mode: REVIEW (Stage 7, design critic). Read-only; nothing was run.

## Verdict

r1 does not pass. It is more honest than r0, but it replaced a wrong recommendation with an order of work whose key step cannot decide what it claims to decide. There are four Blockers:

- **B1:** step 2 cannot separate "lines" from "rule".
- **B2:** no step before G9 can produce the observation that would let the presized design win.
- **B3:** R3 contradicts the owner's feed connection and sleep directive, and is not listed as an owner decision.
- **B4:** rung 1 has an unreachable red and a handicapped control.

As a feature spec it also has no goals section, no proposed architecture, and one paragraph of alternatives.

## Review limits

- **Read in full:** persona, feature-spec standard, target, both round 1 reports, tail-fix draft, growth-row draft, block 50070 result, selection research, selection S1 result, alpha learnability result, generator contract.
- **POLICIES:** P4d (lines 541-602) and P8 with its amendment (899-990) read. P0, P2, P3 and P4b were not read beyond one grep hit on P4b.
- **Plan:** G3 (1808-1860) and G9 (2032-2055) read; G1 and G6 by grep only. G0, G2, G4, G5, G7 and G8 were not read.
- **Pack, grep only:** alpha-route DESIGN, reservoir ruling, engine-structure.
- **Sources:** GeNN, RanPAC, AOCIL, DSD-SNN and fly checked at abstract level by grep. PS-SNN, IMGEP and DGM were not opened.
- **Not checkable:** E5 and E6 are still not in `pack/`.
- **Checkout:** the local plan may be behind the `origin/main` commit the target cites.

## 1. Steel-man: "do not grow; presize a large sparse network and fix the reader rule"

**The case for it, from the pack itself:**
- E6: the random-birth method equals its sham (23 of 24 each).
- E10: no result compares growth with a presized twin.
- The g1 stand-in `wb` is literally "the lines of further pools from the same `make_pool` law", revealed on a cadence "whether or not a new label arrived". That is a presized pool activated lazily.
- The C' fixture (`ladder3_data`) is a presized code with three planted blocks.
- The tail-fix draft says of E.S1's rule: "the same margin that makes the tail also blocks new labels".

**The observation that would make it win:** a presized twin with the corrected reader rule, at the engine's final unit count and the same teaching budget, matches the growing engine on three reads:
- the new task is learned;
- old held-out answers survive tasks 2 to n;
- cost per answer is no worse.

**Would section 5 produce it? No.**
- Step 2 has no size-matched arm. "With and without new lines" compares two different widths.
- Step 4 lists no presized twin.
- The presized arm exists only in G9 ("G9 runs last, after G1(c), G3, G5 and G6") and in rung 1.
- Section 7 then closes the door in prose: the reserve "may return only as a costing device under the cost row, never as the engine".

So r1 neither tests the strongest alternative early nor gives it a path to win.

## 2. Findings

### B1. Blocker. Step 2 is confounded and partly already run (section 5 step 2, M1, Summary 2)

- **The structured cell already gives C' its own lines.** Tail-fix draft d0-3: "A carries its label on block 1, B on block 2, and C' ... on block 3, with the same 0.8/0.2 signal; every other block is noise." A pass on "shared lines" there shows a rule can work when the input already separates tasks by line. It does not show separate lines are unneeded.
- **Three things change at once against E1.** The task changes (E1 was noise C), and so do the weight bound and the margin rule. No single-factor arm is named.
- **M1's margin point already exists and failed.** "`Fb` = F2 with a margin floor of K = 4 ... between F2 (1) and E.S1's unbounded surplus"; three-task result "0: FAIL (A, B drop 1.0)". M1 does not say how it differs from Fb, or why it is not reviewer C's rejected K sweep, a fifth fork on this family.
- **The "Rule" explanation is stated inconsistently.** Summary 2 says an unbounded margin "blocks or erases". In the pack the unbounded reader (E.S1) blocks and keeps A and B. The readers that erase (F2, Fb) are the thin-margin ones.
- **Much of step 2 was scheduled or run already.**
  - d0-3 ordered `threes` and `inters` for all four readers on block 49968; the result table in the pack has no such row.
  - The g1 block runs `threes` and `inters` with new lines for E.S1 and F2.
  - g1-1 pre-wrote the readings: "If inters passes while GE learns no C, the limit is E.S1's surplus margin ... If inters fails, generic grown lines add no usable capacity".
- **Resolve:**
  - Fetch the block 49968 C' rows and the g1 block first.
  - Define M1 as an exact change to `interact`, distinct from Fb.
  - Add a C' variant whose signal sits on lines A and B also use.
  - Add a size-matched presized arm.
  - Drop "one read tells them apart" from Summary 2.

### B2. Blocker. The Alternatives Rule is not met (section 7 last paragraph, sections 5 and 9)

- The standard fails a spec that rejects a viable design without documented technical trade-offs.
- r1 rejects the presized design because it would make "the engine's main test" unable to fail. That is a reason about the test, not about the design.
- P4d says a null on an owner-drawn part means "its implementation is reverted, it is not claimed, and the owner decides on the evidence".
- Round 1 (zoom-out finding 7) asked for this to go to the owner "worded honestly". r1 decided it instead.
- **Resolve:**
  - Put the size-matched presized twin with the M1 rule into steps 2 and 4.
  - Write what happens if it ties.
  - Move the question to section 7.

### B3. Blocker. R3 contradicts the diagram's feed and the owner's sleep directive (R3, M4, Summary 1)

- **R3:** "the code its items produce on the lines its answer reads is identical at every later read ... later units may read earlier ones, never the reverse."
- **Against the plan's G3 feed:** a new neuron "projects into the G1 reservoir through declared input synapses, so its spikes drive the reservoir". If fed units drive existing reservoir units, old codes move.
- **Against P4d's owner quote:** "The brain should still be able to sharpen its understanding while sleeping, using synaptic plasticity", read as "every plastic circuit is eligible".
- **Against prune:** pruning a unit that a saved answer reads changes that answer's code.
- **Against recurrence:** one-way wiring makes the "liquid" reservoir layered across batches. Round 1 named this cost; r1 dropped it.
- **Dropped detail:** M4 says "competition between batches so a batch can be silent" but omits the absolute match threshold round 1 specified. Relative competition always has a winner.
- Summary 1's "nothing in the evidence argues against ... growth to solve ... sleep-and-save" is therefore not true of r1's own requirement.
- **Resolve:** scope R3 to named reader lines, state which of connection 2, sleep plasticity and prune it restricts, and add it to section 7.

### B4. Blocker. Rung 1 has an unreachable red and a handicapped control (section 6)

- **"The neuter changes nothing" cannot fire.** Section 6 gives the reason itself for self-reasoning: "the reported units are the ones with weight". Silencing units an answer has weight on changes it by construction. The red needs an equal-count neuter of the never-taught units in the twin, or of the experienced brain's non-reused units.
- **Is it passable by pool size alone? Not by raw count, but by calibration alone.**
  - Grown lines get thresholds "set once ... from the distinct items taught up to then".
  - Selection S1 shows uncalibrated units "fire on all 4 items or on none".
  - A twin's never-taught units are uncalibrated, so the experienced brain can win with no knowledge reuse.
  - The twin needs units exposed to the same inputs with labels shuffled.
- **Budget confound.** P4d's growth budget is "relative to a persisted running baseline" over solved problems. Growth per problem can fall because the baseline moves.
- **No fixture exists.**
  - The contract generates only the separable class "until growth binds".
  - The selection row's control is at floor (0 of 64).
  - S2 was ruled to wait on the unit-source row.
- **Resolve:**
  - Fix the three controls above.
  - Match the twin's unit count per problem index.
  - Name the stream's precondition (a non-floor control).

### M1. Major. Section 5 is not "each step decides what the next one is"

- **Step 1 does not gate step 2.**
  - It runs on the R-STDP selection testbed; step 2 runs on the T131 reader fixture, whatever step 1 shows.
  - Its two logs separate causes A and B only. The research file gives C, D and E their own tests (forced output, mask overlap, weights at bound), and item 0 names a possible sixth cause (non-negative weights).
  - None of M2-M6 is mapped to a cause.
- **Step 3 is not a read.**
  - The block 50070 result says "Growth block 50090-50109 is 1,104 of 1,240 done on Luan's machine, queued behind the G3 guard row."
  - E2b's "was not found on any branch" and step 3's "if it exists" contradict a file in the target's own pack.
  - Step 3 is free and bears on step 2, so it should come first.
- **Step 4 has hidden dependencies.**
  - It uses "the rule chosen in step 2", with no branch for step 2 going red.
  - It needs a unit source that step 3 leaves open. With generic units, E2b predicts C is not learned.
  - Its save and fresh-process leg needs a grown-pool restore. The reservoir research says `restore_reservoir` "REFUSES any record bound to other parameters" and `join_fed_unit` "has no live caller".
  - It is not small.
- **Step 5 has no pre-written mapping from outcomes to M2-M6.**
- **Resolve:** reorder and add an outcome table before any read.

### M2. Major. Keyed branches rename gating, move the unsolved problem, and conflict with two contracts (M2, R1, Summary 4)

- **The premise is untested.** R1 says "Freezing old weights does not give this (E2: F2 on new lines, 3 of 20)".
  - No pack arm froze old rows. The family gives "-1 to the wrong answer", so old rows are depressed.
  - The signed FkK64 wording says "the old labels are overwritten".
  - A cheaper arm (drop the -1 on old rows) is missing.
- **The key needs selective units, which is the open problem of Summary 3.** On `wa` (rate-matched), `wb` and real grown units, a key fires on old items as often as on new ones. `threewx` passes only because the fixture plants C's signal. M2 therefore depends on R2 and M3, which section 5 orders after it.
- **Known gating failures are in the pack.** The selection research's Masse row says gating "needs the task identity" and alone gives "61.4% over 100 permutations". r1 lists the silent-key cost but no red for a wrong key firing.
- **Freezing cost is unanswered.** "Protected learners are about 7x slower on reused words"; "No freeze recommendation until that overlap is measured". M2 freezes every branch. Round 1 raised this (zoom-out finding 3).
- **Conflict with goal 3 and P4d.** Each problem needs its own key units, so every problem grows, including one that composition alone would solve. P4d says "Grow only while a problem's solved predicate fails".
- **Conflict with the reusable column contract.** The contract requires "shared collaborating batches must beat task-exclusive batches in held-out transfer without crossing the old-task retention bound".
  - Keys are task-exclusive by construction.
  - M2's red counts units; it does not read held-out transfer.
- **The comparator no longer exists.** "The flat rule" was r0's D4, which r1 withdrew.
- **Local rule check:** as written it propagates no gradient (active input, taught output, teaching signal). It does need a problem boundary to open a branch, and the trigger is unnamed. g1 says "A first-seen label is never the live rule".
- **Resolve:**
  - Test keys on real or `wa` units.
  - Add the no-depression arm.
  - Add a size-matched unkeyed arm.
  - Use the contract's transfer endpoint.

### M3. Major. Other mechanisms and requirements

- **M3 (learned recipes).**
  - It "keeps E6's finding (random is a strong start)", but E6's method equals its sham and harms 9 of 24. P8 item 3 gives that no attributed gain.
  - Credit from "neutering it cost a solve" is a global outer-loop signal. Under goal 5 that should be declared and put to the owner.
  - Per-unit neuter needs one re-evaluation per unit, which does not scale to goal 4.
  - The red is reachable.
- **R2.**
  - The 0.10 gap is computed on taught items with up to 64 candidates per slot.
  - With about 80 items per label, my rough estimate is that a chance gap of 0.10 is common enough to fill most slots on noise labels.
  - Add a held-out gap and a shuffled-label control.
- **M5 and R5.**
  - An item-specific veto memorises items, which is E3's failure, and grows with corrections.
  - R5 fixes "a correction never generalises" as a requirement. A teacher correcting a wrong rule wants the opposite. That is the owner's call.
- **M6 against M2.** M2 makes every new unit an address; M6 keeps only "a small always-loaded index of key units". If keys must be resident, little is cold. The index growth has no red.
- **M4.** `spiking_som.py` is described in the plan as "BMU (WTA winner)". Whether that is a global argmax or local inhibition is unchecked, since I read no code.
- **R4.** Its neuter has the same by-construction problem as B4, and a redundant code gives a false red.
- **E8's failure is dropped.** None of M1-M6 addresses composition credit assignment. Round 1's composition arm (catalyst finding 5) is gone without a stated reason.

### M4. Major. Sections 7 and 9: the five decisions

- **Decision 2** recommends "yes, as recipes that compete". That is a "no": P4d makes decision C the organising unit, and its parts are deleted only on T1-T4 red after a 10x re-test. It should ask for a waiver for the slice.
- **Decision 5** is coordination. P2 requires an A/B, not an owner ruling.
- **Decisions 1, 3 and 4** are correctly the owner's.
- **Missing from section 7:**
  - R3's limits on feed, sleep plasticity and prune (B3).
  - What happens if the presized twin ties (B2).
  - Correction semantics (R5).
  - Per-problem and per-correction growth without bound. The tail-fix draft calls such growth "the price of never-forget, which is Luan's call".
  - M3's non-local credit.
- **Decided in the doc but the owner's:**
  - The withdrawal of the reserve.
  - Section 9's amendment of the reusable column contract, which is "owner-saved 2026-09-27" yet listed under "none is a policy edit".

### M5. Major. Standard compliance

- The target never lists the owner's five goals. Goal 5 appears only as an aside on backpropagation.
- It has no non-goals and no proposed architecture.
- Section 8 has four risks and no mitigations for scale.
- Either retitle it a research plan or add those sections.

### Nits

- **E8:** "16 of 16" is 8 seeds times 2 starts. The 8 S-low runs never moved ("learning needs a firing start"). Credit assignment explains only the S-high half.
- **E7 grade:** "dev, signed" covers 0 of 64. The 51 of 64 and 3 are relayed; their source says "I ... could not re-check the 51/64 and 7x numbers".
- **Section 1 wording:** "every bounded reader tried" erases is wrong, because E.S1 does not erase.
- **E4 grade is stale:** the pack shows C and D signed the final wording.
- **Step 6:**
  - "12.8 GB card" has no source in the pack.
  - 8 bytes per synapse suits frozen wiring only.
  - The arithmetic omits the reader matrix; g1 gives about 2.6 x 10^10 weights at 10^4 labels.
- **Dropped Nit:** round 1's point that a later same-label task leaves the tail open is not in r1.

## 3. Numeric checks against the pack

| Claim | Result |
|---|---|
| E1: capacity 0 of 20; F2 and Fb 0 of 20; 160 items; Fa 20 of 20 | Matches the tail-fix draft's block 49968 table |
| E2: 20 of 20; F2 3; Fb 8; 256 lines | Matches |
| E3: 1.0 to 0.50; 0.47 both sides; different twins | Matches (0.502; 0.474 and 0.471) |
| E4: 0 of 20; drops about 0.9; held-out 1.0 to 0.02 | Matches (0.90 and 0.88) |
| E7: 0 of 64 | Matches; 51 and 3 unverified by their own source |
| E8: 16 of 16, 8 seeds | Matches, with the caveat above |
| E9: D near -0.006 | Matches plan line 1752 |
| GeNN: 4.13e6 neurons, 2.42e10 synapses | Matches the abstract |
| Scale arithmetic: 0.8 GB and 800 GB | Correct |
| E2b: block "not found on any branch" | Contradicted by the pack (1,104 of 1,240 done) |
| F1: no "G10" in the plan | 0 matches in the local checkout |

## 4. Round 1 Blockers

- **Catalyst 1** (D4 is the incumbent; no competition at the read): **PARTLY.** D4 is withdrawn and M2 adopted as a candidate, but its premise is untested, its comparator is deleted, and M1 is not distinguished from Fb.
- **Catalyst 2** (adaptive threshold against never-forget; within-batch competition): **PARTLY.** R3 and M4 take the transform, but drop the absolute threshold and the recurrence cost, and now collide with feed and sleep (B3).
- **Zoom-out 1** (central thesis contradicted by the pack): **PARTLY.** The thesis is withdrawn and E2b added, but the g1 block was not read and is misreported as not found.
- **Zoom-out 6** (missing owner decisions): **PARTLY.** In-reservoir growth and decision C are added; decision 2 is worded as a yes that means no, and five further owner-level items are missing.

## Files

- Target: D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\engine-design-review-2026-12-10.md
- Tail-fix draft (Fb, C' cell, block 49968 table): D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\pack\T131-TAIL-FIX-DESIGN-DRAFT-1206.md
- Growth-row draft (g1 cells, pre-written readings, threshold rule): D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\pack\T131-GROWTH-ROW-PREDATA-DRAFT-1206.md
- Block 50070 result (g1 block status, signed wording): D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\pack\T131-TAIL-FIX-BLOCK50070-RESULT-1210.md
- Selection research: D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\pack\selection-learning-research-2026-12-06.md
- Selection S1 result: D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\pack\g10-selection-s1-RESULT-2026-12-07.md
- Alpha learnability result: D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\pack\g10-alpha-learnability-RESULT-1206.md
- Generator contract: D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\pack\g10-generator-contract-DRAFT-2026-12-05.md
- Reservoir ruling research: D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\pack\reservoir-ruling-research-2026-12-05.md
- Plan (G3 at 1808-1860, G9 at 2032-2055): D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\PLAN-FINAL-2026-09-02.md
- Policies (P4d at 541, P8 at 899): D:\AI-project\spiking-neural-data-lake\docs\POLICIES.md
- Round 1 reports: D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\debate\round1-inventive-catalyst.md and D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\debate\round1-zoom-out.md
