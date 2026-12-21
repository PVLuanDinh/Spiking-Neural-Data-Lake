# The engine test ladder: one graded stress test over PLAN-FINAL rows G0-G11 -- DESIGN r1, 2026-12-15

Status: DESIGN DRAFT r1 (r0 read by lenses A and B, both CONFIRM WITH CHANGES; folds in section 7, which governs where it differs).
Status: No run, no seed, no change to any frozen pre-registration. Text only.
Asked by Luan 2026-12-15 21:08:51Z: "Start that design and designed the whole test set for the entire engine plan
according to difficulty level to stress test the brain". Companion: `g10-heldout-exam-DESIGN-1215.md` (the top levels).

## 0. What the ladder is

One ordered list of levels, easiest first. Each level names one ability, the plan row that owns it, the test that
already measures it (pointer only: frozen pre-registrations are NOT rewritten here) or the gap, what a pass and a
fail mean, and one **stress dial**: the quantity that is turned up until the brain breaks.

The ladder adds three things the rows do not have on their own:
1. **Order and cumulation.** A level counts only if every level below it still passes on the same brain copy
   (a "ladder sitting"). Never-forget (P4b) is checked by re-reading every lower level at the end.
2. **Break points.** For each level, the largest dial value that still passes, not only pass/fail at one setting.
3. **Held-out reads at the top.** At L8 the held-out read only guards against leaks (it is input-identical to the demos at
   today's scale); real held-out generalisation starts at L9 (the ARC-style exam, section 7).

Status column: FILLED = a test exists and has a recorded read; BUILT = test exists, no counted read; PARTIAL = covers
part of the level; MISSING = nothing measures it. Statuses are as recorded in the 2026-12-14 engine census and
project records up to 2026-12-15 21:00Z; the lenses are asked to correct any that moved.

## 1. The levels

| L | Ability (plain words) | Plan row | Existing test (pointer) | Status | Stress dial |
|---|---|---|---|---|---|
| 0 | Hears a correction, uses it, keeps it after a restart | G0 | `evidence/g0a-chat-correction.md` (a)(b)(c), fresh-process red | FILLED (on main) | corrections per session; restarts |
| 1 | Learns a simple taught problem (answer depends on one word-order fact) | G2, G5 | G2 contract `ii.twin`, separable `i.*` cells; T131 posed-reader release check (event.v2/ticks4, released 50460-50467) | FILLED | number of separable problems taught in sequence |
| 2 | Holds a cue across a delay (state) | G1, G5 | G5 D1 confirmatory (PD-R2 S1, PR 25 f49a8dfc: carry 8/8 but neuter_carry also 1.0, so state came from the leak, not recurrence); G2 2.21 varied-filler cell (PR 105) | PARTIAL: recurrence not shown; D1-CG row owed | filler turns F = 1, 2, 4 ... 128 with varied fillers |
| 3 | Solves a problem its current weights provably cannot (needs new neurons) | G2, G3, G7 | G2 `ii.xor` certificate; G3 one-grower, learnability row (dev only); G3 oracle FIX ROW open; N40 train pose (PR 103) | PARTIAL: grown units fire but read with zero feed weight (F5 lift being built) | inseparable problems K = 1, 3, 5, 8 (cap4r/cap4d worlds) |
| 4 | Learns problem B without losing problem A (never forget, while awake) | G3 retention, P4b | R-PART-CHANGE (PR 23); posed never-forget stack finding (default stack erases same-label posed answers, fix row) | PARTIAL: rule built for composites; no multi-problem sequence read | problems learned in a row N before the first loss |
| 5 | Keeps everything through sleep and a fresh restart, with no reteaching | G6, R1, R2 | R2/T103 sleep replay MET (PR 55); R1/T102 machine runs owed (PR 27); G6 deciding read waits on a solved posed population | PARTIAL | restarts; lake size; sleeps between learning and recall |
| 6 | The whole engine on one problem: attempt, grow, reservoir, readout, solve, sleep, recall in a fresh process | G9 (+ G1, G4, G5 as charged parts) | G9 re-cut (PR 29) with arms engine / transport neuter / feed neuter | MISSING read: re-cut unfrozen, on the held batch | problems per run; reservoir size |
| 7 | Combines two solved answers into a new taught answer | G10 rung C, G5 D2 | G5 D2-CQ counted MET 8/8 (cq.and, PR 95) + control block CONTROL-MET 8/8; role planted NOT_AND | FILLED with limits: role planted, taught items, parts released, AND + NAND only | composite pairs taught; out-step |
| 8 | Fits a rule unnamed to the examinee from 8 labelled demos over solved parts' answers; held-out read is a leak guard | G10 rung C | `g10-heldout-exam-DESIGN-1215.md` rung X1 | MISSING (designed today) | teach cap (efficiency, not few-shot) |
| 9 | Reuses a solved rule on different parts, faster than a fresh learner (compounding) | G10 compounding rung | exam rung X2; G10 carried-vs-amnesic twin (prereg r22, PR 28 / PR 92) | MISSING: composite-as-part refused by `compose_preflight` | rules carried; parts swapped |
| 10 | Depth two: rules needing two steps (XOR) or three parts | G10 rung C C2 | exam rung X3 | MISSING: blocked on the composite gate-10 key | depth; parts per rule |
| 11 | On an open stream of problems, picks existing neurons first and grows only when needed; later problems cost less (self-improving) | G10 self-improving rung, G3, G11 | cap4d stream pilot (N31, PR 86/92), N40 train pose (PR 103), co-primary 4 | BUILT, not readable (carry starved; gate 10 refuses TRAIN units on a solved actor) | stream length G; K |
| 12 | The same at owner scale: levels 1-5 and 8 at 1e4, 1e5, 1e6 units, with cost per unit and per answer as slopes | G11 | G11 / T142 instrument | MISSING: not pre-registered | units 1e4 -> 1e6 |
| 13 | Improves how it learns (the learning procedure itself gets better, measured on fresh problems) | G10 recursive rung | G10 rung definitions (D1-D8, PR 28) | MISSING: no test defined | generations |
| 14 | Real ARC tasks | none today | `tools/arc_score.py` (symbolic ArcExpert, 18/400 = 4.50% library off, 2026-08-03) | REPORT ONLY: not the engine | n/a |

Rows G4 (wiring prior), G7 (organizing unit) and G8 (repo reorg) are not abilities of the brain, so they are not
levels. G4 and G7 enter as attribution checks (section 3); G8 has no test.

## 2. What pass and fail mean, per level

- **L0-L1.** Fail = the brain cannot be taught at all on this build; nothing above is readable. Pass is expected (FILLED).
- **L2.** Pass needs carry > reset AND carry > neuter_carry at the dial. Carry = neuter_carry (today's D1 read) means the
  cue is held by the neuron leak, not the reservoir: a pass for "holds the cue", a fail for "the reservoir holds it".
  Both are reported; only the second credits G1.
- **L3.** Pass = solved after growth AND the same problem unsolved by an ungrown twin (G2's certificate). Growth that
  fires but carries zero reader weight is a fail labelled "growth starved", not a pass.
- **L4.** Fail = any earlier solved problem unsolved after the next one is learned. This is P4b: no trade-off at any
  higher level can pass a ladder sitting that fails L4.
- **L5.** Pass = recall in a fresh process with no regrowth and no teaching. Fail splits by where the record was lost
  (journal, sleep prune, rebuild): each has its own red in R1/R2/G6.
- **L6.** Pass = G9's engine arm solves and recalls, and each neuter arm costs it something (each connection credited
  only at its own red). The engine passing while a neuter arm also passes = that part is not used.
- **L7.** Pass = INTACT beats NEUTER, RESET and TSHUF on taught items (D2-CQ's rule). Limit, stated: role planted; taught items only.
- **L8-L10.** The exam's own rules (exam sections 6, 11, 12): at L8 exact match on demos, held-out read as a leak guard; from L9 exact match on held-out items; PLANTED control must pass or the
  seed is NOT READ; CONST, NEUTER and TSHUF must fail or it is a leak red.
- **L11.** Pass = cost per solved problem falls along the stream for the carried lake and not for the amnesic twin, and
  growth happens only when selection fails (co-primary 4).
- **L12.** Not pass/fail: slopes. A size that cannot be built is a finding (G11's own rule).
- **L13.** Undefined until G10 writes the recursive rung's test.

## 3. Attribution checks (beside every level, not levels)

Each level is run with the neuter arms its row already defines, so a pass says WHICH part earned it:
reservoir (G1: reservoir neuter / reset twin), wiring prior (G4: distance-shuffled placement), organizing unit (G7:
T1-T4 mapped to G3 and G9 arms), readout (G5: reader variants), sleep (G6: no-sleep twin), transport (G9). A level that
passes with a part neutered does not credit that part.

## 4. How a ladder sitting runs (when built)

*(Steps 1-4 below are superseded by section 7 A-B1/A-B3: committed vs fork levels, sweeps on forks only.)*
1. Fresh scratch home (never the live lake). L0 to the highest buildable level in order, each at its base dial.
2. Stop at the first failing level; record it and which control localised the fault.
3. For each passed level, turn its dial up (doubling) until the first failure: that is the level's break point.
   Dials are turned one at a time, every other dial at base.
4. At the end, re-read every passed level at base. Any loss = L4 fail for the whole sitting.
5. Report: highest level passed, break point per level, the P4b re-read, cost per level (presentations, ticks, units).
Seeds come from the board like any counted run; each level's frozen pre-registration governs its own read. The ladder
adds only the order, the cumulative re-read and the dial sweep, which need their own dated pre-registration.

## 5. What is missing, in build order (proposed; the coordinator assigns)

| # | Gap | Level | Owner (proposed) |
|---|---|---|---|
| M1 | Exam rung X1: held-out compose problems, scorer rule draw, CONST arm (exam sections 12-13, B-1 and B0-B5) | 8 | G2/G10, G5, G3 |
| M2 | Multi-problem sequence read for never-forget while awake (N problems in a row, every earlier one re-read) | 4 | G3 (retention) |
| M3 | Recurrence-vs-leak span cell (D1-CG, varied fillers) | 2 | G5 |
| M4 | G9 re-cut freeze and run | 6 | coordinator holds |
| M5 | Ladder driver: order, cumulative re-read, dial sweep, report (thin: calls the existing drivers) | all | G10 or a new thread |
| M6 | Composite as part (X2), linked units (X3) | 9-10 | G10 / G3 |
| M7 | G11 cost instrument | 12 | G11 (parked) |
| M8 | Recursive rung test definition | 13 | G10 |

Blockers already on record that cap the ladder today: the held engine landing batch (G3 oracle FIX ROW), feed weight
of grown units (F5), gate 10 on TRAIN units (O4), and role learning without a planted role (G10 selection S2).
Honest expectation: a ladder sitting on today's main reaches L1, maybe L2 (by leak), and stops at L3.

## 6. Questions for the lenses

- Q1. Is cumulative scoring (a level counts only if all lower ones still pass) right, or should levels be read independently with the cumulative re-read reported?
- Q2. Is L4 (never forget while awake) correctly placed below sleep (L5) and the engine (L6)?
- Q3. Any level whose status above is stale?
- Q4. Doubling dials: is one-dial-at-a-time enough, or is a joint dial (more problems AND longer delays) owed?

## 7. r1 folds (lenses A and B on r0, 2026-12-15; both CONFIRM WITH CHANGES)

**A-B1 + B-H3 (HIGH): "one brain copy" is not available for every level.** L7-L10 run on throwaway forks
(`sealed_exam` limit 5, `compose_dev`), and G3's ledger refuses a composite after any positive-spend solve and a
second composite (`growth_loop.py:373-376`, amendment (h) beta). So: each level is marked **committed** (learning
stays on the sitting brain: L0-L6, L11) or **fork** (L7-L10, L12 pools). The cumulative P4b re-read covers committed
learning only; fork levels carry their own pre/post part reads. A true cumulative sitting through L7+ waits on
amendment (h); until then L7+ run on their own homes and the cumulative re-read is reported separately.

**A-B2 (HIGH): frozen pre-registrations.** Reads inside a ladder sitting, and every dial point above base, are
**exploratory and labelled so**. Only a level's own pre-registered read, on its own home, counts as the row's read.

**A-B3 (HIGH): the dial sweep runs on forks** of the post-level state, never on the sitting brain. Break point = the
largest dial value passing on at least k of n fixture seeds, k and n set in the ladder's own pre-registration.
Non-monotone results are reported as such.

**A-B4 + A Q1: a dependency graph, not a chain.** Every buildable level is read independently; the headline is the
highest contiguous level passed from L0, and both are reported. A column "supplied by construction" names what a level
is handed (planted role, planted parts, born units): L7 is FILLED while L3 is PARTIAL because ii.xor's solve and Q's
role are supplied. Real dependencies: L3 needs L1; L4b needs L3; L6 needs L3+L5; L7-L8 need released parts (L1, and
L3 for ii.xor unless supplied); L9 needs L8 + amendment (h); L10 needs C2's gate-10 key; L11 needs L3 + O4/gate 10;
L12 needs any level it scales. "Honest expectation" restated: today L0-L1 pass, L2 passes by leak only, L3 stops at
"growth starved"; L7 passes with its construction supplied.

**A Q2: L4 split.** L4a = separable problems learned in sequence (after L1, no growth); L4b = grown problems (after
L3). P4b is also a check at every level.

**A-B6: mapping.** L9 is only the composite form of G10's compounding rung; G10's carried-vs-amnesic twin (prereg r22)
is its own level **L9b**. G7's T4 task-score half and G4's wiring prior are attribution checks only: no level judges
them. G1's own deciding read is G1(b)/(c) (PLAN-FINAL G1); L2 credits G1 only through its reservoir-neuter arm.

**A-B5: L8 dial** is the teach cap (efficiency), since fewer demos per cell are input-identical at `Q_W_IN 0`.

**A Q4: joint dial.** One dial at a time for r1; one pre-registered report-only joint cell owed (problem count x delay at
the L2 and L4 break points).

**Statuses not verified by either lens** (L1 50460-50467, L2 PR 25 f49a8dfc, L3/L11 PRs 103 and 86, L5 PR 55) are
from project records; the coordinator re-checks them before the ladder's pre-registration.

## 8. r2 folds (lenses A and B on r1, 2026-12-15; both CONFIRM WITH CHANGES)

- **Headline order** is over the dependency graph of section 7: L0, L1, L2 (counted passed only for "holds the cue";
  "the reservoir holds it" is reported beside), L3, L4a, L4b, L5, L6, then L7-L13 each read independently. The headline is
  the highest level reached along that order with every predecessor passed.
- **Supplied by construction** column adds, for L7 and L8: ii.xor's solve is supplied (parts released by construction
  or planted), so an L7/L8 pass gives no credit to L3.
- **L7 wording:** NAND is a control-block arm (CONTROL-MET), not a counted MET.
- **L8 FRESH** is a constant-delivery control (exam section 12 B-4).

## 9. r3 folds (lenses A and B on r2; applied)

- **Headline above L6:** each of L7-L13 counts toward the headline only when its section 7 predecessors pass
  (L7-L8 need L1 and released parts; L9 needs L8; L10 needs L8; L11 needs L3; L12 needs the level it scales; L13 needs
  L11). Otherwise it is reported as an independent read, not in the headline.
- Stale FRESH wording replaced by CONST; M1 points to the exam's section 12-13 build list.

## 10. Dated note 2026-12-15 ~23:35Z: no co-budget (G3, relayed)

G3's co-budget option (a) is WITHDRAWN (PR 102 544c8c60b, `g3-co-budget-DESIGN-1215.md` section 6). One composite per
ledger stays. L9 (reuse a solved composite) and any committed sitting holding several composites wait on amendment (h)
OR on G3's option (b): a reuse-only Q over solved parts with no growth (the X2 follow-on; design owed by this thread,
held-out exam design section 14). Until one lands, L7+ keep running on their own homes as section 7 says.

## 11. Dated r4 proposal 2026-12-21: research-round folds (research-1221/SUMMARY-1221.md, ARC-RSI-exam.md)

Proposals for the lenses; nothing here edits a frozen pre-registration, and every A-track item must pass re-cut
N-1..N-8. Sources are the research files' own tags (full / abstract / snippet).

- **L13 defined (from MISSING to DESIGNED; research T6, Darwin Goedel Machine 2505.22954).** A "generation" is the
  brain's learning procedure frozen at a dated point (its carried lake plus any self-built selection or growth rule).
  L13 reads generation g on a batch of problems drawn from FAMILIES generated after g froze, beside three twins at
  matched compute: (i) generation g-1's procedure, (ii) a no-self-improvement twin (procedure never updated since
  generation 0), (iii) a no-archive twin (same updates, no carried lake). Score = problems solved per unit of
  compute on the fresh families, plus an L4 never-forget re-read of every earlier family. Pass = a positive slope of
  g over g-1 over at least 3 consecutive generations, beating twins (ii) and (iii) at each, with L4 passing at each.
  Held-out families, not only held-out tasks. The twins reuse the carried-vs-amnesic arms (PR 28/92, P2). Owner of
  the counted test: G10's recursive rung; this thread owns the ladder row text. Not readable until L11 is.
- **No-loss levels as equivalence, not "no loss found" (research testing item 1, Lakens TOST).** L4 (and every
  "changes nothing" attribution check) reads as a one-sided non-inferiority test against a margin fixed in the
  ladder prereg before any read: pass = the CI95 upper bound of (before - after) on earlier problems is below the
  margin. The margin is a pin (N-2: not fitted to data). Beside it, the full retention matrix (every problem re-read
  with learning off after each new one) with backward and forward transfer (research item 2).
- **A-track leak guard, demo swap (research T4a).** Beside every A-level read: the same examinee answers each task's
  test input given ANOTHER task's demos (a fixed derangement of the level's tasks, seeded by the read). Exact
  matches there must not exceed the best fixed baseline's count on the same pairs; more = a leak red (task identity
  or test outputs reaching the answer path), and the read is VOID. Scorer-side; doubles examinee cost; build owed
  in R3 (a prereg dated line names it before any counted read).
- **Carry leak guard (research T4c).** In the section 18 CARRIED arm: CARRIED minus CLEAN on task families never
  practised must be within the same equivalence margin as zero; a larger gain there = the carry is leaking
  identity, and the self-improvement gain is not credited.
- **Beside-reports, not bars (research T3, T1).** Score vs demos used (leave-k-out of a task's own demos) and vs
  passes per task, and exact rate along the generator's difficulty dials with the break point. Report only (N-3: no
  sweep picks anything).
- **Not adopted for A-levels:** RHAE (research T5) scores interactive ARC-AGI-3 games by action count; the A-levels are
  static grids. It stays a report row for any future game rung; a grid analogue would need a reference learner pin.
  Pretrained test-time training and HRM/TRM as published (research dead ends): both break the clean arm (N-1).
- **Engine suggestions route by N-8, not into the exam.** Raw percept beside the reservoir with a closed-form ridge
  readout, per-task leave-one-demo-out selection, D8/colour-permutation augmentation with voting, smallest-
  description select (research B1-B3, CompressARC 2512.06104, Mei & Montanari) are ENGINE changes. Each enters only
  by: a dated amendment with an engine reason; a red on an L-track problem that is not ARC-shaped (a few-shot
  readout problem, e.g. L1 at 3 teaches) shown red first; the change; that red green; re-pin; both lenses; then one
  A-level re-read on a fresh block. Augmentations and candidate sets are declared priors, never tuned on A-levels.
  The grid thread holds the interface side; this thread holds the ledger and the re-read rule.

## 12. Section 11 folds (lenses A and B on 8596aac81; both CONFIRM WITH CHANGES; applied, these lines win over 11)

- **L13 who makes a generation (A1, HIGH).** The step g-1 -> g comes only from the brain's own update rule on a
  schedule pinned before any read (every N stream problems; N a pin). It is never timed after a result. Any code
  commit to the engine starts a new lineage at generation 0. Matched compute = equal caps on ticks + presentations +
  units grown, per arm. Twins as built (B1): (ii) = `instruments/g10_arms.py` FROZEN arm (settings stay at
  generation 0); (iii) = the carried arm's own settings fold replayed each generation into a fresh home with no
  carried archive (this replay is NEW; `generation_twin.py` AMNESIC resets the procedure too, so it is not (iii)).
  Generation g-1 must be kept: today `engine_generation.py:546` overwrites one carried directory; the freeze is a
  copytree of home(g) + settings JSON + harness sha at `between` (:773), owed. All of it is draft scaffolding no
  campaign calls, and L13 inherits generation_twin's block: no rung read while the grown segment fails to carry.
- **L13 families and slope (A2, HIGH).** Families = a fixed pool declared up front, split into sealed blocks, one
  block per generation, drawn by a seed after that generation freezes. L13 runs on the L-track (engine problems, not
  ARC-shaped); on ARC-shaped families it is only a CARRIED-arm report (re-cut s.18), never the headline. Three
  consecutive gains need 4 generations; each step needs a CI lower bound above 0 at an n pinned in advance, Holm
  across the twin comparisons. Research depth: the DGM source was a search snippet [S].
- **P4b is not weakened (A3, HIGH).** L4 stays exact and counted: no earlier solved problem lost, on any seed. A
  margin never turns an observed loss into a pass. Equivalence (two-sided TOST, 90% CI at alpha .05) with a pinned
  margin applies only to continuous secondary measures reported beside L4 and to "changes nothing" checks. The carry
  leak guard has its own pinned margin on the exact-rate scale and applies to generated families only (real ARC has
  no family labels). Build (B2): one helper reusing `growth/feed_readout.py:1104`'s margin test (P2), and a
  `margin` field in `gates/sample_size_gate.py`'s required fields.
- **Demo-swap guard (A4, B3, HIGH).** The derangement crosses programs/families (A2 serves sibling tasks per program;
  same-rule pairs can be legitimately right). Each hybrid task keeps the id of the task whose test it carries. A
  refusal on the swap pass (`answer_shape` refuses on donor demos of mixed sizes) counts as a reported non-match,
  never VOID. Bar, per pair: a swapped-pair exact match is a leak only where no fixed baseline also solves that pair
  (the research's "fall to chance", made exact). Any leak = leak red, read VOID; the guard pass is logged on the
  read's own ledger row, not as a second read.
- **N-8 route narrowed (A5, MED).** Augmentations (D8, colour permutation) only exist on grids, so they are
  interface priors under N-2: a declared pin, with A-reads before and after reported as separate blocks; they do not
  take the L-track route. Ridge readout, raw input beside the reservoir, leave-one-demo-out and smallest-description
  select take the N-8 route, but the L-track red must be dated before the change and come from an engine row's own
  need, not be built to fit an ARC-motivated fix. Ridge lambda and description weights are pins with engine grounds.
  The re-read goes in the reads ledger. "L1 at 3 teaches" (B4) does not exist: L1's teach split is fixed at 8 and
  "counts only go up" (`readout/taught_problems.py:105-110`); a few-shot L-track problem is a new problem with its own
  prereg and red. Sources corrected: raw percept + ridge is the SUMMARY's G1/G5 rows; Mei & Montanari came from the
  earlier web report, not the research files; B2 (refinement loop) is in the route list.
- **Dials (A6, MED).** No break point on A-levels (N-3). Dial curves run on the L-track generator only, or under a
  dated N-3 amendment with every dial point counted in the ledger. Fresh post-freeze draws (research T4b) are already
  how counted blocks work (board claim after the pin); noted, not a new item.
