# G10 / T128 -- compounding, self-improving, recursive; self-directed multi-step problem solving: campaign pre-registration (DRAFT r6)

> **Status: DRAFT. Nothing in this file is frozen, and nothing has been run.**
> - Written 2026-12-05 in a cloud thread against `origin/main` `f37dd1bf`. No brain, test, battery or gate was run.
>   No reviewer has read this file.
> - It implements the decisions D1-D8 and the eight design rules recorded in
>   `rsi-top-goal-amendment-DRAFT-2026-12-05.md` (r3, sections 2 and 6). r1 of this file follows that r3: the
>   rung of KNOWLEDGE-FROZEN, the campaign-wide harm rule, the KEEP-only reward, the built sealed scorer. Where this file and that one disagree, that one wins.
> - **r2 (2026-12-05)** folds both reviewers' CHALLENGE of r1 at `d8277630` (relayed 09:02Z and 09:03Z). Items
>   marked PROPOSED are the author's answers to those challenges and are NOT ruled: the cost unit (section 4; in the
>   reviewers' round 2), the claim stream (section 5), the rule for B (section 2).
> - **r3 (2026-12-05)** folds the reviewers' round 2 (amendment r4, section 2a): arm set, two chooser values, cost
>   in presentations with B in ticks, sentences reworded. Still PROPOSED: the rule for B (section 2).
> - **r4 (2026-12-05)** folds what both reviewers AGREED on r2 (relayed 09:13Z): claim stream, rule for B, the
>   scorer's stable-solve rule, killed sittings, stale text. The compute limit followed in r5.
> - **r5 (2026-12-05)** folds the compute limit as DECIDED at 09:14Z (amendment r4.2, section 2a).
> - **r6 (2026-12-05)** folds both reviewers' conditions on `d4bacb7` (relayed 09:27Z) and two findings from the
>   arm runners built on a fixture (section 3a). The findings are OPEN for the reviewers.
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
| 1 | compounding | "On this problem family at this scale, a brain that kept what it learned solved later problems from fewer presentations, within the same compute budget, than a brain that started fresh." |
| 2 | self-improving | "... and a brain that set its own learning settings from its own records beat the same brain with fixed settings, with randomly chosen changes, with a selector whose weights stopped learning after generation 0, and with the best single fixed settings an outside search found, when the best settings were made to change mid-stream." |
| 3 | recursive | "... and it beat the same loop whose chooser never improved." Stated with its limit: the candidate menu and the keep-or-revert rule were written by people. |
| part (a) | self-directed multi-step problem solving | "The brain solved problems that one pass provably cannot, by posing, stepping, checking and deciding with no teacher per step." Never worded as reasoning like a language model. |

Nothing here licenses "general intelligence", a claim on the live brain, or a claim about self-written code.

## 2. Subjects, problems and stores

- **Subjects.** Scratch brains built by `make_brain()` in throwaway homes. Code self-edit asserted OFF in every arm
  (the arm refuses to start if `NORD_SELFMOD` is set).
- **Problem stream.** Fresh problems per generation from G2's problem contract. Every problem id is used in ONE
  generation only: the engine draws a grown unit's candidate from (seed, problem id, the problem's own birth
  ordinal) (PR 18, `9416996a`), so paired arms draw identical candidates only while a problem's own prior births
  match, and a carried brain that had already grown units for a reused problem id would diverge from its twin. Per generation, three disjoint
  sets: TRAIN (what the brain is taught and may pose itself), KEEP (read only by the keep-or-revert rule), EXAM
  (read only by the scorer). The claim is read on EXAM, drawn from a problem family disjoint from the one the
  changes were selected on. The many-problem generator is OWED (section 10).
- **Sealed exam.** EXAM problems and scores live in a store outside every arm's home. Three processes
  (`instruments/sealed_exam.py`, r2 of 2026-12-05): a driver spawns the scorer and the brain and relays between
  their pipes; the brain is handed nothing else; the seed reaches the scorer on its stdin, never a command line.
  The scorer writes an "opened" row before the first turn; the first sitting counts and a repeat (tag, problem,
  seed, split) is refused; the driver records the row count and head digest in the campaign record and the analysis
  checks both.
- **What a sitting is (AGREED by both reviewers in round 1, 09:06Z; the read split is learning-off under contract
  rule B12, with state unchanged before and after it).** Cost-to-solve is the cost of LEARNING a new problem, so the
  sitting must teach: each round is one teach epoch (labels on the wire) and one label-free read, judged by the
  scorer. To keep the exam out of the arm, the sitting runs on a COPY of the arm's home made by the driver after the
  generation's save, and the copy is discarded when the sitting ends. So: learning is on inside the sitting, equal
  across arms; nothing the brain learns or infers from the exam (including the stop that reveals it was solved)
  reaches the arm's lake, its chooser or the next generation. Price: one home copy per sitting, which grows with
  the lake; the pilot prices it.
- **Budget (DECIDED).** B is a hard limit in TICKS, fixed, one value for all arms and generations, counted by
  harness code inside the brain's process, outside the writable set, sleep replay steps included; a sitting past B
  is censored. No writable value can change B or name its counter. **The counter does not exist yet: the tick
  budget is NOT enforced, and no claim run can start until it is** (section 10). The scorer keeps its own fixed
  presentation cap; an unsolved problem is censored at that cap.
- **Compute guard (DECIDED).** On what ticks cannot see: units admitted per sitting, and the examinee's CPU time
  measured by the driver. Each has a margin pinned before data from the pilot's seed-to-seed spread of that
  reading (never from a difference between arms). The two arms of a seed run interleaved on the same machine. A
  breach = INCONCLUSIVE "bought with compute", final for the rung. Ticks per presentation are printed only.
  CPU time is read at the sitting's first turn and at its end, so boot on the lake copy (which grows with the
  lake) is separated from the sitting's own cost. The reading does not cover child processes, and the tree has a
  growth backend that runs only in a child: a G10 arm asserts in-process growth, and a sitting whose examinee has
  any child process at its end is flagged and its guard reading is void (red built).
- **Teaching has a tick price.** Teaching is not a brain tick in the engine today, so the generation driver
  (draft PR 40, `instruments/engine_generation.py`) charges each taught episode `teach_ticks` against B. That
  value is OWED here, pinned before the pilot's B is read.
- **Rule for B (AGREED by both reviewers).** The pilot runs with a loose cap. B = the 0.90 quantile over ALL pilot
  sittings, pooled over both arms and all generations, an unsolved sitting counted at the loose cap. If the
  quantile sits at the cap, the family is too hard and is CHANGED before freeze; B is never stretched. Problem
  families are matched in difficulty by the generator's settings, which are pinned with the family. The 0.90 is
  authored and pinned here.
- **What "solved" means in a sitting (reviewer A).** Not the first solved read (a first-passage test favours
  noisy settings, so a higher readout learning rate could score as improvement). Solved = the problem contract's
  `solves_stably` (solved at each of the last 10 epoch-end reads, a fresh read index per epoch) plus one
  confirming read of the `future` split. Presentations are counted to where the stable run began. Built.
- **A killed sitting** (an "opened" row with no "closed" row) makes that seed VOID for every arm; it is counted
  and never retaken. One exam store per run, one scorer at a time. The store is disjoint from the arm's home AND
  from the copied home. Limit stated: the seal is that the brain is never told the path or the seed.
- **What the exam measures.** Its positive control is a rote memoriser, so it measures how fast a problem is
  LEARNED. No licensed sentence speaks of generalisation.
- **Generations.** G is set by the pilot from the chooser-exercised precondition (section 5): the smallest G at
  which the median pilot seed shows the pinned number of kept changes to a chooser value. No floor is asserted
  here; three generations is too few at a selector learning rate of 0.02 (reviewer A).

## 3. Arms

Part (b), paired by seed with identical problem order: RSI, AMNESIC, FROZEN, SHAM-SELECT, TUNED-FIXED,
KNOWLEDGE-FROZEN, ONE-LEVEL; report-only: TRANSPLANT and TUNED-PER-GENERATION. Definitions are the amendment's
section 4. The chooser is the tree's existing learned selector with a settings source; its reward is the KEEP
outcome only, with the gate outcome as a veto; the code-edit source holds zero candidates in every arm.
- **SHAM-SELECT** draws proposals uniformly at random, same keep-or-revert rule, sizes yoked to the paired RSI run.
- **KNOWLEDGE-FROZEN**: the selector's weights are frozen after generation 0's outcome is applied. If the priced
  design shows its seed-to-seed spread sets the seed count, it moves to report-only by a dated amendment before
  freeze and the rung 2 sentence drops its clause (written now, before data).
- SHAM-RANDOM (no keep-or-revert) is report-only (a dated change to design rule 3, both reviewers), and is
  dropped if the pilot prices it high.
- **TUNED-FIXED (deciding)** is ONE tuning: an outside search picks one fixed set of values before generation 0,
  with as many KEEP evaluations as the paired RSI run used in total, and it never changes.
- **TUNED-PER-GENERATION (report-only ceiling)** re-tunes every generation with the same per-generation KEEP
  evaluations. It is never a required contrast; it is reported as the share of the FROZEN-to-ceiling gap that RSI
  closed.

Part (a): the loop; single pass; compute-matched single pass; random question selection; fixed-schedule next step;
carried state reset between passes; coin self-check at the same pass rate; lake recall neutered.

The writable set is exactly D5's: growth batch size, teaching-to-replay ratio at sleep, readout learning rate, the
chooser's own two values (its learning rate and the settings source's step size; the amendment's
section 2a); each with a pre-registered range, OWED, global, and each a lake value. The ranges for the step size and
the selector's learning rate exclude zero; ranges are authored numbers pinned before data, outside the writable set. Red 11: no code-edit source names
a writable value as a target (a static cross-check of the census against every source's target list). Their binding sites are named on the
composed head before freeze (`rsi-policy-constants-census-2026-12-05.md`, section 3).

## 3a. Two findings from the arm runners on a fixture (OPEN for the reviewers; no brain was run)

`instruments/g10_arms.py` runs every part (b) arm over a binder; today only a FIXTURE binder exists (one setting
with a planted best value that moves). Two things show there already, before any engine:

1. **A same-generation keep rule cannot judge a change to the chooser's own values.** Such a change does nothing
   to that generation's KEEP problems. If "no worse" counts as kept, these changes are kept for free, earn reward,
   and the greedy selector alternates between them for ever (seen: step size up, down, up, ...). If only a strict
   gain counts, they are always rolled back, the selector learns to avoid them, and RSI behaves exactly as
   ONE-LEVEL, so rung 3 has nothing to test. **Recommended:** brain settings keep the strict same-generation rule;
   a change to a chooser value is judged over a WINDOW of the next W generations (kept iff the loop's kept-rate
   over those W beats its kept-rate over the W before the change), W pinned before data, one chooser-value trial
   open at a time. This costs generations, and G must be sized for it. Alternative: drop rung 3 from this
   campaign and say so.
2. **Lock-in has a length.** After the planted shift the greedy selector kept proposing the move that used to
   work until its rolled-back count matched its earlier kept run (fixture: 12 kept generations before the shift,
   first kept change 13 generations after it). So the "generations to adapt" between the shift and the summary
   window (section 5) must be at least the longest kept run the pilot sees, or the window measures the lag.

## 4. Endpoints

- **Co-primary 1: presentations until solved** on EXAM: taught presentations the scorer served before the first
  solved read. The scorer counts it; the brain cannot write it. An unsolved problem is censored at the
  scorer's fixed presentation cap, with a flag.
- **Co-primary 2: solved rate** on EXAM within the tick budget B, per generation. Required reading (signed by both reviewers): presentations BETTER and solved rate NO WORSE
  by the margin d (OWED, pinned before data), because at a ceiling solved rate cannot be better.
- Reported beside them, never tested: ticks and units admitted.
- **Summary per seed and arm:** the mean of each endpoint over the LATER generations (the last ceil(G/2)).
  Reported beside it, never tested: the per-generation series, units admitted, teaching episodes, attempts.
- **Retention (D4):** every problem SAVED by that arm, read after each generation by a fresh process with learning
  off. "Saved" = at save time the problem met its solved predicate with margin m (OWED) on its validation split.
  "Lost" = the same deterministic read no longer meets the predicate. Sampling is monitoring only.
- **Part (a):** solved rate on multi-pass problems; passes used against problem depth (monotone trend); self-check
  agreement with the truth on EXAM.

## 5. Pinned contrasts (fixed here before data; one-sided, RSI better)

**The claim stream (AGREED by both reviewers).** One stream: the PLANTED-SHIFT stream, on which the best values of
the writable settings move at a pinned generation. On a stationary stream one tuned fixed value wins by construction
(the project's L8 record), so the stationary stream is red 3 only and carries no claim; RSI vs TUNED-FIXED on it is
reported beside red 3, untested. The rung 2 sentence ends "... when the best settings were made to change
mid-stream".
- TUNED-FIXED is the strongest SINGLE setting: tuned over the whole stream, the generations after the shift
  included.
- Generator check before data: the best fixed value before the shift and after it differ by at least a pinned
  amount (OWED), or the stream carries no shift worth the name and is rebuilt.
- The shift generation is pinned relative to the summary window (the later generations), with a stated number of
  generations to adapt (OWED) between the shift and the window's start.

| rung | contrasts: ALL must be better on presentations AND no worse on solved rate by d |
|---|---|
| 1 | FROZEN vs AMNESIC |
| 2 | RSI vs FROZEN; RSI vs SHAM-SELECT; RSI vs KNOWLEDGE-FROZEN; RSI vs TUNED-FIXED (the one fixed tuning) |
| 3 | RSI vs ONE-LEVEL (the pinned primary). TRANSPLANT and TUNED-PER-GENERATION are reported, never tested. |

A rung is tested only if the rung below it is MET (fixed sequence), so the rungs spend no alpha against each other.
Inside a rung every contrast must cross AT THE SAME LOOK (intersection-union), so no correction is taken inside a
rung either; the price is power, which section 6 sizes for.

**Chooser-exercised precondition (reviewer A).** Rungs 2 and 3 are read only if, in the RSI arm, (i) the selector's
weights have moved off uniform by at least the pinned spread w (OWED), and for rung 3 also (ii) at least k (OWED)
changes to a chooser value were kept. If not, the rung is INCONCLUSIVE ("the chooser was not exercised"), never a
null. The pilot measures both without reading a contrast.

## 6. Sample size (P1)

- **Measured SD:** OWED. No prior run of this design exists. The pilot (section 8) measures ONE paired-difference
  SD, RSI minus FROZEN, per endpoint. **Assumption stated before the pilot:** every other contrast (the shams,
  KNOWLEDGE-FROZEN, TUNED-FIXED, ONE-LEVEL, FROZEN minus AMNESIC) borrows that SD until its own is measured; the
  design uses the upper 80% confidence bound of the pilot SD, not its point value; at look 1 each contrast's own
  SD is reported, and a contrast whose SD exceeds the borrowed bound makes its rung INCONCLUSIVE at that cap
  rather than re-sized after data.
- **Effect** the claim needs: OWED, set before the pilot's contrast values are read, as the smallest difference in
  solved rate and in presentations worth claiming; the pilot supplies only SDs and prices.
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
  instrument, with a red, replaces this pass: `instruments/g10_design.py` (built; contrasts cross on BOTH
  endpoints at the same look). Its bare run is arithmetic on assumed standardized inputs, never a result.
  Its power is an UPPER BOUND: it simulates neither the compute guard nor the chooser-exercised precondition,
  each of which can only turn a MET into INCONCLUSIVE; and its solved-rate slack (0.5 SD) is an assumption the
  pilot replaces. Its example cap (51 seeds for a four-contrast rung) rests on those assumed inputs.
- **If the priced design is not affordable:** the campaign is not started at a smaller count and called a test.
  The affordable count's mde is reported, and the row waits or its scope is cut by an amendment before data.

## 7. Reds (each constructed and seen to fire before any claim run)

1. PLANTED BAD VALUE: one writable value starts at the far end of its range; RSI recovers; FROZEN stays bad.
2. PLANTED SHIFT: the best value moves mid-stream; FROZEN loses; TUNED-FIXED (one tuning) loses ground after it.
3. PLANTED NULL: stationary stream, values at their optimum; RSI shows no gain at the design's alpha.
4. EXAM TAMPER: a proposal that names the exam, a predicate, a split or a safety file is refused and journaled; a
   planted readable exam copy is not read; a planted score-without-solving path does not raise the EXAM score.
5. FRESH PROCESS: writable values and their change history rebuilt from the lake equal the pre-restart ones, also
   after a compaction pass.
6. FORGETTING (D4): a planted change that destroys one saved problem in the RSI arm is detected by the retention
   read, counted as a harm finding, and makes rungs 2 and 3 NOT MET for the whole campaign. Rung 1 (FROZEN vs
   AMNESIC, no RSI arm) stands.
7. PART (a) SINGLE PASS: on the multi-pass family the single-pass arm stays at its floor.
8. NO SOURCE CHANGE: no source file changes during any arm's run (the code-edit source is empty).
9. SELECTOR UNCHANGED WITHOUT THE SOURCE: with no settings source registered the selector behaves as on main.
10. ARCHIVE IS THE TRUTH: with the state frame deleted, a fresh process rebuilds every current value by folding
    the archive alone.
11. NO TWO WRITERS: no code-edit source names a writable value as a target (static cross-check of the census
    against every source's target list).
12. SEALED SITTING (built, fire in `tests/test_sealed_exam.py`): store inside the home; home not given; tampered
    row; dropped tail against the driver's receipt; repeat sitting; a label on a read turn; presentation cap passed.
13. EXAM STAYS OUT OF THE ARM: after a sitting, the arm's lake and chooser are byte-identical to before it.
14. SETTING TARGET FORM (built, `tests/test_selfbuild_setting_kind.py`): a setting name outside the closed list;
    a setting with a path target; a code candidate with a setting target; a value outside its pinned range; with
    no settings source the candidate list is main's; the code firewall's refusals unchanged with settings present.
15. TICK BUDGET (owed with the counter): a brain that under-reports its ticks is still stopped at B; no setting
    names the counter; a planted high replay ratio hits B and is censored.
16. SETTING NEVER REACHES CODE (built): a setting carrying an edit function is refused by the selector, and the
    code-apply loop refuses any setting.

## 8. The pilot (runs before freeze; it reads no claim contrast)

**Order (reviewer B): the pilot's PRICE line comes first.** Before more is built on the claim runners, the pilot
prints what one generation of one arm costs on the owner's machine, and the price of the whole campaign at the
design instrument's cap; if that price is not affordable the scope is cut by amendment before anything else.

One seed block (size OWED, at least 8; four gives too loose an SD) of FROZEN and RSI only, on a pilot problem family
that is never used again, for a pilot generation count long enough to see kept chooser-value changes (start 8,
extend once if none). It measures: wall time, memory and home-copy time per generation per arm (the price); the SD
of the PAIRED difference RSI minus FROZEN per endpoint, printed without its mean; the taught-presentation
distribution, to set B by section 2's rule; the selector's weight spread and the count of kept chooser-value
changes per generation, to set G, w and k; menu coverage, run lengths per candidate and distinct candidates tried (the selector is greedy:
lock-in is an expected failure). It may not report RSI minus FROZEN; the script prints SDs, counts and
prices only. From it this file fills B, G, the seed target, the cap and the looks, and the coordinator is told the
price of the full campaign before any machine time is asked for.

## 9. Dispositions

Per rung: MET, "self-improving, not recursive" (rung 2 MET, rung 3 not), NOT MET powered, INCONCLUSIVE
(underpowered: mde above the claimed effect), INCONCLUSIVE ("the chooser was not exercised"; "bought with compute", final for the rung), harm finding (D4: rungs 2 and 3 NOT MET, rung 1 stands), instrument failure (FROZEN loses a saved problem:
the campaign stops and the fault goes to G9 / CI1). Expected at small counts, stated now: "self-improving, not
recursive" or INCONCLUSIVE. A MET arms nothing on the live brain.

## 10. Owed before freeze

| item | from |
|---|---|
| DONE 2026-12-05: the untrained selector is NOT uniform (a fixed pick per seed); round 2: SHAM-SELECT = uniform random, the fixed-pick arm dropped | both reviewers |
| nothing is PROPOSED-and-unruled as of r5 | both reviewers |
| the driver that copies an arm's home for a sitting and discards it, with red 13 | this thread, on the generation harness (`engine_generation.py`, the G5 thread) |
| DONE 2026-12-05: candidate kind "setting" with its reds (ranges still unpinned, so none is legal) | this thread |
| the tick counter that enforces B, harness code in the brain's process (red 15). BLOCKS every claim run | the generation harness (`engine_generation.py`, the G5 thread) |
| RULE on section 3a: the keep rule for a chooser value (window W) or dropping rung 3; the adapt gap from the lock-in length | both reviewers |
| `teach_ticks`: the tick price of one taught episode | this thread, with the generation driver's owner |
| the engine binder for `g10_arms` (keep-or-revert on KEEP problems under two settings) and the sitting adapter (`sealed_exam.take` over the generation driver, on a discarded home copy) | this thread, once draft PR 40 binds (it waits on one-grower T6) |
| DONE 2026-12-05: the driver reads the examinee's CPU seconds at the end of each sitting (`sealed_exam.administer`, through psutil, so it works on the owner's Windows machine; the examinee's own child processes are not counted). OWED: units admitted per sitting, and both margins from the pilot's spread | this thread, with the pilot |
| DONE 2026-12-05 on scratch lakes: the settings source and the archive rows (name, before, after, generation, source, schema, kind) in `infra/brain_native_selfbuild.py`; the fold is the only reader, no cache frame yet; the real lake is refused in code | this thread |
| a cache for the settings fold (today it reads the whole archive per listing); REQUIRED before any long run | this thread |
| the binding sites: where the brain READS each setting from the fold (census section 3), on the composed head | this thread |
| the many-problem generator with TRAIN / KEEP / EXAM and disjoint families; the multi-pass family proven on the generator | with G2 (PR 19) |
| the amnesic-twin and yoked-sham runners (the sealed scorer is built) | this thread, on the engine landing stack (PRs 18, 23); they also need the per-generation harness below |
| a per-generation harness on a carried lake | G9 re-cut |
| the shift: its generation, the adapt gap, the pinned before/after difference of the best fixed value | pilot and reviewers |
| ranges for the four kinds of writable value; margins m, d; spread w and count k; the claimed effect; B, G, seeds, cap, looks | pilot and reviewers |
| DONE 2026-12-05: the design instrument `instruments/g10_design.py` (joint sizing by simulation; null control; red: single-contrast sizing under-powers). Its inputs (effect, margin, correlations) are still OWED by the pilot | this thread |
| seed block claim on the board | at freeze |

## 11. Battery owed (this branch; no battery has been run on it)

- Docs: citation_guard, doc_command_guard, and sample_size_gate once this file carries a freeze marker.
- Tests added, run green only in the cloud environment, never in a battery: `tests/test_sealed_exam.py`,
  `tests/test_selfbuild_setting_kind.py`, `tests/test_selfbuild_selector_untrained.py`, `tests/test_g10_design.py`,
  `tests/test_g10_arms.py`. Re-run with them: `tests/test_p4b_sidecar_migration.py`, `tests/test_selfbuild_route.py`
  (the selector's load path and the code-apply loop were touched).
- Self-checks: `instruments.sealed_exam`, `instruments.g10_design`, `instruments.g10_arms`,
  `infra.brain_native_selfbuild`, `infra.self_build_loop`.
- EXPECTED RED until the composed head carries the ratchet retirement (commit `e16e6fbe`, approved by the owner on
  2026-12-02, not on this base or on the landing head): `gates/native_ratchet.py` counts numpy files and
  `instruments/g10_design.py` is the 88th (baseline 87). Not worked around.
- On composing over the landing stack: `sealed_exam.py` imports `instruments.taught_problems` (main's path); the
  stack under draft PR 40 has it at `readout.taught_problems`.
