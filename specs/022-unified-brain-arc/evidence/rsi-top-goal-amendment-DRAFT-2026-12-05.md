# G10 -- compounding, self-improving, recursive; and self-directed multi-step problem solving: top-goal amendment (DRAFT r4.3)

> **Status: DRAFT r3 amendment. UNCERTIFIED. NOT TO MERGE. No pre-registration is frozen and no brain has been run.**
> - r0 = commit `688ba2cb`, written 2026-12-05 statically against `origin/main` `f37dd1bf`.
> - **r2 records as DECIDED (2026-12-05) the eight questions and the design rules of section 2.** Basis: both cloud
>   reviewers' round 1 and round 2 with joint texts, relayed to this thread by the coordinator at 08:46Z and 08:47Z,
>   under the owner's two rule messages (section 0, 08:39Z and 08:47Z). This thread did not read the reviewers'
>   texts directly; the decisions are written from the coordinator's relay and cite it.
> - **r3 (2026-12-05)** folds both reviewers' read of r2 at `0534dcbc` and their agreed ruling on author findings
>   F1-F4, relayed by the coordinator at 08:54Z: three text fixes (D4, D6, section 10) and section 6 rewritten from
>   "not decided" to the ruling with its conditions.
> - **r3.3 (2026-12-05)** folds both reviewers' read of r3.1 at `d8277630` (relayed 09:02Z and 09:03Z): SHAM-SELECT
>   as one arm (superseded: section 2a makes it uniform random). A later relay (09:06Z, round 1 on r3.2) says
>   both reviewers now lean back to two arms, so the ARM SET IS OPEN in their round 2 (section 6, F1); ranges for
>   the chooser's values exclude zero; D6's superseded sentence is cut. Design rule 1's cost unit has an open
>   proposal (section 2, rule 1 note).
> - **r4 (2026-12-05)** records the reviewers' ROUND 2 on the arm set, the chooser's values, the cost and the target
>   form as DECIDED (both signed after arguing the other side; relayed 09:09Z): section 2a. Where an older
>   paragraph below disagrees with section 2a, section 2a wins.
> - "Decided" here means the plan's direction. It freezes no number: every bar, seed count and generation count is
>   OWED by the pilot and by the G10 pre-registration, which gets its own review and freeze.
> - Research record: `rsi-research-rounds-2026-12-05.md`. Constant census: `rsi-policy-constants-census-2026-12-05.md`.
> - It edits no frozen file. Section 9 lists the files ratification would touch.
> - The five brainstem files are not touched and are outside everything this amendment lets the brain change.

## 0. The owner's words (2026-12-05, verbatim, in the project chat)

- 08:35Z: "The brain grows and become more intelligent, an Artificial Intelligence capable of performing Recursive
  Self Improvement and can be work towards Artificial General Intelligence by never forgetting"
- 08:36Z: "Apply the recursive part to the SNDL Engine plan right now and make it the most important goal"
- 08:37Z: "The brain must be able to reason with itself like how you are reasoning"
- 08:39Z: "Run multiple research round using /webgrab skill and multiple debate rounds if work is ever stuck, I approve
  of all decisions as recommended that has been run through those rounds"
- 08:47Z: "I don't need to review anything, everything is approved as recommended long as changes have been through
  review and debate rounds"

Only these five lines are the owner's. Wording drafted by a session does not become the owner's text by passing a
debate. Still the owner's own yes each time, whatever a debate concludes: push or merge to main; any restart or
migration of the live brain or the real lake; arming self-change on the live brain; the five brainstem files;
deleting data.

## 1. What the tree already says, and the gap

- **P0 names the purpose:** "The brain must autonomously improve itself, by every available avenue", with its guard:
  growth is not improvement until something measurably gets better (`docs/POLICIES.md`, P0).
- **The engine plan stops one level below.** The deciding path ends at G9: grow on demand, solve, sleep, save, and a
  fresh process recalls with no regrowth. No row tests that the brain gets better AT learning because of its own
  results, and no row tests the brain working a problem over several self-directed steps.
- **The learning policy is hand-set.** `growth/growth_loop.py` carries `A_MAX = 3` ("a disclosed session call") and
  `k_max = 3`; the census counts 492 numeric literals across 66 files in the five learning directories.

## 2. DECIDED 2026-12-05 (two debate rounds, both reviewers; owner's rule of 08:39Z and 08:47Z)

**D1. Three rungs, each with its own word.** A higher word is never used for a lower rung.

| rung | word | claim | must beat |
|---|---|---|---|
| 1 | **compounding** | the brain gets cheaper at new problems because of what it kept | an AMNESIC twin that starts fresh each generation |
| 2 | **self-improving** (self-tuning) | the loop sets a short list of its own learning settings from its own records | FROZEN, both yoked shams, and TUNED-FIXED under a planted shift |
| 3 | **recursive** | used only if rung 2 holds and the loop also beats the twin whose chooser never improves. A MET rung 3 is worded: "the brain's chooser learned to order and tune an authored menu" (r3, F4) | ONE-LEVEL, on a contrast pinned before data (KNOWLEDGE-FROZEN is pinned to rung 2 by the r3 ruling, section 6) |

Self-written code is a later rung, not planned here. *Losing position: r0's self-set learning policy as the
headline "recursive" claim.*

**D2. Engine done.** A MET G9 closes the engine, as ruled 2026-10-29. G10 is the top-priority arc after it. "Most
important goal" sets priority; it does not redefine done. *Losing: r0's "G9 and G10 both MET".*

**D3. Reasoning with itself.** Build the self-directed loop and report it as **self-directed multi-step problem
solving**, with a random-question arm, a fixed-schedule arm and a compute-matched single pass. It is NOT reported as
meeting "like how you are reasoning". Inner speech (reasoning in a language the brain produces and reads back)
stays a stated direction with no row. *Losing: reporting the loop as "reasons with itself".*

**D4. Forgetting: none tolerated.** "Saved" is fixed at save time with a pre-registered margin. "Lost" is a
deterministic read by a fresh process with learning off. A loss in the loop arm that FROZEN keeps is a harm
finding: a harm finding in ANY generation makes the rung's claim NOT MET for the whole campaign, and it is counted
(r3, reviewer B: "that generation NOT MET" would let a campaign drop its bad generations). A loss in FROZEN too is an engine fault: the campaign stops
as an instrument failure and the fault goes to G9 / CI1. Sampling is monitoring only, never the claim's read.
Forgetting is read per arm. *Losing: r0's "VOID the generation".*

**D5. The writable set: bounded global values first.**

| in | out |
|---|---|
| growth batch size | the growth budget multiplier, the attempt count, the three-budget limit, `k_max` |
| teaching-to-replay ratio at sleep | the prune threshold |
| readout learning rate | any owner-ruled constant |
| the chooser's own TWO values: the selector's learning rate and the settings source's step size (r4; `_W0` dropped) | the exam; the safety files |

*Losing: r0's longer per-region list.*

*Clarified 2026-12-11 (design thread round-8 question; both reviewers confirmed with folds): no change to the decided
in/out lists.* One more OUT row: **the reservoir's own settings (membrane time constants, delays, spectral radius,
wiring density, pool plasticity rates): OUT.** They set the code every reader keys on, so one change moves the read
of every saved problem at once (P4b). OUT means the chooser does not write the value; the pool's existing
plasticity, D3's adaptive threshold included, keeps running under its own rules and reds, and that is not a D5
move. Pool size N (new units joining the reservoir) is growth, governed by P4d and the 2026-10-29 owner target
(uncapped, paced by budget); it is not a D5 setting and "wiring density" does not cover it. Joining needs its own
dated amendment after rung 3, with: (a) P1's reach over them ruled; (b) a registered range per value, degenerate
ends excluded (A's note: take the ends from measured reads where they exist, e.g. the weight-scale read, 1.5 ran
away and 0.8125 was stable, and name the source per value); (c) a pre-data rule that a change is kept only on zero
loss in D4's full read of every saved problem, or through a re-encode path that is first shown at zero loss on a
copy by the same full read before the keep; each proposal costs O(saved problems), so the amendment names the
scale cost (millions of saved problems; P1); (d) one value per sleep under part (b)'s keep/revert rule; (e) reds
for an out-of-range value and for a code-edit source naming one; (f) live arming is the owner's own yes (D6).
Owner-ruled reservoir choices (the every-tick reservoir, the widening grid) are already OUT as owner-ruled
constants.

**D6. Code self-edit.** No code change now. Every G10 arm asserts it OFF. **Closed 2026-12-05 by both reviewers'
rule (relayed 08:55Z):** every number in the writable set lives in the lake (moving the two selector constants
there is an ordinary build step, not a self-edit); no code-edit source may name any of them as a target; a static
red cross-checks the writable-set census against every source's target list; in G10 arms only the settings source
exists. What stays open is only the live arming. Arming on the live brain is always the owner's own yes.

**D7. P0.** No amendment now. Amend when the G10 pre-registration is frozen and its reds are counted, in text the
owner approves word for word. *Losing: amend now.*

**D8. Older lines.** One dated note on the plan's "Not claimed: reasoning", keeping "Not claimed" as its first words
and scoped to the multi-step loop. `docs/SELF_IMPROVEMENT_RESEARCH.md`'s "CANNOT mean: open-ended recursive
self-improvement" is untouched; it stays true. *Losing: both lines become targets.*

**Design rules, signed by both reviewers.**
1. One primary cost: presentations until solved, counted by the scorer (r4; was ticks). The budget B stays in ticks, fixed and external, counted outside the brain. Solved rate co-primary.
2. TUNED-FIXED is a deciding arm, with a per-generation tuned ceiling under the planted shift.
3. Two shams, one with and one without keep-or-revert, their change sizes yoked to the paired loop run.
4. Keep-or-revert decisions and the claim are read on disjoint problems each generation.
5. The exam is scored by a separate process from a sealed store.
6. The pilot sets the generation count and prices all arms before any claim run or any priority on the machine.
7. Expect "self-improving, not recursive" or INCONCLUSIVE at small counts, and say so before the run.
8. A MET on scratch brains arms nothing on the live brain.

## 2a. Round 2, DECIDED 2026-12-05 (both reviewers signed after swapping sides; relayed 09:09Z)

**Arms.** Rung 2's required contrasts: FROZEN, SHAM-SELECT, TUNED-FIXED, KNOWLEDGE-FROZEN. Rung 3: ONE-LEVEL only.
- SHAM-SELECT = uniformly random proposals, same keep-or-revert rule, sizes yoked to the paired RSI run.
- KNOWLEDGE-FROZEN := the selector's weights are frozen after generation 0's outcome is applied. The rung 2 sentence
  describes it as "a selector whose weights stopped learning after generation 0", never as frozen knowledge in
  general. Written now, before data (reviewer B): if the priced design shows this arm's seed-to-seed spread sets
  the seed count, it moves to report-only by a dated amendment before freeze and the rung 2 sentence drops the
  words that depend on it.
- The untrained fixed-pick arm (r3.2's CHOOSER-FROZEN) is DROPPED: report-only still costs runs (reviewer A).
- TUNED-FIXED = ONE fixed tuning; a fair required contrast only because the claim stream carries the planted shift.
  The per-generation re-tuned ceiling is reported, never required.
- *Losing:* the never-learning arm report-only from the start; one arm serving both readings (r3.3).

**The chooser's values are two.** `_SELECT_LR` and the settings source's step size; ONE-LEVEL fixes those two.
`_W0` is DROPPED from the writable set: it is used only when the weights are built and as the default for an id
with no weight, the G10 menu is closed, so changing it later does nothing, and re-basing untried candidates would
be a new mechanism (reviewer A, from the code). Step size: lower bound above zero, upper bound below the full
range, changes by a fixed factor, all pinned before data. *Losing: `_W0` stays, with a re-base rule (reviewer B).*

**Cost and compute (DECIDED 09:14Z, both signed after crossing sides).**
1. Primary cost = presentations until solved, counted by the scorer. The scorer keeps its own FIXED presentation
   cap; an unsolved problem is censored at that cap (never at a count taken from another arm).
2. Hard budget B in TICKS, counted by harness code inside the brain's process, outside the writable set, sleep
   replay included; a sitting past B is censored. Reds: no setting names the counter; a planted high replay ratio
   hits the budget and is censored; a brain that under-reports is still stopped. **Until that counter exists the
   tick budget is NOT enforced and no claim run can start.**
3. A guard only on what ticks cannot see: units admitted per sitting, and the examinee's CPU time measured by the
   driver, each with a pinned margin; a breach = INCONCLUSIVE "bought with compute", final for the rung. The two
   arms of a seed run interleaved on the same machine; both margins are pinned before data from the pilot's
   seed-to-seed spread of those readings, never from a difference between arms. Ticks per presentation are
   printed, report-only.
4. The licensed sentence says "from fewer presentations within the same compute budget", never "at lower cost".
Contrast reading (both signed): presentations better AND solved rate no worse by d, d pinned before data.
*Losing: ticks as the primary cost; a guard with no hard budget (reviewer A); a hard budget alone (reviewer B).*

**Design rule 3, dated change (2026-12-05, both signed).** "Two shams" becomes: SHAM-SELECT is required;
SHAM-RANDOM is report-only, and is dropped if the pilot prices it high.

**The "setting" kind may not reach the code path (reviewer A's condition before any range is pinned).** A setting
skips `_forbidden`, so it must never carry an edit function: one that does is refused by the selector, and the
code-apply loop refuses any setting outright. Both reds are built.

**Rung 3's arms and lock-in (DECIDED 09:36Z, both reviewers, three rounds; a dated pre-freeze change).** Rung 2
is read on the loop whose chooser values are fixed (LOOP). The loop that also changes its chooser values
(TWO-LEVEL) is used only for rung 3, against LOOP and against a chooser-level sham; a chooser-value change is a
windowed trial judged by cost on the KEEP problems. Lock-in is met first by pinning the selector's starting
learning rate from the affordable adapt gap; a leak of selector weights toward their start is a fallback that
enters only by dated amendment, with the owner told. Full text and losing positions: the G10 pre-registration
draft, section 3a. Where this file's arm table says RSI and ONE-LEVEL, read TWO-LEVEL and LOOP.

**Exploration.** The selector stays greedy and that is reported; the pilot prints menu coverage, run lengths per
candidate and distinct candidates tried; lock-in is an expected failure; RSI losing to SHAM-SELECT is a real NOT
MET. Exploration enters only by a dated amendment before freeze (its rate may become a chooser value then).

**Target form.** Kind "setting": a name from the closed code-held list, a value inside its pinned range; five reds
(name outside the list; path target; code candidate with a setting target; no settings source = main's list; the
code firewall's refusals unchanged with settings present). BUILT on this branch in
`infra/brain_native_selfbuild.py` (`_SETTINGS`, every range unpinned, so no setting is legal yet) with
`tests/test_selfbuild_setting_kind.py`.

**Exam.** Each sitting runs on a discarded copy of the arm's home; the read split is learning-off.

**Still the owner's own yes each time:** registering a settings source on the live brain; the first such write on
the real lake; arming self-change on the live brain. The first settings row on the real lake is also a ONE-WAY DOOR
(reviewer B): an older build would read that row as the selector's weights, so the live brain cannot be rolled
back cleanly after it. The owner is told this in the same ask.

From the G9 re-cut review, carried here: candidate keys are unique across passes on one lake (ledger batch or unit
id); G10 rounds are not G9 campaigns and spend none of G9's alpha series; G9's budget should also be a fixed
external value.

## 3. The row (text for ratification; ids provisional until freeze)

- **G10 / T141 (renumbered 2026-12-14 from T128, which `main` gave to CI-IN on 2026-12-01) -- compounding, self-improving, recursive; and self-directed multi-step problem solving (THE
  TOP-PRIORITY ARC AFTER G9; owner 2026-12-05).** Scratch brains only (throwaway homes, never the live lake). A
  stream of problems drawn fresh per generation from G2's contract.
  - **Part (a), self-directed multi-step problem solving.** The brain picks a question from its own records, works on
    it over a budgeted number of internal passes with carried state and lake recall, checks each intermediate result
    against something it can compute itself, and chooses the next step: answer, another pass, grow, ask for teaching,
    or propose a policy change. No outside teacher drives a step. Every pass and decision is a lake record.
  - **Part (b), self-change.** At sleep the chooser proposes ONE change to ONE value in the writable set (D5). It is
    tried on the next generation's fresh problems and kept or reverted by a rule fixed before data. Old values stay
    in the lake; a revert is a new record and may target any recorded value.
  - Budget, forgetting, the sealed exam, code self-edit off: as decided in section 2.

## 4. Arms, endpoints, reds, dispositions

**Endpoints.** Co-primary: solved rate within the fixed tick budget, and presentations until solved (section 2a). Units admitted, teaching
episodes and attempts are reported beside the cost, never summed into it. Retention: every saved problem, per arm.

**Part (b) arms, paired by seed, same problems in the same order.**

| arm | what it is | rung |
|---|---|---|
| RSI | the full loop | all |
| AMNESIC | a fresh brain each generation | 1 |
| FROZEN | every writable value fixed at generation 0 | 2; also the forgetting reference (D4) |
| SHAM-RANDOM | random direction, no keep-or-revert, sizes yoked to the paired RSI run | 2 |
| SHAM-SELECT | uniformly random proposals with the same keep-or-revert rule, sizes yoked to the paired RSI run (round 2, section 2a) | 2 |
| TUNED-FIXED | ONE fixed tuning from an outside search at the same evaluation budget. The per-generation re-tune is a reported ceiling, never required | 2, deciding |
| KNOWLEDGE-FROZEN | the selector's weights are frozen after generation 0's outcome is applied; self-change continues | 2: is the chooser's learning what helps |
| ONE-LEVEL | the selector's weights learn; its two learning-rule values (learning rate, step size) are fixed at generation 0 | 3, the pinned contrast |
| TRANSPLANT (secondary, report-only) | the generation-k selector placed in a fresh generation-0 brain against the generation-0 selector there | 3, report only |

**Part (a) arms.** The loop; a single pass (the reachable red: problems built so one pass provably fails, shown on
the generator first); a compute-matched single pass; random question selection; a fixed-schedule next step; carried
state reset between passes; the self-check replaced by a coin of the same pass rate; lake recall neutered.
Endpoints: solved rate; passes used rising with problem depth; the self-check's agreement with the truth on
problems it never read.

**Reds, constructed before any claim run.** (1) Planted bad value: the loop recovers, FROZEN stays bad. (2) Planted
shift: FROZEN loses; TUNED-FIXED gets its per-generation ceiling. (3) Planted null: no gain shown at the design's
alpha. (4) Exam tamper: a proposal touching the exam or a safety file is refused and journaled; a planted way to
raise the score without solving does not raise the claim's score. (5) Fresh process: writable values and their
history rebuilt from the lake equal the pre-restart ones, also after a compaction pass. (6) Forgetting, per D4.

**Dispositions, per rung.** MET only when the rung's contrasts cross their boundaries, D4 holds and its reds have
fired; credited at the measured scale only (P8 null-scale amendment). Rung 2 without rung 3 is reported as
"self-improving, not recursive". Underpowered is INCONCLUSIVE. A null follows P8 with its NULL-RECORD and the one
10x re-test on the generations axis; it deletes this row's implementation, never the goal (P0's avenue list is a
build list).

## 5. Sample size (P1): design arithmetic so far

This amendment runs no campaign. The measured SD, the effect, the target, the looks, the spending function, the
futility bound and the cap are owned by `g10-prereg-DRAFT.md` section 6 and are OWED there by its pilot. What
follows is the first standardized pass.

Three paired contrasts sharing the RSI arm (correlation .5 assumed), all required at the same look, one-sided .05,
Lan-DeMets O'Brien-Fleming boundaries from the tree's own `rpe_charge.seq_boundaries`, three looks, cap 1.25x the
single-contrast fixed sample; 20,000 simulated campaigns per cell, RNG seed 20261205. Run once in a cloud
environment from an uncommitted script; the committed instrument is owed with the pre-registration.

| effect / SD | single-contrast n | cap | P(MET), no effect | P(MET), one contrast null | P(MET), effect as claimed | P(MET), effect 1.25x |
|---|---|---|---|---|---|---|
| 0.5 | 27 | 34 | .004 | .050 | .741 | .928 |
| 0.8 | 12 | 15 | .005 | .048 | .766 | .941 |
| 1.0 | 8 | 10 | .004 | .050 | .755 | .931 |
| 1.5 | 5 | 7 | .003 | .051 | .898 | .986 |

Reading: requiring every contrast holds the false-positive rate at .05 with no multiplicity correction, but a
sample sized for one contrast gives joint power below .8 in three of four rows. The pre-registration sizes on the
JOINT requirement per rung. Rung 2 has five contrasts and rung 3 one, so the gap is wider than this table
shows. One seed here is a whole multi-generation run of eight arms, so the pilot's price per run decides what
effect the machine can afford to detect (design rule 6).

## 6. Author findings F1-F4: RULED 2026-12-05 by both reviewers (relayed 08:54Z), with conditions

**F1. Extend the existing chooser. AGREED.** `infra/brain_native_selfbuild.py` already selects which self-change
to try with weights learned by the brain's own three-factor rule, persisted in the lake under `_T_SELFBUILD`; its
menu holds zero candidates on main. G10 uses this selector and builds no second proposer (P2). Conditions:
1. **Reward comes from the KEEP problems, never the EXAM.** The scorer returns only the KEEP outcome to the
   chooser; the gate outcome stays a veto. (r2's "a reward from the sealed scorer" broke design rules 4 and 5.)
2. **The rungs, pinned.** The selector's learned weights are its KNOWLEDGE: rung 2, tested by KNOWLEDGE-FROZEN.
   D5's "the chooser's own three values" are its LEARNING-RULE values. **Proposed final list, read from the code
   (r3.1, for both reviewers to confirm; "three" was r0's guess, never decided):**
   (i) `_SELECT_LR` (0.02), the selector's three-factor learning rate;
   (ii) `_W0` (0.1), the initial preference of an untried candidate (reviewer A: weak; it only affects untried
   candidates and may show no effect on a small menu, and the claim says so);
   (iii) NEW, the settings source's step size: how far one proposal moves a value, as a fraction of that value's
   registered range (reviewer B: this is D5's meaning; it is stored in the lake).
   Not a fourth: the selector's cell takes trace constants (`tau_e` and the STDP windows) but this path never uses
   them, because it writes a one-hot eligibility minus its mean directly; so reviewer A's "a trace or decay constant
   if one exists" finds none in use. OUT: `_FUTILE_LIMIT` (3), a circuit breaker, never writable, on the same side
   as the exam and the safety files (both reviewers); the reward polarities and the [0, 1] weight clip, fixed.
   ONE-LEVEL = weights learn, those three fixed at generation 0. Rung 3 = the brain also
   changes those three and beats ONE-LEVEL. Reviewer A asked for a CHOOSER-FROZEN arm; reviewer B noted a selector
   with no experience picks at random, which is SHAM-SELECT. r3 resolved them as one arm on the condition
   that the selector at `_W0` with learning off is exactly uniform over the menu. **CHECKED 2026-12-05 (r3.2): it
   is not.** `propose` is a pure function of the selector's seed and the menu: with equal weights the order is the
   blast radius, then a hash of (seed, id), so it returns the SAME candidate on every call until an outcome moves a
   weight (`tests/test_selfbuild_selector_untrained.py`, run in the cloud environment). r3.2 split the arms in
   two on that finding. **Ruled one arm on r3.1, then SUPERSEDED by round 2 (section 2a): SHAM-SELECT is uniform random and the fixed-pick arm is dropped.** The r3.1 text follows for the record: SHAM-SELECT is the real selector with
   learning off, sizes yoked; "random proposals" is dropped from its row; the check is "learning off moves no
   weight" (a fourth test in that file). Conditions on the chooser's values (both reviewers): the registered ranges
   for the step size and `_SELECT_LR` exclude zero (a zero step lets the loop switch itself off); registered ranges
   are authored numbers, pinned before data, and outside the writable set. The step size's upper bound is below the
   full range and it changes by a fixed factor.
   **09:06Z, round 1 on r3.2 (provisional; round 2 running on the arm set and the cost unit).** Both reviewers now
   lean to r3.2's two arms. AGREED in that round: (a) the selector stays greedy, no exploration mechanism now;
   lock-in on the first rewarded pick is an EXPECTED failure, stated here before any run; RSI losing to SHAM-SELECT
   is a real NOT MET; exploration could enter only by a dated amendment before freeze; the pilot prints menu
   coverage, run lengths per candidate and distinct candidates tried. (b) `_forbidden` stays untouched; a settings
   candidate is an explicit kind "setting" whose target is a NAME in a closed code-held list (the writable-set
   census) with a value inside its pinned range; anything else is refused and journaled. Reds: a setting name
   outside the census; a setting with a path target; a code candidate with a setting target; with no settings
   source the candidate list equals main's; the code firewall's refusals unchanged with settings candidates
   present. (c) As built, `_W0` is applied when the cell is constructed and as the default for an id with no
   weight at ranking time; a change to `_W0` therefore does NOT re-base candidates that already hold a weight.
   Two further facts from the same read, for the reviewers: (a) the selector has no exploration of its own; it is
   greedy on the learned weight and moves off a candidate only after a negative outcome, which matters for how
   quickly a small menu is covered; (b) its firewall admits only `.py` targets under `src/snn_data_lake/`, so a
   lake-value candidate has no legal target today and the settings source needs a declared target form.
3. **The selector is reused, not its code-patch path.** One selector, two candidate sources; G10 candidates are lake
   values only. The code-edit source holds zero candidates in every G10 arm, with a red: no source file changes
   during a run.
4. **Red: with no settings source registered, the selector behaves exactly as on main** (the module runs under the
   live daemon). Registering the settings source on the live brain is the first arming of self-change and is the
   owner's own yes.
5. **The fixed external budget (design rule 1) is in place before the reward changes**, because the module's own
   warning holds: a metric reward is gamed by anything tied to a budget knob.

**F2. No new lake record type. AGREED.** The `_T_SELFBUILD` archive is the source of truth and the `_T_STATE`
frame a cache. A fresh process rebuilds every current value by folding the archive alone, and the result equals
the state frame; reds: the state frame deleted, and a compaction pass. Each archive record carries the setting's
name, its before and after values, the generation, the writing source, a schema version and a kind (an unknown row
can close a strict-boot lake). The first write of this kind on the REAL lake is a migration: the owner's own yes.

**F3. TRANSPLANT. AGREED as a secondary, report-only.**

**F4. The authored menu. AGREED: it goes in the claim sentence** (D1, rung 3) and in the disposition.

## 7. Scale (owner 2026-12-01: millions to billions of neurons)

- The writable set is a handful of global values; per-label values are a later, separately measured step.
- The chooser reads ledger and outcome records, never weights; its cost does not grow with unit count.
- D4 reads EVERY saved problem per arm per generation, which grows with lifetime, and sampling may not replace it.
  So the claim is limited to stream lengths where the full read is affordable, until a full read that stays cheap
  exists; that meets the bounded-boot and journal work (PRs 20 and 22). OWED as a design item.

## 8. What G10 stands on (nothing in flight stops)

| G10 needs | from |
|---|---|
| the problem ledger, budgets and predicates as lake records | one grower T2-T13, GAP4 (PRs 23, 18) |
| many fresh problems per family, disjoint sets, a sealed exam store and separate scorer | G2 (PR 19) plus a generator and the scorer, OWED |
| the posed path reading the one reservoir | F32 (steps 6-8 thread) |
| sleep that saves, a fresh process that recalls, a harness callable once per generation on a carried lake | G6 (PRs 24, 26), G9 |
| retention without rehearsal | CI1, CI0 (PRs 14, 16) |
| bounded lake reads | journal pieces (PRs 20, 22) |
| off the top-goal path for the first campaign | G4 wiring prior, G8, OG1 |

## 9. Files ratification would touch (none touched by this draft)

| file | change |
|---|---|
| `specs/022-unified-brain-arc/PLAN-FINAL-2026-09-02.md` | G10 row after G9; one dated note under "Not claimed: reasoning" (D8); Part F reds G-R10 |
| `specs/022-unified-brain-arc/tasks.md`, `spec.md` | T141 [G10] (was T128 until 2026-12-14); one FR and one SC |
| `README.md` | one sentence after the deciding path: G9 closes the engine, G10 is the arc after it (D2) |
| `docs/POLICIES.md` | nothing now (D7) |
| `docs/SELF_IMPROVEMENT_RESEARCH.md` | nothing (D8) |
| G9's pre-registration draft (its own branch) | harness callable per generation; fixed external budget; unique candidate keys |
| new: the G10 pre-registration | before any data; both reviewers; then freeze |

## 10. Positions on record, the losing ones included

- **Author, r0:** self-set learning policy is the headline and may be called recursive once the proposer's own
  values are writable. LOST to both reviewers: the chooser is about three numbers in a hand-written loop, the
  keep-or-revert rule never changes, and this project's L8 record found a tuned fixed rate matched a self-adjusting one.
- **Author, r0:** engine done = G9 and G10. LOST (D2).
- **Author, r0:** report the loop as "reasons with itself". LOST (D3).
- **Author, r0:** a lost saved problem voids the generation. LOST (D4). In round 1 reviewer A held "harm finding,
  VOID per arm" and reviewer B "NOT MET"; the joint text is D4.
- **Author, r0:** the longer per-region writable list. LOST (D5).
- **Author, r0:** TUNED-FIXED report-only. LOST: deciding.
- **Author, r0:** a P0 amendment now. LOST (D7).
- **Author, r0:** notes on both older lines. LOST in part (D8; reviewer B on the second line).
- **Author, r0:** a new IMMORTAL record class. WITHDRAWN by the author on reading the tree (F2, agreed).
- **Author, r2:** the chooser rewarded from the sealed scorer. LOST (F1 condition 1): KEEP problems only.
- **Author, r2:** KNOWLEDGE-FROZEN as a rung 3 contrast. MOVED to rung 2 by the reviewers' pinning (F1 condition 2).
- **Reviewer B, round 1:** claim compounding as part one with an amnesic twin. ADOPTED (D1).
- **Reviewer A, round 1:** code self-edit barred from the writable set at ratification. WITHDRAWN by A in round 2;
  r2 wrongly recorded it as adopted and r3 removes it from D6.
- **Reviewer A:** accepted rows 4 and 8 (D4, D8) as worded. A's CHOOSER-FROZEN arm: served by SHAM-SELECT except for step size (r3.3).
- **Reviewer B / author r3:** an untrained selector picks at random, so CHOOSER-FROZEN equals SHAM-SELECT. REFUTED
  by the owed check (r3.2): the untrained selector is a fixed-order picker.
- **Author, r3.2:** two arms, a uniform-random SHAM-SELECT beside CHOOSER-FROZEN. Ruled one arm on r3.1 (09:03Z);
  reopened by both reviewers on r3.2 (09:06Z); DECIDED in round 2 (section 2a): SHAM-SELECT uniform random, the
  fixed-pick arm dropped.
