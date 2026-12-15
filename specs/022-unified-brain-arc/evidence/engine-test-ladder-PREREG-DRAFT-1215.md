# Engine test ladder -- PRE-REGISTRATION DRAFT r1 (L-track gates), 2026-12-15

Status: DRAFT r0, not frozen. No seed claimed, nothing run. Design: `engine-test-ladder-DESIGN-1215.md` (PR 106, r3 at
d0911b06d; its sections 7-9 govern its earlier sections). Asked by Luan 2026-12-15 21:08:51Z ("designed the whole test
set for the entire engine plan according to difficulty level to stress test the brain"); the coordinator assigned the
pre-registration and runner to this thread 21:21Z.

## 0a. Role after Luan's ruling (2026-12-15 21:33:40Z, "ARC as target, keep engine gates")

This document now pre-registers the **L-track gates**: the engine checks that the ARC-shaped A-levels
(`engine-test-ladder-ARC-RECUT-DESIGN-1215.md`, r2 + sections 10-11) depend on. Gate-to-A mapping (from the re-cut):

| Gate (this doc) | Required before |
|---|---|
| L0 correction channel | A0 |
| L1 learn a taught problem | A1 |
| L4a never forget in sequence (committed) | A1 onward (the A-level G-a re-read is the same check on grid tasks) |
| L2 hold a cue across a delay | reported beside A-levels (ARC tasks are not sequential); not a prerequisite |
| L5 recall in a fresh process | A-level G-e at milestones (committed levels) |
| L7 combine two solved answers | reported beside A3/A4 (word-problem composition gate, with exam X1) |
| L3 growth (deferred, driver owed) | A2 (position rules need what the current weights cannot do) |

A gate failing does not stop the A-track from being read; it is reported with every A-level result so a failure can
be localised (the reason Luan's option kept the gates).

## 1. What this pre-registers, and what it does not

It registers ONLY the ladder's own additions: the order, the committed/fork split, the cumulative never-forget
re-read, the dial sweep and its break-point rule, and the report. Every level's pass predicate is its row's own,
pointed to, never restated or changed. Every read made under this document is **EXPLORATORY**, labelled
`ladder.exploratory.v1` in every record, and is never cited as its row's read (design 7 A-B2). A level enters the
ladder only when its driver exists at a recorded sha; v1 registers the levels whose drivers exist today (section 3).
Others enter by a dated amendment naming the driver sha, with two lenses.

## 2. Homes, processes, safety

- Every sitting runs in a scratch home (`throwaway_home()`), `SNDL_LIVE_HOME_GUARD=1`, scratch `NORD_HOME`. The live
  lake is never opened (live-lake safety rule, Dec 11).
- One sitting = one seed = one committed home. Fork levels and every dial point above base run on a COPY of the
  committed home taken at a recorded digest, discarded after (design 7 A-B1, A-B3).
- Nothing touches the five brainstem safety files.

## 3. Levels registered in v1 (driver exists), in headline order

| L | Driver (sha recorded at freeze) | Committed / fork | Base dial | Dial steps | Pass predicate (pointer) |
|---|---|---|---|---|---|
| 0 | `tests/test_g0_correction.py` reds, as a construction gate (not a dial level) | committed | 1 correction | none | G0 (a)(b)(c) reds green on the sitting's build |
| 1 | `instruments/taught_campaign.py` canonical incumbent through G0's channel; `taught_problems.read_split` | committed | 1 problem | n_sep = 1, 2, 3 over the registered separable set {i.S0C0, i.S1C0, ii.twin} (in this order) | G2 contract `solves_stably` + `solved` on `future` |
| 2 | G5 D1 cell runner (`g5_readout_cells.run_cells`, PR 25 line) on G2 2.21's varied-filler delayed-cue cell (PR 105 line) | fork | F = 1 | F = 1, 2, 4, 8, 16, 32, 64, 128 | "holds the cue" = carry arm correct per G5's cell rule; "reservoir holds it" (carry beats neuter_carry) REPORTED beside, never a pass condition of the ladder |
| 4a | NEW thin loop (section 5, R1): teach problem k, then cold `read_split` of every earlier problem on `future`, learning OFF | committed | N = 2 | N = 2, 3 (limited by the separable set) | every earlier problem still `solved`; any loss = L4a FAIL and a P4b red for the sitting |
| 5 | `instruments/g9_recut_run.run_row` (E-RET: fresh process answers the FIRST problem, learning OFF, no regrowth) | fork | problems before restart = 1 | 1, 2, 3 | E-RET's own predicate; VOID / `E_RET_TAUGHT` refusals reported as named, never as fail |
| 7 | `g5_part_d2.compose_dev` cq.and at the D2-CQ counted pins (PR 95 line) | fork | 1 composite | none in v1 (one composite per ledger, amendment (h)) | `cq_seed_met` per seed; "supplied by construction": role born toward GREET, parts released |

Deferred to amendments (driver sha owed): L3 (G3 growth sitting, PR 102 line, after the F5 lift), L4b (needs L3),
L6 (G9 re-cut freeze), L8 (exam X1, build notes B0-B5), L9-L13, L12 (G11). L14 is report-only (`tools/arc_score.py`,
symbolic, not the engine).

## 4. Order, cumulation, headline

1. Per sitting: L0 gate, then L1 at base, L4a at base, L2 at base (fork), L5 at base (fork), L7 (fork).
   L1 and L4a teach the committed home; L2, L5 and L7 never write back to it.
2. A level whose base read FAILS stops the committed chain (later committed levels are NOT RUN, recorded as such);
   fork levels whose predecessors in design 7's graph passed still run and are reported as independent reads.
3. **Cumulative re-read:** after the last committed level, every committed problem is re-read cold on `future`.
   Any loss = the sitting's L4 FAIL (design 5's "P4b at every level").
4. **Headline** = the highest level in the order L0, L1, L2, L4a, L5, L7 whose base read passed with every design-7
   predecessor passed. L2 counts only as "holds the cue" (design 8). Independent reads are listed beside.

## 5. New code (the only code this pre-registration asks for), owner: this thread

- R1 `instruments/ladder_run.py`: thin driver. Calls the drivers in section 3 at their frozen shas, never
  reimplements a predicate; writes one JSON line per read (schema in section 7), fsynced, header with git head,
  driver shas, env key (platform | numpy | python), home digests.
- R2 the L4a loop (inside R1): teach via G0's channel as `taught_campaign` does; cold reads via `read_split`.
- Reds before any read: (a) a planted forgetting fixture (a stub learner that drops problem 1 after problem 2)
  makes L4a FAIL and the cumulative re-read FAIL; (b) a stub that passes everything passes; (c) a fork level that
  writes to the committed home is refused (`LADDER_FORK_WROTE_HOME`, home digest before/after); (d) a record
  without the exploratory label is refused by the reader; (e) the live home is refused.

## 6. Dial sweep and break point

- One dial at a time, every other dial at base, each dial point on a fork of the post-base committed state.
- Steps are run upward in the listed order and stop at the first point whose pass count is below k.
- **Break point** = the largest dial value with at least k = 3 of n = 4 sitting seeds passing. Non-monotone results
  (a pass above a fail, from extra points run for the report only) are reported, never smoothed.
- A level with no failing dial point within its listed steps reports "no break within range" with the range.
- The owed report-only joint cell (problem count x delay, design 7 A Q4) is registered here as OWED, not run in v1.

## 7. Seeds, budget, report

- Seeds: n = 4 sitting seeds for the base pass and every dial point, from one board block claimed through the
  coordinator before the first sitting (proposed size 16: 4 sitting + 12 reserve for VOID only). Reserve never
  replaces a FAIL. Seed keys passed to each driver are the driver's own (no new seed streams in the drivers).
- Budget (estimate, to be measured on one dev seed first and written as a dated line): L1/L4a minutes per problem;
  L2 ~40 cells x 8 F steps; L5 one fresh process per point; L7 ~7.5 min per seed (D2-CQ). Runs where the coordinator
  sends them (cloud for small, PC for heavy).
- Record per read: `{label: "ladder.exploratory.v1", seed, level, dial, dial_value, arm(s), verdict (PASS / FAIL /
  NOT_RUN / VOID / REFUSED + name), predicate_ref, driver_sha, home_digest_before, home_digest_after, cost:
  {presentations, ticks, wall_s, peak_rss}}`.
- Report: headline per seed and pooled (k of n), break point per level, cumulative re-read, independent reads, costs.

## 8. Questions for the lenses

- Q1. Is L4a at N <= 3 (the registered separable set's size) too small to stress anything? Options: wait for a larger
  separable family by G2 amendment, or use G10's generated `gen` problems if their contract allows (recommend:
  register v1 as is, report "range limited by the set", and ask G2 for a separable family as an owed row).
- Q2. Is k = 3 of n = 4 the right break-point rule for exploratory reads?
- Q3. Should L5 run on the committed home (it reads in a fresh process and must not teach) rather than a fork?
