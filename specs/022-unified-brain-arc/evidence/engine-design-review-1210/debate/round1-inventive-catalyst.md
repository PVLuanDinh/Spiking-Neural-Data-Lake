Independent reviewer report, debate round 1 (2026-12-10), verbatim. It reviewed draft r0.

PERSONA READ: Core Mandates (Universal Goldfish Context)

Mode: REVIEW (Stage 5, zoom-out). Read-only; nothing was run.

## Verdict

False compromises detected. Of the five tensions, the design fully resolves none: (c) is half resolved, (a), (b) and (d) are traded off rather than removed, and (e) has two rungs and one red that cannot do their job as written. Two findings are Blockers for calling section 3 "the recommended design"; they do not block the thin slice or the debate.

Where the design holds, with no false compromise:
- **Context sufficiency** passes: the objective and the reason are clear.
- **F4 and section 6 item 2** (judge growth on retention and cost) are sound.
- **D7's arithmetic** is a fixed bound, and its abstract-level source checks out (4.13e6 neurons, 24.2e9 synapses, generated static connectivity).
- **D8** correctly keeps the non-local reader as an instrument only.
- **Section 5's thin slice** is the right order.

## Review limits

- **Read in full:** the persona, the zoom-out standard, the target, POLICIES P0, P2, P3, P4b, P4d, P8 and its amendment, and all nine pack files.
- **Plan:** the G section from line 1535 through row G9 and OG1 (to line 2075), except lines 1775-1785. The "Order and limits" text after 2075 was not read.
- **Sources:** read at abstract level only. `sources/aimone-neurogenesis-2016.md` is a cookie wall with no content; the target does not cite it.
- **Not checkable:** E5 and E6 cite a "project library" that is not in the pack, so their grades are taken as stated. No reader code was read; statements about E.S1 come from the pack's own description.

## Findings

### 1. Blocker. D4 is nearly the incumbent rule, and the design has no competition between label neurons (tension a)
- **Scope:** D4, D1, section 7 risk 1.
- **Evidence:**
  - D4 calls option (a) "every reader synapse on every taught item (E.S1 and F2 today)". The tail-fix draft, section 1, says E.S1 already deposits +1 only on the taught neuron's active lines, and -1 on the wrong answer only when wrong.
  - So D4(b) differs from the reader that fails E1 mainly by dropping that -1. Its control ("rule (a) on the same lines") is close to the same rule and cannot discriminate.
  - Freezing other labels' rows does not protect old answers at the argmax. F2 on widened lines learned C and lost A and B (3 of 20 ok); Fb managed 8 of 20.
  - Section 7 concedes that if the hard case fails, "the design is not done".
  - D5 makes the hard case the normal case: compose-first means the new label writes on lines that old items fire on.
- **False compromise:** separation is placed in which weights may change, while the interference happens in who wins the read.
- **Transform (Segmentation plus Intermediary): read-shared, write-private branches with a key.**
  - Each solved problem gets its own frozen branch on its label neuron.
  - A new branch may read any existing line, which gives reuse.
  - A branch contributes only when enough of its problem's own allocated lines fire. The new units act as the address; the reused lines carry the content.
  - Plasticity stays three-factor and local to the taught branch.
- **Test:** `threewx` plus an A, B, then A+B curriculum.
  - Arms: keyed branches; flat D4; E.S1; and F2 as named, separate arms.
  - Control: keys assigned to the wrong problems.
  - Red: no gain over flat D4 on old held-out retention; or key-neuter changes nothing; or C needs as many new lines as a no-reuse arm.
- **Secondary liabilities:**
  - The key becomes a single point of failure. A held-out item whose key stays silent gets no answer, which is E3 moved into the key.
  - Branch count grows with problems per label.
  - One more threshold to hold baseline-relative under P1.

### 2. Blocker. D3's adaptive threshold contradicts never-forget, and within-batch competition contradicts D7 (tension b)
- **Scope:** D3, D7, section 7 risk 2.
- **Evidence:**
  - D3 wants a threshold "that adapts so no unit is always on or always off".
  - The growth-row draft (g1 build) requires the opposite, with a red: a line's threshold is "set once ... and never changed afterwards", and an item's code on a line is identical at every later read.
  - Adapting a threshold after a label's weights are frozen changes old items' codes under frozen weights. That is forgetting with no weight change.
  - "Within a batch only the top few units fire per item" means every batch fires on every item. Every new batch is then the hard case by construction, and active lines per answer grow with the number of batches. D7's own red (answer cost growing with total units) would fire.
- **Missing measurement:** D3's red checks active fraction and cross-label overlap only. Nothing requires held-out items of the same rule to share lines. A sparse code that passes D3 can be a per-item hash, which is E3 again.
- **Transform (Dynamics plus Preliminary Action):**
  - Critical-period thresholds: adaptive only until the batch's problem is solved, then frozen at the sleep that saves it, with the code digest recorded.
  - Competition between batches against an absolute match threshold, so a batch can be silent on an item.
  - Low fan-in conjunction units over existing selective lines (the draft's `wa` stand-in is this shape). Optionally tune the fan-in with local unsupervised plasticity during the critical period only.
- **Test:** add a within-rule overlap index to D3 (held-out same-label pairs versus cross-label pairs versus random pairs), and re-read old held-out accuracy after later batches adapt.
  - Controls: thresholds adaptive forever; within-batch top-k.
  - Red: within-rule overlap no higher than random pairing; or any old item's code digest changes after its solve; or active lines per answer rise with batch count.
- **Secondary liabilities:** a unit frozen while dead stays dead (prune has to catch it); an absolute threshold can leave an item with no active batch; behaviour near the freeze boundary is harder to predict.

### 3. Major. "Any new dimension will do" over-reads the evidence (tensions a and d)
- **Scope:** section 1 reading, D2.
- **Evidence:**
  - The growth-row draft's disclosed smoke (seed 7300): with generic, non-task-specific grown lines under both stand-ins, A and B were kept but task C was not learned (0.0). It adds that the 20 of 20 `threew` result "came from new lines that carried C's label signal alone". One seed, so only a warning.
  - The target cites E2 as the easiest case but does not carry this smoke.
  - E6's null is on one targeted method (the per-text witness) at small scale. E5's targeted-versus-sham is 3 for, 0 against, inconclusive. Under the P8 amendment that licenses "not shown", not "random is as good".
  - RanPAC and F-OAL both rest on a pre-trained frozen encoder (their abstracts). The design has none under its random expansion, and the target does not state that precondition.
- **Resolution:** downgrade the reading to "a new dimension that carries the new task's signal and is quiet on old items". Keep the block 50090-50109 result (not in the pack) as the deciding read before D2 is settled.

### 4. Major. Random units make unit-making a constant, so self-improvement has nothing to improve (tension d)
- **Scope:** D2, section 6 item 1, rung 4.
- **False compromise:** targeted needs a search and loses at scale; random scales but cannot get better. D2 takes random and parks targeted as a challenger.
- **Transform (Self-Service plus Cheap Dispensables): make the birth distribution the learned object.**
  - A unit is seed plus a small recipe: fan-in size, which batches or labels it samples from, rate target, layer.
  - Uniform random is one recipe.
  - Recipes earn credit from signals the engine already has: surviving D6's prune, and neuter charge.
  - Credit is stored in the lake. Sampling stays as cheap as random.
  - This also gives rung 4 a bounded, reversible thing to modify.
- **Test:** units grown per solved problem and prune survival, on held-out problem families at equal budget.
  - Arms: learned recipes; uniform random; credit permuted across recipes.
  - Red: learned does not beat uniform, or equals permuted credit.
- **Secondary liabilities:** the distribution can collapse (keep a uniform floor); credit is delayed to sleep and confounded with problem family; one more lake record; non-stationary behaviour.
- **Alignment gaps not listed for the owner in section 6:**
  - D1 births units inside the reservoir. The plan's G3 feed bullet says that arm "waits for the owner to ratify a growth target inside the reservoir".
  - A seeded random reserve drops decision C's map placement and kernel wiring (G7 tests T1 to T4) without saying so.

### 5. Major. D5 can pass with no knowledge transfer, and rung 2 inherits it (tensions a and e)
- **Scope:** D5, rung 2, F2.
- **Evidence:**
  - With random lines, an older brain simply has more random features than a fresh one. "Fewer units grown" then measures pool size.
  - The generator contract already ruled the look-alike out: problems made of met codes "would read zero by lookup".
  - E8 shows the one real composition route failing 16 of 16. Its own reading names credit assignment: scalar reward pays the unit whenever the majority answer is right.
  - The plan is not silent on reuse. G3's "Reusable column contract" already has an A-then-B then A+B test with a cross-batch neuter. F2 should amend that contract, not add a parallel one.
- **Resolution:**
  - Add a presized-random-library control (a fresh brain given the same count of never-taught lines) to D5.
  - Require a per-unit neuter on the reused old lines.
  - Run composition as a separate arm: feed solved problems' answers back as lines (connection 6), taught with a per-output error signal in place of scalar reward.
- **Test for the composition arm:** the alpha fixture re-run under a dated amendment on fresh seeds. Red: still fails. Control: the scalar-reward rule.
- **Secondary liabilities:** nested cold reads cost the recursive sum the alpha design already states; part changes must re-check composites.

### 6. Major. The active set has no selector, and "frozen for everyone else" needs a wiring direction (tension c)
- **Scope:** D7, D6, D1.
- **Evidence:**
  - "Only batches whose problems are in play are loaded" assumes the problem is known. Goal 1 needs an old question answered with no problem id.
  - P4b already says a miss in working memory means "not resident" and the lake must still be asked. The design does not say how.
  - The reservoir is recurrent. If old units read new ones, old codes move under frozen weights. No rule states that new units may read old but never the reverse.
  - D6's test is G6(d) unchanged. "Lines grow without bound" has no red.
  - The growth-row draft states reader memory as labels times total lines. D7's sparse-per-label claim is asserted, not tested, and compose-first widens each label's line set.
- **Transform (Intermediary plus Preliminary Action):**
  - A small always-resident index of sparse key units (the keys from finding 1) pages cold batches in by content.
  - A one-way wiring law, with a code-digest red on old lines after each join.
- **Test:** hold a resident budget below total size and ask old held-out items with no problem id.
  - Arms: index paging; all-resident twin; random paging at the same budget.
  - Red: accuracy below the all-resident twin beyond a pre-set bar; or page-in cost rises with total units; or resident lines after sleep rise without bound over a long stream.
- **Secondary liabilities:** an index false negative is functional forgetting; page-in adds latency; the index itself grows with batches; one-way wiring makes the pool layered and removes recurrence across batches.

### 7. Major. Rungs 3 and 4, and the self-reasoning red (tension e)
- **Scope:** section 4.
- **Rung 3 is too weak and near-vacuous.**
  - Choosing an order from someone else's generator is selection, not posing.
  - Under D1, problems are made independent on purpose, so order should not matter unless composition works. The red is expected to fire for reasons unrelated to the brain.
  - The contract's stream has one separable class, 44 codes, 17 generations and one EXAM draw per generation ("the selector may lock"). "Held-out problem families" do not exist yet.
  - **Transform (Inversion):** the brain proposes composites of its own solved problems; an outside scorer defines the label from the parts' answers and draws the exam. Test: cost on outside-drawn held-out composites after a self-chosen curriculum, against a random curriculum at equal teaching budget. Red: no better than random, or the proposals are solved at first read.
  - **Liabilities:** trivial or unsolvable proposals need a floor and a certificate; the author-writes-its-exam risk the contract already names.
- **Rung 4 contradicts a signed ruling and rests on nothing.**
  - The contract says a self-tuning rung "never earns 'recursive'". The target says "recursive" is earned at rung 4 by changing "a learning setting".
  - P0's record says the proposer proposes nothing.
  - One accepted setting change is tuning. Recursion needs the change to improve the making of later changes.
  - **Transform:** the modified object is finding 4's birth distribution, reusing the conveyor's KEEP and REDRAW machinery. Test: rung 2's slope across generations with recipe learning on, against a twin frozen at generation k. Red: the slopes match. Control: the permuted-credit arm.
  - **Liabilities:** needs a stream long enough to see a slope, and an A/A read first.
- **The self-reasoning red is unreachable.**
  - Under D4 and D7 the reported batches are the lines with non-zero weight to the answer. Silencing them changes the answer by construction; silencing zero-weight lines cannot.
  - Under P8 item 1 that criterion is deleted, not kept.
  - **Replacement:** the brain predicts, before the read, whether it will be right and what it would answer with batch X silenced, scored against the real neuter. Red: no better than a base-rate predictor. Control: shuffled lineage.
  - **Liability:** the self-model costs units and can be confidently wrong.

### 8. Major. Correction semantics trade the rule for the item
- **Scope:** D4, F5.
- **Evidence:** a correction "allowed to write on that item's active lines" must lower the old label on lines that, under a generalising code, other items of that rule share. E3 measured 0.47 on both sides.
- **Transform:** a correction is an allocation, not an overwrite. An item-specific exception unit vetoes the old label for that item only; the lake keeps both records.
- **Test:** same-text reversed-label re-teach. Control: correction written on shared lines. Red: the correction is not accepted, or held-out same-rule accuracy falls.
- **Secondary liabilities:** exceptions accumulate; needs an inhibitory unit under the Dale sign rule.

### 9. Nit
- **Same-label later tasks:** the allocation law is keyed on "new label or certified-unsolvable problem". The growth-row draft says a later lopsided task that reuses old labels never fires the trigger. The target should say that the tail stays open.
- **Thin slice:** it walks the easiest path. Add one reuse step and one old question asked from cold.
- **Rung numbering:** the target's rungs differ from the contract's (the contract's rung 1 is compounding). Align them before G10 becomes a row.
- **D8 at scale:** a recursive-least-squares judge cannot be the upper bound at D7 sizes. Say that it is a small-scale instrument.

## The one change that would most raise the ceiling

Split the two jobs the design asks one unit to do. Let new units be **addresses** (sparse keys that say which problem is in play) and let reused lines be **content**. Then make the recipe for producing units a learned, lake-stored distribution credited by prune survival.

That single move serves several findings at once:
- It allows reuse without the new label winning old items (finding 1).
- It gives the active set a selector (finding 6).
- It turns "random is as good as targeted" from a ceiling into the starting arm of something the brain can improve (finding 4).
- It gives rung 4 an object whose improvement can compound (finding 7).

It fails cleanly if keyed branches do not beat the flat rule on `threewx`, or if learned recipes do not beat uniform random at equal budget.

## Files

- Target: `D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\engine-design-review-2026-12-10.md`
- Strongest counter-evidence, growth-row draft: `D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\pack\T131-GROWTH-ROW-PREDATA-DRAFT-1206.md`
- Tail-fix draft: `D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\pack\T131-TAIL-FIX-DESIGN-DRAFT-1206.md`
- Generator contract: `D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\pack\g10-generator-contract-DRAFT-2026-12-05.md`
- Alpha learnability result: `D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\pack\g10-alpha-learnability-RESULT-1206.md`
- Plan (G3 reusable column contract and the reservoir growth-target ratification, lines 1842-1859): `D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\PLAN-FINAL-2026-09-02.md`
- Policies: `D:\AI-project\spiking-neural-data-lake\docs\POLICIES.md`
- Dead source: `D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\sources\aimone-neurogenesis-2016.md`
