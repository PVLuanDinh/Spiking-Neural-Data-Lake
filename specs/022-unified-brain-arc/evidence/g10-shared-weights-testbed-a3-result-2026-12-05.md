# G10 shared-weights testbed, amendment 3: result (2026-12-05) — table confirmed by both reviewers (19:50Z)

UNCERTIFIED draft, not to merge. Fills no rung. Dev read; no disposition follows from it.

Plan: `g10-shared-weights-testbed-PLAN-2026-12-05.md`, Amendment 3 (r1 frozen before the fixture look; r3
confirmed by both reviewers at 1203737; r4 crash rule at 5860ffa, cleared by both). Seeds: dev 48665-48688
(owner's board, SEEDS.md line 94), written into the plan at 2bf684d before any seed; now SPENT. One read, no
reserve. Run from 2bf684d (commands `fresh3`, `carried3`, `read3`). Fresh rows filed at 3c5ad65 before any
carried row. Rows: `g10-shared-weights-testbed-a3/` (`fresh.jsonl` 576 rows, `carried.jsonl` 2,016 rows,
`reading.json`). No crashed row, no killed process, no re-run. The reading was opened once with the command
written on the plan's seed line (first seed 48665, count 24).

Disclosed: the reviewers' pins on the outside-kill line reached the plan after the fresh rows had run (37
seconds, no kill) and before any carried row.

Stream: problems 0 to 6 with GREET and GOAL; 7 = INTEROCEPT, MEMORY; 8 = ATTENTION, SAFETY; 9 = INTEROCEPT,
MEMORY again; 10 = GREET, GOAL again; every problem on its own all-new words. Cap 320 presentations.

## The two judged cells, each with its own label

**`combined`: ACCEPTED, on all-new words.**
- Retention: zero items of earlier solved problems lost at the end and at the worst epoch, on 24 of 24 seeds.
- Learning: problem 7 solved on 24 of 24 seeds, problem 8 on 24 of 24, problem 9 on 24 of 24, problem 10 on
  24 of 24 (fresh twins 24 of 24 on each, so all four are readable).
- ACCEPTED does not mean "never forgets": zero losses on 24 seeds bounds the per-seed rate of any loss below
  about 12% at 95%.

**`protect.full`: DOES NOT LEARN.**
- Retention: zero items lost, end and worst epoch, 24 of 24 seeds.
- Learning: problem 7 solved on 0 of 24 seeds, problem 8 on 0 of 24, problem 9 on 0 of 24 (not within 80
  passes, 320 presentations); problem 10 (the old pair again) on 24 of 24. Fresh twins 24 of 24 on each.
- All 72 unsolved sittings are listed in `reading.json` beside their fresh twin (every twin solved; mean
  fresh cost 17.7, 21.5, 22.3).
- Items of the unsolved problems (own line): 0 were right at the end of their own sitting, so none could be
  lost later.

"No conflict shown on this stream": does NOT apply (`protect.full` did not solve the later problems), so the
stream posed the conflict it was built for.

The retention read could see a loss: `plant.swap` lost items on 24 of 24 seeds (fewest 12).

## Cost on the later problems (not gating; presentations, carried / fresh / difference with 2 paired SE)

| cell | problem 7 (P1) | problem 8 (P2) | problem 9 (P1 again) | problem 10 (GREET, GOAL again) |
|---|---|---|---|---|
| `combined` | 9.2 / 9.2 / +0.0, 0.5 | 8.8 / 8.8 / +0.0, 0.5 | 10.0 / 9.7 / +0.3, 0.5 | 13.3 / 9.5 / +3.8, 1.6 |
| `protect.full` | 320 / 17.7 (capped, 24 of 24) | 320 / 21.5 (capped) | 320 / 22.3 (capped) | 4.3 / 19.8 / -15.5, 2.7 |

`combined` pays nothing on the three conflicting problems and +3.8 (interval 2.2 to 5.4, above zero, not
wholly under one pass) on the return to the first pair. `protect.full`'s -15.5 at problem 10 is the lean
toward the old pair that amendment 2 named, not carried knowledge.

## Reported, not judged

| cell | earlier solved items lost at the end (seeds losing) | worst epoch | later problems solved (7, 8, 9, 10 of 24) | would read |
|---|---|---|---|---|
| `answer.rows` | 66 (11 seeds) | 243 | 24, 24, 24, 24 | forgets |
| `a` | 479 (24 seeds) | 775 | 24, 24, 24, 24 | forgets |
| `frozenfill` | 673 (24 seeds) | 673 | 24, 24, 24, 24 | forgets |
| `fillfreeze` | 0 | 0 | 0, 0, 0, 24 | does not learn |

- `answer.rows` (the extra cell): faster than fresh on every later problem (14.7, 12.0, 7.3, 7.3 against
  17.7, 21.5, 22.3, 19.8) but it FORGETS: 66 items on 11 of 24 seeds at the end, 243 at the worst epoch. Its
  losses sit on the first seven problems (1, 7, 8, 8, 9, 11, 17 items for problems 0 to 6) and 5 items on
  problems 7 to 9. The pre-written expectation (a loss on the return problems, most likely at 10) is met in
  kind: the loss is of GREET and GOAL problems' items; the rows do not say at which later problem each was
  lost.
- `fillfreeze`: as `protect.full`; 18 items of unsolved problems were right at the end of their own sitting,
  none of those lost later.
- `a`: learns everything at about fresh cost (+3.0, +1.0, +2.7, +6.7) and loses 479 of 960 earlier items.

## Background-line weight per answer after each later problem (mean of 24 seeds)

| cell | after | GREET | GOAL | INTEROCEPT | MEMORY | ATTENTION | SAFETY |
|---|---|---|---|---|---|---|---|
| `combined` | 7, 8, 9, 10 (unchanged) | 1.19 | 1.20 | 1.21 | 1.18 | 1.20 | 1.22 |
| `protect.full` | 7, 8, 9, 10 (unchanged) | 2.63 | 2.62 | 1.17 | 1.17 | 1.18 | 1.18 |
| `answer.rows` | 7 | 1.45 | 1.45 | 1.17 | 1.17 | 1.16 | 1.13 |
| `answer.rows` | 8 | 1.33 | 1.33 | 1.13 | 1.14 | 1.16 | 1.13 |
| `answer.rows` | 9 | 1.28 | 1.30 | 1.13 | 1.14 | 1.10 | 1.08 |
| `answer.rows` | 10 | 1.28 | 1.30 | 1.07 | 1.07 | 1.03 | 1.00 |
| `a` | 7 | 1.74 | 1.75 | 2.67 | 2.68 | 1.18 | 1.18 |
| `a` | 8 | 1.74 | 1.75 | 1.81 | 1.83 | 2.76 | 2.76 |
| `a` | 9 | 1.74 | 1.75 | 2.77 | 2.78 | 2.12 | 2.09 |
| `a` | 10 | 2.36 | 2.37 | 1.88 | 1.88 | 1.76 | 1.77 |

In `combined` no answer ever gains weight on the always-on lines (all six level, about 1.2); in `protect.full`
the old pair keeps a frozen lead of about 1.45; in `a` the lead passes to whichever pair was taught last.
`frozenfill` matches `combined` and `fillfreeze` matches `protect.full` on these lines (in `reading.json`).

## Against the pre-written expectations

- `combined` ACCEPTED, later problems near fresh cost: seen; the return to the first pair cost +3.8.
- `protect.full` does not learn 7 and 8, 9 unsolved too, 10 solved: seen exactly.
- `combined` failing on the return problems (9, 10): not seen.

## Limits (the plan's)

Bare learner; all-new words only (reused words with different answers are outside this read; amendment 1's
stream B cost stands apart); four later problems, two alternative pairs; no growth; 24 seeds; a dev read that
fills no rung; nothing here is a claim about the engine. WHY `combined` pays +3.8 on the return problem is
not measured.

Sample size (P1): as the plan's amendment 3 section: 24 seeds; the co-primaries are counts (zero losses on
every seed; 21 of 24 solved per later problem); both judged cells sit at the extremes (24 of 24 or 0 of 24).

## The reviewers' reading (2026-12-05 19:50Z, both, relayed by the coordinator)

Both reviewers CONFIRM the table at 6d9145f; each recomputed it from the filed rows (reviewer A from all
2,592). `combined` ACCEPTED on all-new words; `protect.full` DOES NOT LEARN. What it means, merged from both:
- `combined` is carried forward as the protection BASELINE, a candidate only. `answer.rows` is dropped (it
  forgot on 11 of 24 seeds). The full freeze does not appear as G10's protection in any later plan.
- It is "no forgetting, no harm", NOT compounding: its cost on new problems equals a fresh learner's, and the
  return problem cost +3.8, cause unmeasured. No disposition follows; it fills no rung.
- Must not be claimed: "never forgets" (0 on 24 seeds bounds the per-seed loss rate below about 12%);
  anything about reused words, growth, the engine, the live learner, or "recursive"; that any partial release
  is safe. `combined` is TOLD which lines are always on; an engine form would have to find them itself and
  does not exist yet. Adopting the setting on the live chat learner is the owner's own yes.
Next, in order, each with its own pre-data text and board seeds through the coordinator: (1) reused words
with conflicting answers (stream B) under `combined` (Amendment 4 in the plan file); (2) the same read with
growth once the real binding exists; (3) a comparison with G3's own retention guard (trial then commit) so
the engine ends with ONE never-forget mechanism (P2); (4) a fixture look at the +3.8 return cost, criteria
first (`g10-return-cost-look-CRITERIA-2026-12-05.md`); (5) about 59 seeds before any rung-filling retention
claim at 5%.

**Platform key (dated line, 2026-12-06, A's condition relayed 05:34Z):** computed in a cloud container on 2026-12-05; that container's exact native sha and BLAS build were not recorded at the time. The current container key is: Linux 6.18.44 x86_64, glibc 2.39, CPython 3.14.6 free-threaded; native module `_native.cpython-314t-x86_64-linux-gnu.so` sha256 62bb43d42ca5bbae2835287e47037b72b280f66e7c3816ffc12e007ed847d601; numpy 2.5.5 / scipy 1.18.1 with scipy-openblas 0.3.34.237.2. If a cross-platform check finds a discrete difference (a crossing or latency flipped by a last-bit float), these results do not transfer automatically to the live brain.
