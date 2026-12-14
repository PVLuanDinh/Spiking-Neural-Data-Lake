Independent reviewer report, debate round 1 (2026-12-10), verbatim. It reviewed draft r0.

PERSONA READ: Core Mandates (Universal Goldfish Context)

Mode: REVIEW. Verdict: the target does NOT pass the Zoom-Out Standard as written. Context sufficiency (section 0 of the standard) is met; the failures are root-problem focus, evidence fidelity, reuse, and scope. The central reading ("any new dimension will do, random is as good as chosen") is contradicted by the target's own pack, and the design quietly needs three owner-reserved decisions it does not list.

## Review coverage and limits

- Read in full: persona, standard, target, all 9 pack files, POLICIES.md sections P0, P2, P3, P4b, P4c amendment, P4d, P8 and its amendment, plan G workstream header plus rows G0-G9 (lines 1535-2056).
- Sources: fly, GeNN, RanPAC, AOCIL, DSD-SNN, PS-SNN, IMGEP, DGM read at abstract level (that is all the saved pages hold; GeNN is paywalled, abstract only). `aimone-neurogenesis-2016.md` was not read and is not cited by the target.
- Code search limit: the local checkout is behind origin/main (the pack says so, and `make_reservoir`, `join_fed_unit` and `widen` do not appear under `D:\AI-project\spiking-neural-data-lake\src`). Reuse findings rest on plan and pack text plus a partial `src` grep. I do not conclude any component is absent.
- E rows checked against the pack or plan: E1, E2, E3, E4, E7, E8, E9, E10. E5 and E6 could not be checked (no file supplied).

## E-row check results

| Row | Result |
|---|---|
| E1 | Numbers match (capacity 0/20; three-task 0/20 for F2 and Fb). The universal wording is wrong, see finding 2. |
| E2 | Number matches (20 of 20) and the "easiest case" caveat is present. Omits a contradicting smoke read, see finding 1. |
| E3 | Matches (1.0 to 0.502 held-out; 0.474 / 0.471 on the reversal). Not stated: the held-out read was on the old twin, the correction read on the new twin. |
| E4 | Smoke numbers match (0.09 and 0.095, seed 7300). The "block result is relayed as signed" is not in the pack; the pack says the FkK64 read "is running". Unverifiable. |
| E5, E6 | Unverifiable. Cited to "project library"; no file in `pack/`. These are the only "signed, counted" rows. |
| E7 | Matches (0 of 64; signed A+B). Omits the file's own floor caveat, see finding 4. |
| E8 | Matches (16 of 16 FAIL, 8 seeds). Omits the file's closing label, see finding 4. |
| E9 | Misattributed, see finding 5. |
| E10 | Loosely attributed, see finding 5. |

## Findings

### 1. Blocker: the central thesis is contradicted by the pack (Summary 1 and 4, section 1 "Reading E1, E2, E5 and E6 together", D1, D2)

The target says: "Where that dimension comes from (a widened reader, a grown unit, a random pool birth) matters much less than that it exists."

The pack says the opposite for the reader this design is built on. `pack/T131-GROWTH-ROW-PREDATA-DRAFT-1206.md`, g1 build, disclosed smoke:
- "A and B kept (1.0), held-out A kept (1.0), but **task C not learned (0.0) under either stand-in**. On one seed, E.S1 + growth with lines that are not task-specific behaves like E.S1 on shared lines (it never learns C). The planted `threew` result (20/20) came from new lines that carried C's label signal alone."

So E2's 20 of 20 came from lines that had the answer planted on them ("Its 256 new lines carry a planted C/D block (0.8 / 0.2), and A and B items read 0 there"). Generic new lines, which is what D2 recommends, scored 0.0 on the one read that exists. The same file pre-wrote the reading: "If inters fails, generic grown lines add no usable capacity on this fixture, and what makes a line task-specific is the join rule's job."

Also omitted from E2: with the same new lines, "F2 and Fb do this on only 3 and 8 of 20". New lines are not sufficient; the reader rule decides.

The g1 block (seeds 50090-50109, 880 runs, estimated 6-8 hours on 2026-12-06) would settle this. It is not in the pack and the target, dated four days later, does not mention it.

Resolve: read the g1 block result and put it in the table. Until then Summary 1 and D2's "random" recommendation cannot stand; state D2 as open, with "lines must carry task signal" as the competing hypothesis.

### 2. Major: the root cause may be the reader rule, not shared lines (E1, F3, D1)

- E1 says "no reader both learns a new task and keeps the old ones". The pack says "no reader in this family", and Fa passed the three-task bar on shared lines: "three-task bar (>= 18) | **20: PASS** (buffer 560)". Fa fails for other reasons (it memorises items, cannot take a correction, unbounded store). The universal claim is false as written.
- E.S1 "cannot learn task C even interleaved" because of its own rule. `pack/T131-TAIL-FIX-DESIGN-DRAFT-1206.md`: "`RSTDPNeuron.reward` ... adds lr x d x e with no clip and no w_max, so E.S1's surplus +1 deposits grow without bound", and "the same margin that makes the tail also blocks new labels". The smoke also shows E0 "never learns C' (0.0) even with its own planted block, interleaved".
- Task C in the judged cell is "memorizing 160 randomly labelled items on shared pool lines". That is a capacity test on noise, not a new-problem test.

A design that adds lines around an unbounded-margin rule is a workaround under the standard's "Workarounds vs. Structural Fixes". Resolve: add an arm that fixes the rule first (a weight bound plus a margin rule between F2 and E.S1) on the structured C' cell, before any allocation law is adopted.

### 3. Major: D4's "new" rule is close to the incumbent, and the pack withdrew the freeze recommendation (D4)

- D4 describes option (a) as "every reader synapse on every taught item (E.S1 and F2 today)". The pack describes E.S1 as: it "gives the taught label's neuron a +1 deposit on its active lines on EVERY teaching presentation, right or wrong, and a -1 to the wrong answer only when wrong." That is already active-lines-to-taught-label, plus one -1 term. The target misdescribes the baseline its recommendation is measured against, and D4's own control ("rule (a) on the same lines") is then nearly the method.
- `pack/selection-learning-research-2026-12-06.md` says: "freezing has a measured cost here: protected learners are about 7x slower on reused words", and "No freeze recommendation until that overlap is measured (section 6, cause D)". D4 recommends freezing without citing or answering this.

Resolve: state exactly what D4(b) changes relative to `SpikingInteractionLearner.interact` (drop the -1? gate the +1?), and run the cause-D overlap measurement before recommending a freeze.

### 4. Major: composition evidence is read more strongly than the files allow, and the diagnosis step is skipped (E7, E8, D3, D5, F8)

- E7: "Selection has nothing to select from." The result file says the read "sits at a floor: 'no movement' here cannot separate 'the arm does not help' from 'nothing on this path can solve within the loop's stop'". The research file in the same pack reports "candidate units that could solve a new problem exist in 51 of 64 runs, but the rule uses them in only 3". Those two do not agree, and the target does not reconcile them.
- E8 omits the file's last line: "LABEL (2026-12-06, eligibility row r1): pre-fix (stale return trace)... It stands as a reading of the code as it was, until re-read on the fixed port." It also omits the stated cause: "credit assignment: the third factor rewards the unit's firing whenever the READ is right".
- The research file names five candidate causes (A to E) and says "they need to be told apart before any mechanism is chosen", with one measurement as the first step: "log per-unit eligibility and the split of each weight change into covariance and mean-reward terms". D3 and D5 choose a mechanism (sparse competition) that addresses cause A only. D5 composes by the same local rule that E8 shows failing on credit assignment, and says nothing on that.

Resolve: make the five-cause measurement the first step of section 5, ahead of D3. It is cheaper than any design row and decides whether sparsity is the fix.

### 5. Major: E9 and E10 misstate the plan

- E9: "Carried reservoir state does not help on the live stream (D near -0.006)." The plan's note is G1(b)'s pool selection result: "winner g1 LSM ...; live D near -0.006 for every candidate, inside band_D; ... G1(c) next (S 31)". The carried-versus-settled primary is G1(c), and the plan adds "G1(b)'s candidate comparison did not show live D sensitive to a carrying defect". That is an insensitive instrument on a selection run, not a measured "does not help". F9 builds on it.
- E10: cited to "plan G3". The plan says "G3 does NOT discharge L2's re-proposal debt" and "L2 asked for something different: a stream where growth SUBSTITUTES for learning that would have sufficed". L2's null is about a different question from the one F4 uses it for.
- Summary 3: "Every result so far says it will tie." No cited result compares growth with a presized twin on these fixtures. E5 is growth versus no growth (8 of 8 versus 0 of 8) and targeted versus sham (inconclusive). The P8 amendment also requires a null to name its scale before it is leaned on.

Resolve: regrade E9 as "selection-run observation, primary not yet read", restate E10 with L2's scope, and soften Summary 3 to "untested against a presized twin".

### 6. Blocker: section 6 lists two owner decisions; the design needs at least three more (section 6, D1, D2, D7)

- **Growth inside the reservoir.** D1: "a batch of k units is born in the reservoir through the join path". Plan G3: that arm "waits for the owner to ratify a growth target inside the reservoir (POLICIES P4d...)". `pack/engine-structure-2026-09-25.md` section 5 lists "a growth target INSIDE the reservoir" as open for the owner.
- **Owner decision C.** P4d: growth adds batches "where error builds up"; "wiring follows rules (layer target × distance kernel × shared-partner bonus), not a copied diagram". D2 and D7 replace this with random units whose wiring "come[s] from its seed and unit index". A part of decision C is deleted only when its deciding test (G7 T1-T4) reds. The target mentions none of this.
- **Who grows.** The diagram's connection 1 is "Brain -> New neuron(s)" and connection 2 is "Neurons is fed into the Reservoir". D1 claims to read "connections 1, 2 and 4 read literally" while having units born in the reservoir. That is not the literal reading.

The target then says "Everything else above is a plan-row proposal that the reviewers and Luan's standing delegation can settle." That is wrong for these three. Resolve: add them to section 6 with options.

### 7. Major: D7 collapses the engine's own control, and is premature (D7, section 6 item 1)

- D7: "This is where growth and a presized network become the same object." P4d's engine-works criterion requires "a control that is not the engine (a presized growth-OFF twin at the same neuron budget; random growth)". If growth is "allocating the next index of a generated reserve", the engine and its control are one object and the red is no longer reachable. P8 item 1: a criterion with no reachable red is "deleted, not weakened". The decision brief's T1 already says "A presized network matching both means growth itself earns nothing." Section 6 item 2 says the change "removes nothing"; it removes the control.
- Scale design before anything works at N = 256 is premature optimisation under the standard. The pack shows the join path has no live caller and `restore_reservoir` "REFUSES any record bound to other parameters, so it breaks the day growth lands". The target cites "the P4d carriers rule already requires exact rebuild" as if the rebuild existed for grown pools.
- The "active set" has no retrieval rule. Old batches are "cold in the lake". Nothing says how an old problem's input finds and loads its batches, which is goal 1's second half ("still answers old problems") and P4b's "the durable store must still be asked before the brain reports that it does not remember".
- GeNN supports frozen procedural connectivity only (abstract: "connectivity and synaptic weights are generated 'on the fly'"). It says nothing on plastic synapses or on growth.

Resolve: cut D7 to the one cost-measurement row and a named dead-end check (no dense labels-by-lines matrix). Move the reserve idea to an owner question worded honestly: "a presized random reservoir with lazy activation".

### 8. Major: section 2's gap list overstates what the plan lacks (F2, F4, F5, F3)

- F2 ("Compose-first is not in the plan... exists only in thread text"). Plan G3 has a certificate-gated loop ("grow only while the certificate still fires on the augmented code, otherwise attempt again") and a reusable column contract: "later tasks may reuse it" and "On A-then-B followed by an A+B composition task, shared collaborating batches must beat task-exclusive batches in held-out transfer without crossing the old-task retention bound". D5(c) is largely that arm. The same contract cuts against Summary 4's "frozen for everyone else": the plan requires shared batches to beat task-exclusive ones.
- F4 and Summary 3 ("no row measures those against the right control"). G3 has "A sequential A-then-B curriculum ... learning OFF during evaluation" with arms "presized frozen features; presized features SELECTED at the same search budget; targeted growth; random growth; a sham expansion". G6(e) judges "old/rare-task retention, stability and cost after restore". P4d says "judged by held-out retention and cost". What is true is narrower: G9 itself has no retention endpoint.
- F5 ("Never-forget is specified as durability only"). G6(d): "Red: a fresh process cannot re-solve a saved problem without regrowth or new teaching." G9: a fresh process "recalls the problem and answers it". Behavioural recall of the same problem is specified. What is missing is retention after later problems, and the correction rule.
- F3 claims D1 gives "One mechanism (P2)". P2: "Count the survivors: if two implementations of the same job are still reachable when you are done, it was not a merge", and it requires an A/B first. D1 keeps "Grown units inside the readout (G3's present form)" as an arm, and the incumbent `growth/neurogenesis_engine.py` (P0's "ONE grower") is not mentioned. D1 names a preferred mechanism; it does not merge anything.
- F1 holds on my check: zero matches for "G10" or "recursive self" in the plan. Note P0 already carries a self-building-code avenue (`infra/self_build_loop.SelfBuildLoop.run`), so the avenue has an owner even if the ladder has no row.

Resolve: rewrite F2, F4, F5 as amendments to named existing arms, and drop the proposed rows that duplicate them.

### 9. Major: the thin slice leaves out half the engine it claims to exercise (section 5, F7)

Section 5: the slice "shows which of the six connections is the weak one". Its steps contain no brain network, no connection 3 (transport), and no connection 6 (return path). P4d requires "named brain neurons consume the readout's return, and their own output changes when it is neutered". What the slice builds is a random feature layer with a local reader and a save step. It is also described as "row G9 at minimum size", while G9 "runs last, after G1(c), G3, G5 and G6".

The slice is the best idea in the document. Resolve: name it honestly as a reader-and-reservoir slice covering connections 2 and 4 (and 1 only if the brain grows the units), and state which connections it cannot inform.

### 10. Major: section 4's ladder is over-built ahead of its first rung (section 4, section 8)

- Rungs 3 and 4 rest on abstracts from systems unlike this one. DGM uses "a foundation model to create a new, interesting, version of the sampled agent"; the target itself notes "Today that loop proposes nothing". IMGEP is goal exploration in robots.
- Rung 2 depends on D5, which depends on D3, which depends on the unread cause measurement (finding 4). The generator contract says of the current stream: "It never earns 'recursive'" and "'Compounding' and rung 1 proper wait for a stream whose classes need growth".
- The self-reasoning test reduces "self-reasoning" to lineage reporting plus a silencing check. That is P8 attribution, which is already owed. It should not be presented as meeting the owner's top goal.

Resolve: put G10 in the plan as one row with rungs 1 and 2 specified and rungs 3 and 4 named as placeholders with no design.

### 11. Major: D3 proposes a new mechanism where incumbents exist (D3, section 8 "A sparsity requirement")

D3 asks for competition with "a threshold that adapts so no unit is always on or always off". The local tree already has `D:\AI-project\spiking-neural-data-lake\src\snn_data_lake\plasticity\intrinsic_plasticity.py` (`IntrinsicPlasticity`) and `D:\AI-project\spiking-neural-data-lake\src\snn_data_lake\plasticity\homeostatic_plasticity_stack.py` (`_IntrinsicPlasticity`, `_HomeostaticScaling`). The plan names `inhibitory_stdp` as "live on the tick" and `reasoning/spiking_som.py` as a "competitive map; BMU (WTA winner)" to be adopted for G5. Under P2 a new sparsifier beside these is a P2 event. Also, the g1 stand-in (a) was already a rate-matched thresholded line, and it did not learn C on the smoke seed.

Resolve: D3 names the incumbent it adopts or merges, and why the g1 stand-in's failure does not already answer it.

### 12. Major: the literature paragraph hides how those systems got their features (section 1, last paragraph)

- RanPAC: the title is "Random Projections and Pre-trained Models"; the random layer sits "between the pre-trained model's feature representations and output head". AOCIL: "Cooperating with a pre-trained frozen encoder". Both depend on a backbone trained by backpropagation, which goal 5 forbids. The target cites them for "Random expansion followed by a simple readout gives no-forgetting" with no such caveat.
- DSD-SNN credits "the overlapping shared structure" and working "without the separate sub-network mask for each task", which leans away from per-problem frozen lines.
- Only abstracts were saved for the fly and GeNN papers.

They are graded "lit", which is right, but "Published work says the same thing in the same order" overstates it. Resolve: add the pre-trained-backbone caveat and say abstracts only.

### 13. Nit: D2 adopts the sham as the method and carries a 37.5% harm rate

E6 as cited: method 23 of 24, sham 23 of 24, "Harm on 9 of 24 seeds", guard row "still running". Under P8 item 3, a method equal to its sham has no attributed gain. D2 recommends it before the guard reads. Order it after.

### 14. Nit: evidence base is off main and mostly dev or smoke

The target is honest about this in section 7 ("This review ran no experiment"). The Summary is not: items 1 and 3 read as settled. E5 and E6 should be copied into `pack/` or marked "not supplied".

### 15. Nit: altitude

D7's bytes-per-synapse table and D1's "feed-column zero-pad law" detail are below design-note altitude. F10 (a stale status line) does not belong in an engine design.

## Is there a simpler design?

Yes, and it is mostly ordering, not new parts:
1. Run the five-cause measurement (per-unit eligibility, covariance split) on the existing testbed.
2. Fix the reader rule's unbounded margin and read it on the structured C' cell, shared lines, with and without new lines.
3. Read the g1 block that already ran.
4. Only then choose between "new lines" and "better rule", and build the honest two-connection slice.
5. Add one G10 row (rungs 1-2), one G9 retention endpoint, one cost row. Nothing else in section 8.

That serves goals 1, 3 and 5 directly, defers goal 4 until there is something to scale, and does not need the owner to redefine growth.

## Strongest counter-argument to the whole design

By its own D7, "growth and a presized network become the same object". Combined with D2 (units are random, not designed for the problem) and the g1 smoke (generic new lines learned nothing; only lines with the answer planted on them worked), the recommended design is a presized random reservoir with a per-label local readout and lazy activation. That is the control arm P4d and the decision brief set up to test the engine against ("A presized network matching both means growth itself earns nothing"), renamed as the engine. If it works, it shows the owner's grow-to-solve loop is not needed; if it fails, it fails for the reason the pack already recorded, that what makes a line useful is task signal, which this design gives no mechanism to produce. Either way it does not test the engine the owner drew, and it should be put to the owner in those words before any plan row is written.

Files:
- Target: D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\engine-design-review-2026-12-10.md
- Policy: D:\AI-project\spiking-neural-data-lake\docs\POLICIES.md
- Plan: D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\PLAN-FINAL-2026-09-02.md
- Pack: D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\pack\
- Sources: D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\sources\
