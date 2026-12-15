# The engine test ladder: one graded stress test over PLAN-FINAL rows G0-G11 -- DESIGN r0, 2026-12-15

Status: DESIGN DRAFT r0. No run, no seed, no change to any frozen pre-registration. Text only.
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
3. **Held-out reads at the top.** Levels 8-10 are scored only on items never taught (the ARC-style exam).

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
| 7 | Combines two solved answers into a new taught answer | G10 rung C, G5 D2 | G5 D2-CQ counted MET 8/8 (cq.and, PR 95) + control block CONTROL-MET 8/8; role planted NOT_AND | FILLED on taught items only (no held-out split) | composite pairs taught; out-step |
| 8 | Works out a NEW rule from a few examples over solved parts, scored on held-out items | G10 rung C | `g10-heldout-exam-DESIGN-1215.md` rung X1 | MISSING (designed today) | demos per cell 2 -> 1; rules in the draw |
| 9 | Reuses a solved rule on different parts, faster than a fresh learner (compounding) | G10 compounding rung | exam rung X2; G10 carried-vs-amnesic twin (prereg r22, PR 28 / PR 92) | MISSING: composite-as-part refused by `compose_preflight` | rules carried; parts swapped |
| 10 | Depth two: rules needing two steps (XOR) or three parts | G10 rung C C2 | exam rung X3 | MISSING: blocked on the composite gate-10 key | depth; parts per rule |
| 11 | On an open stream of problems, picks existing neurons first and grows only when needed; later problems cost less (self-improving) | G10 self-improving rung, G3, G11 | cap4d stream pilot (N31, PR 86/92), N40 train pose (PR 103), co-primary 4 | BUILT, not readable (carry starved; gate 10 refuses TRAIN units on a solved actor) | stream length G; K |
| 12 | The same at owner scale: levels 1-5 and 8 at 1e4, 1e5, 1e6 units, with cost per unit and per answer as slopes | G11 | G11 / T142 instrument | MISSING: not pre-registered | units 1e4 -> 1e6 |
| 13 | Improves how it learns (the learning procedure itself gets better, measured on fresh problems) | G10 recursive rung | G10 rung definitions (D1-D8, PR 28) | MISSING: no test defined | generations |
| 14 | Real ARC tasks | none today | `tools/arc_score.py` (symbolic ArcExpert, 3.0% on 400 eval tasks, 2026-07-30) | REPORT ONLY: not the engine | n/a |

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
- **L8-L10.** The exam's own rules (exam sections 6-7): exact match on held-out items; PLANTED control must pass or the
  seed is NOT READ; FRESH and NEUTER must fail or it is a leak red.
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
| M1 | Exam rung X1: held-out compose problems, scorer rule draw, FRESH arm (exam section 9, B1-B4) | 8 | G2/G10, G5, G3 |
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
