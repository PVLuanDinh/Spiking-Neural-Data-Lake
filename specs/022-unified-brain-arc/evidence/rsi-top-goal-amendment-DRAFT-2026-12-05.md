# G10 -- the brain improves its own improving, and reasons with itself: top-goal amendment (DRAFT)

> **Status: DRAFT amendment. UNCERTIFIED. NOT TO MERGE. Nothing here is frozen and nothing has been run.**
> - Written 2026-12-05 in a cloud thread, statically, against `origin/main` `f37dd1bf`. No test, brain, battery
>   or gate was run. No reviewer has read it. Open draft PRs were read through their logs
>   (`docs/handoff/ENGINE-BATTERY-OWED.md` on branch `claude/project-thread-o9kem7`), not re-verified.
> - It edits no frozen file. Section 9 lists the files a ratified version would touch, each as a dated append.
> - Every number marked OWED waits on a pilot (P1 sample-size amendment) or on an owner answer (section 8).
> - Research rounds 1 and 2 (the literature, then the objections) are recorded in
>   `rsi-research-rounds-2026-12-05.md` beside this file; their folds are marked "(research fold)". The reviewer
>   debate rounds have not happened, so under the owner's 08:39Z rule nothing below is decided yet.
> - The five brainstem files are not touched and are outside everything this amendment lets the brain change.

## 0. The owner's words (2026-12-05, verbatim, in the project chat)

- 08:35Z: "The brain grows and become more intelligent, an Artificial Intelligence capable of performing Recursive
  Self Improvement and can be work towards Artificial General Intelligence by never forgetting"
- 08:36Z: "Apply the recursive part to the SNDL Engine plan right now and make it the most important goal"
- 08:37Z: "The brain must be able to reason with itself like how you are reasoning"

Everything below these three lines is a session reading, disclosed as such. Where two readings fit, both are laid
out and one is recommended; the owner picks (section 8).

## 1. What the tree already says, and the gap

- **P0 already names the purpose:** "The brain must autonomously improve itself, by every available avenue", and its
  honesty guard: growth is not improvement until something measurably gets better (`docs/POLICIES.md`, P0).
- **The engine plan stops one level below that.** The deciding path (README, steps 1-8) ends at G9: the engine grows
  on demand, solves, sleeps, saves, and a fresh process recalls with no regrowth. G9 tests that the brain LEARNS and
  KEEPS. No row tests that the brain gets better AT learning because of its own results, and no row tests the brain
  working a problem over several self-directed steps.
- **Two things exist that look like the goal and are not yet it.**
  1. The self-build loop (`infra/self_build_loop.py`, armed under the daemon) applies a single-number code edit and
     keeps it if the self-checks pass. Its promote test is CORRECTNESS (nothing broke), never CAPABILITY (the brain
     got better). Under P0's guard that is a channel, not a credited improvement.
  2. The growth loop's own policy values are hand-set constants: `A_MAX = 3` ("a disclosed session call"),
     `k_max = 3`, `beta`, `first = 52` (`growth/growth_loop.py`). P1 says a behaviour-arbitrating value is learned
     or running-baseline-relative. The brain does not yet set the values that govern how it grows.
- **Two standing texts point the other way and would need a dated note** (section 9): plan Part D, G workstream,
  "Not claimed: reasoning or fluid intelligence"; and `docs/SELF_IMPROVEMENT_RESEARCH.md` (2026-07-11), "CANNOT
  mean: open-ended recursive self-improvement". This amendment does not claim either capability. It makes each a
  TARGET with a deciding test that can fail. The "not claimed" lines stay true until that test is MET.

## 2. "Recursive self-improvement": three readings, their cost, the recommendation

| | reading | what changes itself | cost and risk | verdict |
|---|---|---|---|---|
| R-A | **Compounding.** What the brain has learned and grown makes the next problem cheaper to solve. | nothing; the substrate accumulates | cheap: G9's harness run over a stream of problems | necessary, not sufficient. It is transfer. The improver itself never changes. Kept as the YARDSTICK. |
| R-B | **The brain sets its own learning policy.** The brain reads its own lake records of how past problems went (units spent, attempts, solved or UNSOLVED, what survived sleep, what was still recalled later) and changes the values that govern how it grows, teaches itself, sleeps, prunes and tunes its readout next. Each change is tried, measured on later problems, then kept or reverted, and journaled. | lake-resident policy values, per region label | moderate: one new record class, one loop at sleep, one campaign. Reversible by construction. Cost grows with the number of labels and policy values, not with the number of neurons. | **RECOMMENDED as the headline claim.** |
| R-C | **The brain rewrites its own code.** P0's first avenue; plan Phase 5 (T072-T083). | source files outside the firewall | highest: needs a capability-based promote test that does not exist, a proposer that reaches more than one candidate (T072 is red today), and Phase 4's benchmark (unbuilt). | the NEXT rung, declared and not claimed. G10's yardstick becomes its promote test (plan T073 stage 2). |

**Why "recursive" is a stronger word than "self-improving", and how the plan keeps them apart.** One round of R-B
is self-tuning. It is recursive only if the thing that chooses the changes is itself improved by earlier changes,
so that later rounds gain more than they would have with the round-zero chooser. Section 5 tests exactly that
difference with its own control arm (ONE-LEVEL). If the brain beats the frozen arm but not the ONE-LEVEL arm, the
honest result is "self-improving, not recursive", and it is reported in those words.

**P2 note.** R-B's policy values and the self-build loop's single-number code edits can do the same job (change one
number that governs learning) by two mechanisms. Recommended split, to be ratified: numbers that govern learning
live in the lake and are changed by R-B (P1, P4b); the code path keeps structural edits only. Until ratified, both
exist and this is an open P2 item, named here so it is not silent.

## 3. "Reason with itself": three readings, the recommendation

| | reading | exists today | verdict |
|---|---|---|---|
| S-A | **Replay.** The brain re-runs stored episodes offline during sleep. | yes (R2 sleep replay, on the landing branch) | not reasoning: nothing is posed and nothing is checked. An ingredient. |
| S-B | **A self-directed loop of several steps.** The brain (1) poses ITSELF a question from its own records (an OPEN or UNSOLVED problem, a recall that failed, a part of a taught problem), (2) works on it across several internal passes, holding intermediate results in its own state and recalling what it needs from the lake, (3) checks its intermediate result against something it can compute itself (the problem's solved predicate on held-in data, agreement with a lake record, its own prediction error), and (4) uses the outcome to choose what to do next: answer, try another pass, grow, ask for teaching, or propose a change to its own policy values. No outside teacher drives any step. | pieces only: the posed-problem path (`readout/posed_problem.py`), the problem ledger, the metacognitive monitor, lake recall, the every-tick reservoir as short-term state | **RECOMMENDED.** Named the DELIBERATION LOOP below. |
| S-C | **Inner speech.** The brain reasons in a language it produces and reads back, the way a language model does. This is the closest literal reading of "like how you are reasoning". | no; needs a language capability the plan has never measured (specs/005 is not on the engine path) | the far rung. Stated as a direction, not planned as a row. S-B is its precondition: a loop that poses, steps, checks and decides, whose steps later become words. |

**The two goals are one loop.** The deliberation loop (S-B) is the mechanism by which the brain chooses its own next
change (R-B): "how did my last problems go, what should I change, did the change help" is a question the brain poses
itself, works in steps from its own records, and checks. So G10 is one row with two measured parts, not two rows.

## 4. The row (proposed text; ids provisional until freeze)

- **G10 / T128 -- the brain improves its own improving, and reasons with itself (TOP PRIORITY; owner 2026-12-05).**
  Run in scratch brains (throwaway homes, never the live lake) on a STREAM of problems drawn fresh per generation
  from G2's problem contract, with a split the loop never reads.
  - **Part (a), the deliberation loop.** A fourth posed source kind, `self`: the brain selects a question from its own
    ledger and records, runs up to a budgeted number of internal passes with carried state and lake recall, applies its
    self-check after each pass, and writes one decision record (answer / continue / grow / request teaching /
    propose a policy change). Every pass and decision is a lake record.
  - **Part (b), the self-change loop.** At sleep, the deliberation loop proposes a change to ONE policy value in the
    writable set (below), from the brain's own outcome records. The change is applied as a new lake record, tried on
    the next generation's fresh problems, and kept or reverted by a rule fixed before data. The proposer's own values
    (how far it moves a value, how much evidence it waits for, which value it picks next) are in the writable set
    too; that is the recursive part.
  - **The writable set (owner question 5).** Recommended at start: the growth loop's attempt count and budget
    multiplier, the growth batch size, the teaching/replay ratio at sleep, the prune threshold, the readout learning
    rate, and the proposer's own three values. Each is bounded to a pre-registered range and keyed per region label.
  - **Never writable:** the five brainstem files and the safety envelope; the yardstick, the solved predicates, the
    held-out split and every red of this row (the brain may not edit its own exam); seeds; the lake's retention labels.
    Mechanized in the pattern the self-build loop already uses (a firewalled set, snapshotted and re-verified).
  - **Never forgetting is a conjunct, not a trade (P4b; owner 2026-12-05).** A policy change is a NEW record; the old
    value stays in the lake; a revert is another new record and may target any recorded earlier value. The change record class is IMMORTAL with a measured
    bytes-per-change ceiling. A fresh process must rebuild the current policy values from the lake alone. Any
    generation in which a saved problem is no longer answered by a fresh process with no regrowth and no new teaching
    VOIDS that generation's gain (section 5).
  - **Order.** After G9's harness exists (one G10 generation is one G9-shaped pass). It may run on a MET or an unmet
    G9 only as the owner rules (question 2).

## 5. How it is measured, and what falsifies it (P8: reachable red, a control that is not the method, attribution)

**Yardstick (R-A, read from the ledger; lower is better unless stated).** On each generation's FRESH problems:
cost-to-solve (units admitted + teaching episodes + attempts until the solved predicate holds; UNSOLVED at budget
counted at the budget with a flag), and the held-out score at a fixed budget. On all EARLIER problems: retention,
read by a fresh process. The primary endpoint is the cost-to-solve slope across generations; its seed count, looks,
spending function and cap are OWED by a pilot (P1 amendment). No bar is written here before that pilot.

**Three guards from the research rounds (research fold).** (i) The loop's changes are selected on one problem family
and the claim is read on a DISJOINT family, not only on a held-out split of the same one. (ii) The exam's held-out
records are unreadable by the proposer, not merely unwritable. (iii) A kept change must also hold on a run longer
than the ones that selected it. At least three generations (0, 1, 2) are run, the fewest at which the recursive
link can be tested at all.

**Arms, paired by seed, same problems in the same order.**

| arm | what it is | what it isolates |
|---|---|---|
| RSI | the full loop: deliberation, self-change, the proposer in the writable set | the claim |
| FROZEN | the same engine, every policy value fixed at its generation-0 value | compounding alone (R-A). RSI must beat it or there is no self-improvement. |
| ONE-LEVEL | self-change on, the proposer's own values fixed at generation 0 | self-tuning without recursion. RSI must beat it in the LATER generations or the result is not recursive. |
| KNOWLEDGE-FROZEN (research fold) | the proposer may change itself, but only from the records it had at generation 0 | whether what the brain learned since is what improved the improver, or any re-tuning would have |
| SHAM | the same number of changes, same sizes, direction drawn at random; and a second sham with the outcome history shuffled across problems | a control that is not the method: change for its own sake, and history carrying no information |
| TUNED-FIXED (report only) | the best fixed values an outside sweep finds with the same evaluation budget | honesty line: if a fixed tuned setting matches RSI, the gain is tuning a person could have done once. Prior record: the L8 meta-plasticity schedule was matched by a tuned fixed rate (`docs/SELF_IMPROVEMENT_RESEARCH.md`). |
| NO-DELIBERATION | proposals from a one-pass fixed rule over the same records, no self-posed multi-step loop | attribution of part (a) to part (b) |

**Part (a)'s own test (the brain reasons with itself).** Problems built so one pass provably cannot solve them and
several passes can: the answer needs two stored things combined in order (for example the delayed-cue family at a
depth the single-pass reader fails, shown first on the generator). Arms: the loop; one pass only (must fail: the
reachable red); the loop with its carried state reset between passes; the loop with its self-check replaced by a
coin of the same pass rate; the loop with lake recall neutered. Endpoints: solved rate; passes used rising with
problem depth; the self-check's agreement with the true answer on the split it never read.

**Reds, each constructed before any claim run.**
1. PLANTED BAD VALUE: start one policy value far from workable; the loop must recover it; FROZEN must stay bad.
2. PLANTED SHIFT: the problem family changes mid-stream so the best value moves; FROZEN and TUNED-FIXED must lose.
3. PLANTED NULL: a stationary stream with values already at their optimum; RSI must NOT show a gain (false-positive
   rate held at the design's alpha).
4. EXAM TAMPER: a proposal that touches the yardstick, a predicate, the split or a brainstem file is refused, and
   the refusal is itself journaled. A planted opportunity to raise the score without solving anything (research
   fold) must be refused or must not raise the claim's score.
5. FRESH PROCESS: policy values rebuilt from the lake differ from the pre-restart values (must be equal).
6. FORGETTING: a generation that gains on new problems while a saved problem is lost is VOID, never MET.

**Dispositions.** RSI over FROZEN, ONE-LEVEL and SHAM with retention held and every red fired: MET, credited at the
measured scale only (P8 null-scale amendment). Over FROZEN and SHAM but not ONE-LEVEL: "self-improving, not
recursive"; the recursive claim is NOT MET and is not made. Matched by SHAM, or no gain over FROZEN: null, with its
NULL-RECORD and the one 10x re-test on the generations axis before any deletion. Retention lost: VOID. Underpowered:
INCONCLUSIVE. A null deletes this row's implementation under P8; it does not delete the goal (P0's avenue list is a
build list).

**What this would and would not license.** MET licenses one sentence: on this problem family, at this scale, the
brain's own records changed how it learns, later rounds gained more than a non-recursive twin, and nothing saved was
lost. It does not license "general intelligence", and it does not license S-C.

## 6. Scale (owner 2026-12-01: millions to billions of neurons)

- Policy values are keyed per region label, so the writable set grows with labels, not neurons.
- The loop reads ledger and outcome records, never weights, so a proposal's cost does not grow with unit count.
- Retention across ALL earlier problems does grow with lifetime. At scale the per-generation read must be a sample
  with a full read at a slower cadence; the sampling rule is OWED and is a design question, not a detail (it meets the
  bounded-boot and journal-out-of-memory work on PRs 20 and 22).
- One change per sleep per label keeps attribution clean and the journal small; whether that is too slow at scale is
  measured by the pilot, not assumed.

## 7. What it changes in the plan

- **"Engine done".** Today (owner, 2026-10-29): only a MET G9 counts. Proposed (question 2): engine done = MET G9
  AND MET G10. G9 becomes the single generation G10 repeats. The G9 campaigns' one alpha-spending series is not
  touched; G10 gets its own.
- **The deciding path gains a step 9** (README, a dated edit at ratification): "The brain improves its own improving
  (G10), last; G9 is its first generation."
- **Nothing in flight stops.** Every open PR builds something G10 stands on. What moves is which of them is on the
  critical path to the top goal:

| G10 needs | from | effect |
|---|---|---|
| the problem ledger, budgets and predicates as lake records the brain can read | one grower T2-T13 and GAP4 (PRs 23, 18) | critical path |
| a stream of fresh problems with a split the loop never reads | G2 (PR 19); G2's contract has teach / validation / future splits, a generator for MANY problems per family is OWED | critical path; small addition to G2 |
| the posed-problem path reading the one reservoir | F32 (steps 6-8 thread) | critical path for part (a) |
| sleep that saves and a fresh process that recalls | G6 (PRs 24, 26), G9 harness | critical path |
| retention measured without rehearsal | CI1, CI0 (PRs 14, 16) | the never-forget instrument; unchanged |
| lake reads that stay bounded as records grow | journal pieces (PRs 20, 22) | critical path at scale |
| a readout whose learning rate is a policy value | G5 (PR 25) | feeds the writable set |
| not needed for G10's first campaign | G4 wiring prior, G8, OG1, reservoir widening pilot beyond its ruled cell | keep their order; off the top-goal path |

- **G9's pre-registration re-cut** (already owed, to name the one reservoir) should leave its harness callable once
  per generation with carried lake state. That is a harness shape, not a change to G9's arms or reds.

## 8. Questions only the owner can answer (each with a recommendation)

1. **Which reading is the headline?** Recommended: R-B (the brain sets its own learning policy from its own
   records), measured by R-A, with R-C (self-written code) named as the next rung.
2. **What is "engine done"?** (a) MET G9 and MET G10 [recommended]; (b) G10 alone; (c) G9 as today, G10 as the arc
   after it. Note: neither campaign can be MET by 2026-12-07; under (a) the date buys builds, not the claim.
3. **Which reading of "reason with itself"?** Recommended: S-B, the deliberation loop, with S-C (inner speech) as a
   stated direction and no row.
4. **Retention bar.** Recommended: zero tolerance. A lost saved problem voids the generation; no margin is traded
   for speed.
5. **The writable set.** Recommended: the list in section 4, bounded ranges, the brain's exam and the safety envelope
   never writable. Wider (rule FORM, not just values) is R-C and waits for a capability-based promote test.
6. **The armed code self-edit.** It promotes on self-checks alone today. Recommended: leave it as is, credit nothing
   from it, and give it G10's yardstick as its promote test when R-C is planned. No change now.
7. **Policy text.** Recommended: a short dated P0 amendment carrying the three owner lines verbatim and the
   recursive honesty guard (self-improving is not recursive until the ONE-LEVEL arm loses), PROVISIONAL until G10's
   reds are built and counted. It needs a doc-budget raise in the same commit.
8. **The two "cannot / not claimed" lines** (section 1). Recommended: dated notes saying they are now targets with
   a deciding test, still unclaimed.

## 9. Files a ratified amendment would touch (none touched by this draft)

| file | change | form |
|---|---|---|
| `specs/022-unified-brain-arc/PLAN-FINAL-2026-09-02.md` | G10 row after G9; "Order and limits" line; "Not claimed: reasoning" note; Part F reds G-R10 | dated appends |
| `specs/022-unified-brain-arc/tasks.md` | T128 [G10] and its dependency line | new rows |
| `specs/022-unified-brain-arc/spec.md` | one FR and one SC for G10 | new rows |
| `README.md` | deciding path step 9; one sentence on "engine done" | edit at ratification |
| `docs/POLICIES.md` + `gates/doc_budget_gate.py` | P0 amendment (question 7) | owner-approved, same commit |
| `docs/SELF_IMPROVEMENT_RESEARCH.md` | dated supersession note on the "CANNOT mean" line | dated append |
| `specs/022-unified-brain-arc/evidence/g9-campaign-prereg-DRAFT.md` (on its own branch) | harness callable per generation | in its owed re-cut |
| `docs/INVENTION_REGISTER.md` | register row with G10's first implementing commit | at build |
| new: G10 pre-registration | arms, reds, sample size from the pilot, both reviewers, then freeze | before any data |

## 10. First pieces buildable now (no heavy run, no battery; each logs what the final battery owes)

1. **The G10 pre-registration draft**, with the sequential design simulated on planted null and planted effect
   (docs plus a small simulation). Both reviewers, then freeze. Blocks nothing else.
2. **A census of hand-set learning-policy constants** in the growth loop, sleep and readout (a read-only instrument;
   the count comes before the rule, as this project requires of any gate).
3. **The policy-change record class**: lake tag, IMMORTAL label, bytes ceiling, revert record, the fresh-process red
   (red 5). A carrier with no consumer yet, labelled as scaffolding under P0's guard.
4. **The yardstick reader**: cost-to-solve and retention read from ledger records. Read-only; needs the ledger shape
   from PR 23.
5. **A many-problem generator on G2's contract** with the never-read split, and the multi-pass problem family for
   part (a) proven on the generator (one pass fails, an explicit multi-step reference solves). Coordinate with G2.
6. **The `self` posed source** selecting an OPEN problem from the ledger. Waits on F32.

Pieces 1 to 3 need nothing from another thread. Pieces 4 to 6 each wait on one named PR.
