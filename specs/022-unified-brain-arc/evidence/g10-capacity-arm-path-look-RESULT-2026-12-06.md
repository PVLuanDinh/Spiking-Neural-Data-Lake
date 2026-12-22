# G10 capacity family, arm-path growth look: RESULT (SIGNED by A+B, relayed 04:48Z, at abf0b65d)

**Signed reading (A+B, merged):** the TARGETED source shows no source quality on this family. It almost never
admits a lifting unit: 2 of 1,476 (SHAM 0 of 1,647), and both on runs that read REFUSED. Every run in both arms
grew 9 to 45 units where 1 is enough, which is harm. TARGETED's 3 solves came through a mechanism that was NOT
MEASURED (latency not recorded). Nothing is claimed about PC-B, the engine or the judged rung. A+B recomputed every
number from rows.jsonl.

**Corrections folded (A+B, 04:48Z):**
1. The stack-ON refusals are NOT decision P. All 198 UNRESOLVED readings give the old reason "the constraint list
   is derived for the stack OFF only (point 7)". The run's tree (dd835f59) has no `stack_basis` and predates the
   stack-ON carried certificate (PR 23 9628d790 -> f14fb5e2). These readings are the blanket refusal from before
   that certificate existed. They will not read the same once PR 44 carries f14fb5e2.
2. Over-growth is HARM under the criteria in BOTH arms: every run is above 4 units, with an excess over k* = 1 of
   at least 8. It is not merely a description.
3. 3 vs 0 solves is not a contrast (Fisher two-sided p about 0.24). The look claims none; the solves are counts
   only.
4. All eight 2-item units fire on mixed-label pairs, so none of them lifts. Lifting units: 2 of 1,476 TARGETED
   (cap4 i0 {1,2,3}, cap4 i40 {0}); SHAM 0 of 1,647.

**Label: arm path, not positive control B, not engine binding; cell `a`, unprotected.** Report only. It is not
counted toward the rung and opens nothing on the engine side. It claims nothing about `combined` or PC-A's
learner.

- Criteria: g10-capacity-arm-path-look-CRITERIA-2026-12-06.md, r1 (PR 28 73961e61), with the pre-run lines at
  017e73fc. A+B confirmed them at 02:58Z.
- Build: PR 44 `811796ea`, run from dd835f59, which has the same tree. The worktree was clean.
- Seeds: SEEDS.md line 107. 9920 on world 0 ran first (about 62 min), then 9921 on world 1 (about 45 min). Each ran
  ONCE. Then `readarmlook` once. Both seeds are now SPENT.
- Files in g10-capacity-arm-path-look/:
  - rows.jsonl: 64 rows, 21 cap4r + 11 cap4 per seed. No INSTRUMENT FAULT.
  - reading.json: the driver's reading.
  - prerun-lines.json: the two pre-run lines, computed from the rows as recorded (/tmp script, no new read).

## Table (both seeds together; TARGETED / SHAM)

| | cap4r (42 ids) | cap4 (22 ids) |
|---|---|---|
| FLOOR-a solved | 0/42 (best 0.75 or 0.50) | 0/22 |
| static PC-A (A0) on `a` solved | 42/42 | 22/22 |
| TARGETED SOLVED | 2 (future solved on both) | 1 (future solved) |
| TARGETED REFUSED (stack-ON, terminal UNRESOLVED after admission) | 31 | 17 |
| TARGETED "source did not find a separating set" | 9 | 4 |
| SHAM SOLVED / REFUSED / source-not-found | 0 / 28 / 14 | 0 / 18 / 4 |
| TARGETED units admitted (total; per run 9 to 45) | 972 | 504 |
| over-growth runs (more than 4 units): TARGETED / SHAM | 42/42 / 42/42 | 22/22 / 22/22 |
| excess over k* = 1, TARGETED (runs) | 8: 15, 17: 11, 26: 4, 35: 1, 44: 11 | 8: 7, 17: 6, 26: 3, 35: 2, 44: 4 |
| stop reason, TARGETED | A_MAX idle 48, budget spent 13, solved 3 (both families) | |
| stop reason, SHAM | A_MAX idle 46, budget spent 18 (both families) | |

## The deciding number (B): units on a LIFTING set

| | set sizes 0 / 1 / 2 / 3 / 4 | lifting units | runs with one | k*-cover |
|---|---|---|---|---|
| cap4r TARGETED | 499 / 0 / 3 / 0 / 470 | **0** | 0 | 0 |
| cap4 TARGETED | 255 / 1 / 5 / 1 / 242 | **2** (both selective) | 2 | 2 |
| cap4r SHAM | 545 / 0 / 0 / 0 / 589 | 0 | 0 | 0 |
| cap4 SHAM | 245 / 0 / 0 / 0 / 268 | 0 | 0 | 0 |

- Lifting = set size 1 or 3, or a same-label pair ({0,3} or {1,2}).
- Of 1,476 TARGETED units, 2 fire on a lifting set: {1,2,3} on 9920 cap4 i0 and {0} on 9921 cap4 i40. Both runs
  end REFUSED, at 27 and 18 units.
- Almost every admitted unit fires on all four items or on none. Of the units that fire on at least one item, 3
  are selective (silent on the world's other ids and on filler), all in cap4.
- **Author's reading:** under the "fires on S" form, the source as built almost never draws the conjunction unit
  the problem needs (2 of 1,476 units, and 0 on cap4r).

## The three TARGETED solves (reported, not explained)

| run | units | firing sets | diagnoses |
|---|---|---|---|
| 9920 cap4r i10 | 18 | 11 on all four items, 7 on none | CAPACITY at 0 and 9, then UNRESOLVED at 18 |
| 9920 cap4 i30 | 18 | 12 on all four items, 6 on none | CAPACITY at 0 and 9, then UNRESOLVED at 18 |
| 9921 cap4r i70 | 9 | 4 on all four items, 5 on none | UNRESOLVED at 9 |

- None of these runs has a lifting set, and k*-cover is false on all three.
- These solves sit outside the "fires on S" form. Units that fire on every item can still separate through
  item-dependent latencies. The criteria flagged that simplification: the rows record firing, not latency.
- So these solves are units that fire on all four items yet separate, **mechanism NOT MEASURED**. Measuring it
  would need the per-item latencies, which the rows do not hold. No run is repeated.

## Stack-ON point (A's counts, TARGETED)

| | reach UNRESOLVED after an admission | end there | CAPACITY at every size |
|---|---|---|---|
| cap4r | 33 | 31 | 9 |
| cap4 | 18 | 17 | 4 |

- First size at UNRESOLVED: 9 to 45 (lists in reading.json).
- Lift witness after each admission: CAPACITY on 113 of the 164 admissions, every time with a witness of size 4
  (the units left the inseparability proof intact). UNRESOLVED on 51.
- "End there but not counted as reaching" is impossible: each REFUSED run reached UNRESOLVED after an admission.
  The 2 cap4r runs that reached it and did not end there are among the solves.

## What this does and does not say

**Says** (testbed, cell `a`, two fixture seeds, G3's loop as built through ArmLearner):
- from zero units the loop solved 3 of 64 problems under TARGETED and 0 under SHAM;
- every run grew past the 4-unit harm bar (9 to 45 units; excess over k* = 1 of at least 8);
- most runs ended REFUSED on the stack-ON certificate limit;
- the source almost never drew a unit firing on a lifting set.

**Does not say:** anything about `combined`, the engine, the chat learner, PC-B, the port screen, the judged rung,
or why the three solves solved. Seeds 9920 and 9921 are SPENT.

**Platform key (dated line, 2026-12-06, A's condition relayed 05:34Z):** computed on the cloud key: Linux 6.18.44 x86_64, glibc 2.39, CPython 3.14.6 free-threaded; native module `_native.cpython-314t-x86_64-linux-gnu.so` sha256 62bb43d42ca5bbae2835287e47037b72b280f66e7c3816ffc12e007ed847d601; numpy 2.5.5 / scipy 1.18.1 with scipy-openblas 0.3.34.237.2. The latency why-look replay ran on a worktree with no native module present (not loaded) and reproduced the spent rows byte for byte. If a cross-platform check finds a discrete difference (a crossing or latency flipped by a last-bit float), these results do not transfer automatically to the live brain.
