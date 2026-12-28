# G5: the two relational readings (design r2, 2026-12-28)

For reviewers A and B. Built and switched off in `src/snn_data_lake/readout/relational_readings.py`, on batch 18 (598583180).
No fresh seed is used or asked for. The build order called both parts "not found"; that is only half right (section 1).

**Short answer.** Both readings are built, and each solves the case planted for it and fails the other one. Neither has a case for a
counted run today: a grown unit's layer still says nothing about what the unit does, and in practice the coupling never
helped a real reader and usually hurt it. So each gets an entry gate that must be met before any fresh seed, a pass mark, and a date
(2027-02-28) on which it is closed if its gate is still shut. Neither lands on main before that.

## 1. What was there before

The plan (PLAN-FINAL, G5) asks for two "relational" readings, each ablated on its own.

| reading | history |
|---|---|
| coupling learned from the reader's confusions | Built 2026-10-04 (`categorical_coupling.py`), planted checks met. Counted on 11100-11107 on the category stream: coupled minus plain +0.0021 (t 0.44), not met. Deleted at e9c8aab7f. Record: `evidence/g5-readout-variants.md`, section 3 and "Results: Part B in-brain cells". That record says the owner's requirement stays, as Part D build work on taught problems. |
| by layer (Layer 5 and 6, sign +1) | Never built. Section 5 of the same file parks it: layers are drawn by a random stream that never sees the weights, so the reading equals a random subset of the same size and its test could not fail for the right reason. |

This design does not reopen the October result. It holds for the place it was measured: a reader that keeps learning on the category stream.

"Relational" also names Part E's drift reader (Procrustes) in that file. That is another mechanism and is not touched here.

## 2. The two mechanisms

Both reuse `DeltaAdaptor`, which is `OnlineReadout("delta")`'s own rule. No new learning rule.

- **LayerReading.** Takes the units' birth records and learns and answers from the lines of units with layer 5 or 6 and sign +1 only.
  It refuses an empty set. Control, `shuffled_layers`: the layer names are shuffled among the +1 units, so size and signs stay and
  only "which units are really deep" is lost.
- **CoupledReading.** The plain reader until `hold()` (solved: its weights no longer move). After that, C[i, j] counts lessons on which
  it answered i and the teacher said j; K = (C + I) / (row sum + 1); the answer is argmax_j of sum_i softmax(scores)_i K[i, j]. Without
  counts it is the plain reader exactly. Control, mode `marg`: only the counts' totals. It refuses two-answer problems: with two
  answers there is one possible confusion, so nothing is related to anything.

The +1 is one pseudo-count of "the reader was right", chosen in October and still a P1 debt.

**Planted cases** (`tests/test_relational_readings.py`, 8 fixture seeds, 20261003-20261010):

| case | the reading | its control | plain reader |
|---|---|---|---|
| layer, answer carried by L5/L6 units: must solve (>= 0.90) | 0.95 to 0.99 | 0.62 to 0.88 | 0.96 to 0.99 |
| layer, answer carried by L2/L3 units: must fail (<= 0.50; chance 0.25) | 0.20 to 0.33 | 0.51 to 0.91 | 0.95 to 0.99 |
| coupling, every answer now looks like another one: must solve (>= 0.90) | 1.00 on all 8 | 0.00 | held 0.00, still learning 1.00 |
| coupling, two answers now look like one, told apart by a line the held reader ignores: must fail (<= 0.75; chance 0.50) | 0.42 to 0.59 | 0.42 to 0.62 | held 0.41 to 0.57, still learning 0.97 to 1.00 |

The shuffle keeps 3 to 6 of the 12 real deep units, so its score is well above chance by construction. The planted case is noisy enough
that the layer reading still beats it by section 5's line 1 (mean gap 0.20, lower limit 0.14), and a test holds that.

The planted cases show the readings can work and can fail. They say nothing about the brain. In both coupling cases a reader that
simply goes on learning also solves the problem: the coupling's only possible advantage is that it leaves the saved weights alone.

## 3. Practice (used fixture seeds 20261003-20261010; never evidence)

Every registered problem has two answers, so the four-answer problems here are made from existing texts by asking for two facts at
once. Real pool, state carried between turns. Scripts and rows: `practice/`.

**A reader that is still learning** (first version of the module, be90013e9, which counted during learning). Coupled minus plain:

| filler turns | passes | seeds | plain right | coupled minus plain | seeds better, worse |
|---|---|---|---|---|---|
| 1 | 5 | 8 | 1.000 | -0.109 | 0, 3 |
| 1 | 30 | 8 | 1.000 | 0.000 | 0, 0 |
| 16 | 30 | 8 | 0.609 | -0.168 | 2, 5 |
| 16 | 60 | 8 | 0.609 | -0.074 | 1, 6 |
| 64 | 30 | 4 | 0.547 | -0.109 | 1, 3 |

At 16 and 64 fillers the confusions are perfectly structured: only between the two answers that differ in the remembered word. The
coupling still hurts. My reading, not separately tested: a pass shows each item once, so the answer given just before a lesson leans
to what was taught last, and the counts learn "say the other one", which is wrong at the exam. That is why the coupling now
starts only at `hold()`.

**A solved reader, held, after part of its lines change** (current code; 64 lessons after the change; 8 seeds each):

| change | held reader after it | coupled minus held | coupled minus a reader that goes on learning |
|---|---|---|---|
| 25% of lines silent | 0.979 | 0.000 | 0.000 |
| 50% silent | 0.948 | -0.011 | -0.042 |
| 25% of lines swapped | 0.990 | 0.000 | 0.000 |
| 50% swapped | 0.896 | -0.011 | -0.094 |
| all lines swapped | 0.281 | +0.062 (2 better, 2 worse) | -0.531 |

A changed pool does not produce a steady relabelling, which is the one thing the coupling can repair.

**By layer**: no practice, because the answer is known beforehand. The chance that a unit is L5 or L6 with sign +1 is 0.1706, so a
brain with 9 grown units has none at all in about 19% of cases.

## 4. Entry gates (all of a reading's gates are met before any fresh seed is claimed)

**Layer.**
- L-a. G4's layer x sign prior beats its matched twin, or G9's task half credits it. Today: inconclusive (PR 162, not claimed).
- L-b. Grown units on the taught path are wired by a rule that uses the layer, and those wires change what the units do. Today:
  no. Links between column units change nothing on c1d and ii.twin (PR 235).
- L-c. The practice brains hold 81 or more grown units and at least 4 deep +1 units each. At 81 units a brain falls short of 4 in about
  0.02% of cases; at 36 units it is 12%, which is why the size is named. In a counted run a fresh brain that falls short is counted with
  its score, never replaced (with no deep unit the reading cannot answer and scores 0). Leaving a brain out after it has grown would
  be a selection.
- L-d. On used seeds SHUFFLED averages 0.90 or less. Above that a gain of 0.05 has no room, and the reading is NOT READ.

**Coupling.**
- C-a. A taught problem with three or more answers is registered. Today: none.
- C-b. On used seeds, with a pool change that really happens in a brain (units join, leave or are pruned), the coupled reading beats
  the held reader by 0.05 or more on average, with a one-sided 95% lower limit above 0, on at least 8 seeds. Today: no.

If a gate is not met, the reading is NOT READ. That is neither a pass nor a failure.

## 5. Sample size (P1) and pass marks of the later counted runs

One fresh seed is one brain; every arm of a seed sees the same texts and the same units. Score: share of held-out texts right.
All limits are one-sided 95% t limits over seeds. A reading passes only if **every** line holds, so no correction for several tests is owed.

**Layer reading passes when**
1. LAYER minus SHUFFLED (each seed: mean of 20 shuffles, within groups of equal numbers of wires; how many real deep units each shuffle kept is reported): mean >= 0.05 and lower limit > 0;
2. LAYER minus all grown units: lower limit > -0.05 (a reading that throws away the answer is no gain);
3. both planted layer cases still hold on the frozen code.

**Coupled reading passes when**
1. COUPLED minus HELD: mean >= 0.05 and lower limit > 0;
2. COUPLED minus TOTALS (`marg`): lower limit > 0;
3. COUPLED minus SHIFTED (counts from the teacher's answers shifted by half a round): lower limit > 0;
4. COUPLED minus RE-TAUGHT (a copy that goes on learning from the same lessons): lower limit > -0.05. Otherwise re-teaching does the
   job and P2 keeps that one;
5. no saved answer is lost: every taught text the held reader answered right after the change is still answered right, on every seed;
6. both planted coupling cases still hold on the frozen code.

- **effect of interest:** a true gain of 0.10 of the held-out texts. The bar on the observed mean stays 0.05.
- **n:** the smallest n, from 16 to 40, at which **all** lines pass together in at least 80% of simulated runs. The simulation redraws
  whole seeds (all arms of a seed together) from the practice rows, with line 1's gain moved to a true 0.10 and every other arm left as
  practice found it. More than 40 needed: the run is refused, not shrunk. It cannot be computed today, because the present rows show no
  gain. For line 1 alone the floor is (1.645 + 0.842) x SD / sqrt(n) <= 0.10.
- **SD today:** 0.00 to 0.24 for coupled minus held over the practice rows. The full swap is the widest: 0.22 after 64 lessons (30 seeds for line 1 alone), 0.24 after 24 (37 seeds). None for the layer reading.
- **stopping:** fixed n, read once.
- **seeds:** none claimed. The block is asked for when the gates are met.

A miss with line 1's one-sided 95% upper limit below 0.05 closes that reading for good (P8). Any other miss is INCONCLUSIVE and goes back to
A and B. Neither touches the plan's requirement on the return path (P4d).

## 6. Where they would go, and when they leave

- Since 2026-09-25 the plan makes both readings properties of the return path: which layers it reaches, which answers couple. That
  place cannot be tested today: on G9's signed pose the return path carries nothing (R1.26). A reading that passes section 5 is
  wired there next, with its own neuter test. Section 5 alone is never cited for the return path.
- Nothing in `src/` builds either class (a test holds this). `gates/dormancy_gate.py` lists the module as "wire", with the date 2027-02-28.
- **Neither is landed.** Both stay on this branch and out of every landing batch (section 7), so main gets no idle code.
- **2027-02-28:** a reading whose gates are still shut is closed with the pull request. If the gates open earlier, the counted plan is
  frozen as its own text first.
- `g5_part_d_cells.py` is not changed.

## 7. Reviewers' answers

- B, 2026-12-28 06:23Z, on r0: signs the gates with the lower limit in C-b and the short-brain rule in L-c, and the pass marks once n is
  sized for a true gain of 0.10 and the planted layer case passes line 1 itself. All four are in r1; by B's words the signature then
  holds.
- A, 2026-12-28 06:24Z, on r0: signs gates and pass marks once four points are in: room for the layer reading (L-d), a unit count for L-c,
  n from the chance that all lines pass, and INCONCLUSIVE beside the null. All four are in r2.
- Keep or delete: A would take the coupled reading out before it lands and keep the code in the pull request's history; B would keep both on
  the branch, out of every batch. Both are met by not landing it. The order to build both is met. This is a decision not to land and no
  new null result, so no re-test is owed. Gates C-a and C-b are the condition for bringing it back.
- F, on 8b57ba24c: code confirmed, three notes (shuffle overlap, non-finite scores, a weight digest), all taken in at 942531a7c.
