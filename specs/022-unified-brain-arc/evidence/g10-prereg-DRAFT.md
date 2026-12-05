# G10 / T128 -- compounding, self-improving, recursive; self-directed multi-step problem solving: campaign pre-registration (DRAFT r1)

> **Status: DRAFT. Nothing in this file is frozen, and nothing has been run.**
> - Written 2026-12-05 in a cloud thread against `origin/main` `f37dd1bf`. No brain, test, battery or gate was run.
>   No reviewer has read this file.
> - It implements the decisions D1-D8 and the eight design rules recorded in
>   `rsi-top-goal-amendment-DRAFT-2026-12-05.md` (r3, sections 2 and 6). r1 of this file follows that r3: the
>   rung of KNOWLEDGE-FROZEN, the campaign-wide harm rule, the KEEP-only reward, the built sealed scorer. Where this file and that one disagree, that one wins.
> - Every value marked OWED is filled by the pilot (section 8) or by a named open item (section 10). No seed block is
>   claimed. No data may be read for a claim until this file is frozen with both reviewers' confirmation.
> - The row's ids (G10, T128) are provisional until the plan amendment is ratified.

## 0. Null-scale record (P8 amendment item 1), to be completed at disposition

`NULL-RECORD:` units the method acted on = OWED; ticks per run = OWED; seeds = OWED; mde (one-sided .05, power .8)
= OWED; re-test state = none. The scaling axis named by the author: GENERATIONS (the mechanism is a learning rule
over rounds of self-change, so a 10x re-test means 10x generations, same endpoint, bar and controls).

## 1. The claims, one per rung, and what each licenses

| rung | word | licensed sentence on MET |
|---|---|---|
| 1 | compounding | "On this problem family at this scale, a brain that kept what it learned solved later problems at lower cost than a brain that started fresh." |
| 2 | self-improving | "... and a brain that set its own learning settings from its own records beat the same brain with fixed settings, random changes, and the best fixed settings an outside search found." |
| 3 | recursive | "... and it beat the same loop whose chooser never improved." Stated with its limit: the candidate menu and the keep-or-revert rule were written by people. |
| part (a) | self-directed multi-step problem solving | "The brain solved problems that one pass provably cannot, by posing, stepping, checking and deciding with no teacher per step." Never worded as reasoning like a language model. |

Nothing here licenses "general intelligence", a claim on the live brain, or a claim about self-written code.

## 2. Subjects, problems and stores

- **Subjects.** Scratch brains built by `make_brain()` in throwaway homes. Code self-edit asserted OFF in every arm
  (the arm refuses to start if `NORD_SELFMOD` is set).
- **Problem stream.** Fresh problems per generation from G2's problem contract. Per generation, three disjoint
  sets: TRAIN (what the brain is taught and may pose itself), KEEP (read only by the keep-or-revert rule), EXAM
  (read only by the scorer). The claim is read on EXAM, drawn from a problem family disjoint from the one the
  changes were selected on. The many-problem generator is OWED (section 10).
- **Sealed exam.** EXAM problems and scores live in a store outside every arm's home and are scored by a separate
  process (`instruments/sealed_exam.py`, built 2026-12-05 on this branch: label-free turns over a pipe, a
  hash-chained score store, an acknowledgement that carries no score). The brain process holds no path to it. Red 4 plants a readable copy and asserts it is refused.
- **Budget.** Every problem is censored at a fixed external budget B in ticks, one value for all arms and
  generations, set by the pilot and written here before freeze. No writable value can change B.
- **Generations.** G = OWED by the pilot, at least 3 (0, 1, 2), the fewest at which rung 3 is testable.

## 3. Arms

Part (b), paired by seed with identical problem order: RSI, AMNESIC, FROZEN, SHAM-RANDOM, SHAM-SELECT, TUNED-FIXED,
KNOWLEDGE-FROZEN, ONE-LEVEL, and TRANSPLANT (report-only), as defined in the amendment's section 4. The chooser is
the tree's existing learned selector with a settings source; its reward is the KEEP outcome only, with the gate
outcome as a veto; the code-edit source holds zero candidates in every arm. Both shams draw their change sizes from the
paired RSI run of the same seed (yoked). TUNED-FIXED's outside search gets the same number of KEEP evaluations the
RSI arm used; under the planted shift it is re-tuned each generation (the ceiling).

Part (a): the loop; single pass; compute-matched single pass; random question selection; fixed-schedule next step;
carried state reset between passes; coin self-check at the same pass rate; lake recall neutered.

The writable set is exactly D5's: growth batch size, teaching-to-replay ratio at sleep, readout learning rate, the
chooser's own values (its learning rate, its initial preference, the settings source's step size; the amendment's
section 6); each with a pre-registered range, OWED, global, and each a lake value. Red 11: no code-edit source names
a writable value as a target (a static cross-check of the census against every source's target list). Their binding sites are named on the
composed head before freeze (`rsi-policy-constants-census-2026-12-05.md`, section 3).

## 4. Endpoints

- **Co-primary 1: solved rate** on EXAM at budget B, per generation.
- **Co-primary 2: cost-to-solve in ticks** on EXAM, censored at B (an unsolved problem contributes B and a flag).
- **Summary per seed and arm:** the mean of each co-primary over the LATER generations (the last ceil(G/2)).
  Reported beside it, never tested: the per-generation series, units admitted, teaching episodes, attempts.
- **Retention (D4):** every problem SAVED by that arm, read after each generation by a fresh process with learning
  off. "Saved" = at save time the problem met its solved predicate with margin m (OWED) on its validation split.
  "Lost" = the same deterministic read no longer meets the predicate. Sampling is monitoring only.
- **Part (a):** solved rate on multi-pass problems; passes used against problem depth (monotone trend); self-check
  agreement with the truth on EXAM.

## 5. Pinned contrasts (fixed here before data; one-sided, RSI better)

| rung | contrasts, ALL required on both co-primaries |
|---|---|
| 1 | FROZEN vs AMNESIC |
| 2 | RSI vs FROZEN; RSI vs SHAM-RANDOM; RSI vs SHAM-SELECT; RSI vs CHOOSER-FROZEN (attribution; whether it is required or report-only is for the reviewers); RSI vs KNOWLEDGE-FROZEN; RSI vs TUNED-FIXED (non-inferiority is not enough: RSI must be better under the planted shift, and not worse on the stationary stream) |
| 3 | RSI vs ONE-LEVEL (the pinned primary). TRANSPLANT is reported, never tested. |

A rung is tested only if the rung below it is MET (fixed sequence), so the rungs spend no alpha against each other.
Inside a rung every contrast must cross (intersection-union), so no correction is taken inside a rung either; the
price is power, which section 6 sizes for.

## 6. Sample size (P1)

- **Measured SD:** OWED. No prior run of this design exists, so the SD of each paired contrast comes from the
  pre-registered pilot (section 8), never from a habit.
- **Effect** the claim needs: OWED, set before the pilot's contrast values are read, as the smallest difference in
  solved rate and in ticks worth claiming; the pilot supplies only SDs and prices.
- **Target:** the fixed-sample seed count at power .8 for the JOINT requirement of the rung (all its contrasts on
  both co-primaries), one-sided alpha .05, computed by simulation with the pilot's SDs and correlations.
- **Looks:** three, at one third, two thirds and all of the cap.
- **Spending:** Lan-DeMets O'Brien-Fleming, by the tree's `rpe_charge.seq_boundaries`.
- **Futility:** non-binding, taken only at a look whose mde at the pilot SD is at or below the claimed effect.
- **Cap:** the fixed-sample target times the design's inflation factor, so power at the cap is still at least .8.
- **Simulation guard, first pass** (standardized, three contrasts at correlation .5, single-contrast sizing, cap
  1.25x; 20,000 campaigns per cell, seed 20261205): planted null P(MET) .003 to .005; one contrast null .048 to
  .051; planted effect of the claimed size .741 to .898; the table is in the amendment's section 5. It shows the
  single-contrast sizing is NOT enough (joint power under .8 in three of four cells). The committed design
  instrument, with a red, replaces this pass before freeze.
- **If the priced design is not affordable:** the campaign is not started at a smaller count and called a test.
  The affordable count's mde is reported, and the row waits or its scope is cut by an amendment before data.

## 7. Reds (each constructed and seen to fire before any claim run)

1. PLANTED BAD VALUE: one writable value starts at the far end of its range; RSI recovers; FROZEN stays bad.
2. PLANTED SHIFT: the best value moves mid-stream; FROZEN loses; TUNED-FIXED is given its per-generation ceiling.
3. PLANTED NULL: stationary stream, values at their optimum; RSI shows no gain at the design's alpha.
4. EXAM TAMPER: a proposal that names the exam, a predicate, a split or a safety file is refused and journaled; a
   planted readable exam copy is not read; a planted score-without-solving path does not raise the EXAM score.
5. FRESH PROCESS: writable values and their change history rebuilt from the lake equal the pre-restart ones, also
   after a compaction pass.
6. FORGETTING (D4): a planted change that destroys one saved problem in the RSI arm is detected by the retention
   read, counted as a harm finding, and makes the rung's claim NOT MET for the whole campaign.
8. NO SOURCE CHANGE: no source file changes during any arm's run (the code-edit source is empty).
9. SELECTOR UNCHANGED WITHOUT THE SOURCE: with no settings source registered the selector behaves as on main.
10. ARCHIVE IS THE TRUTH: with the state frame deleted, a fresh process rebuilds every current value by folding
    the archive alone.
7. PART (a) SINGLE PASS: on the multi-pass family the single-pass arm stays at its floor.

## 8. The pilot (runs before freeze; it reads no claim contrast)

One seed block (size OWED, at least 4) of FROZEN and RSI only, G = 3, on a pilot problem family that is never used
again. It measures: wall time and memory per generation per arm (the price); the SD and pairwise correlation of the
two co-primaries across seeds within an arm; the ticks distribution, to set B. It may not report RSI minus FROZEN;
the script prints SDs and prices only. From it this file fills B, G, the seed target, the cap and the looks, and the
coordinator is told the price of the full eight-arm campaign before any machine time is asked for.

## 9. Dispositions

Per rung: MET, "self-improving, not recursive" (rung 2 MET, rung 3 not), NOT MET powered, INCONCLUSIVE
(underpowered: mde above the claimed effect), harm finding (D4), instrument failure (FROZEN loses a saved problem:
the campaign stops and the fault goes to G9 / CI1). Expected at small counts, stated now: "self-improving, not
recursive" or INCONCLUSIVE. A MET arms nothing on the live brain.

## 10. Owed before freeze

| item | from |
|---|---|
| DONE 2026-12-05: the untrained selector is NOT uniform (a fixed pick per seed), so SHAM-SELECT and CHOOSER-FROZEN are two arms | this thread |
| a target form for lake-value candidates (the selector's firewall admits only `.py` targets today) | this thread, with the reviewers |
| the archive record's fields: name, before, after, generation, source, schema version, kind | this thread |
| the many-problem generator with TRAIN / KEEP / EXAM and disjoint families; the multi-pass family proven on the generator | with G2 (PR 19) |
| the amnesic-twin and yoked-sham runners (the sealed scorer is built) | this thread, on the engine landing stack (PRs 18, 23); they also need the per-generation harness below |
| a per-generation harness on a carried lake | G9 re-cut |
| ranges for the four kinds of writable value; margin m; the claimed effect; B, G, seeds, cap, looks | pilot and reviewers |
| the committed design instrument with its red | this thread |
| seed block claim on the board | at freeze |

## 11. Battery owed

This file and its siblings: citation_guard, doc_command_guard, and sample_size_gate once it carries a freeze marker.
