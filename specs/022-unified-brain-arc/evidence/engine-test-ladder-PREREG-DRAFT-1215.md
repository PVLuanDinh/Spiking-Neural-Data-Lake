# Engine test ladder: the L-track gates -- PRE-REGISTRATION DRAFT r2 + section 10, 2026-12-15

Status: DRAFT r2, not frozen. r1 was read by lenses A and B (both CONFIRM WITH CHANGES); every finding is folded here
(log in section 9). No seed claimed, nothing run. Designs: `engine-test-ladder-DESIGN-1215.md` (r3) and
`engine-test-ladder-ARC-RECUT-DESIGN-1215.md` (r2 + sections 10-11), PR 106. Asked by Luan 2026-12-15 21:08:51Z;
re-scoped by Luan's ruling 21:33:40Z ("ARC as target, keep engine gates").

## 0. Role: gates for the ARC A-track

| Gate | Required before (an A-level read whose gate failed or did not run is reported, marked `GATE_UNMET:<L>`, and never credited as that A-level's pass) |
|---|---|
| L0 correction channel | A0 |
| L1 learn a taught problem | A1 |
| L4a never forget in sequence | A1, A2 (G-a applies to committed A-levels A0-A2 only) |
| L5 recall in a fresh process | A2's G-e milestone (committed levels only) -- DEFERRED in v1 (section 3) |
| L3 growth | A2 -- DEFERRED (driver owed, G3 F5 lift) |
| L7 combine two solved answers | reported beside A3/A4 (word-problem composition, with exam X1); not a prerequisite |
| L2 hold a cue across a delay | reported beside A-levels; not a prerequisite (ARC tasks are not sequential) |
| L9 reuse a solved rule | A4 -- DEFERRED, blocked on amendment (h) |
| L10, L11 | A5 -- DEFERRED |
| L12 scale | A6 -- DEFERRED (G11) |

## 1. What this pre-registers, and what it does not

Only the ladder's additions: order, committed/fork split, cumulative never-forget re-read, dial sweep, break point,
report. Every pass predicate is its row's own, pointed to. Every read here is **EXPLORATORY**, labelled
`ladder.exploratory.v1` in every record, never cited as its row's read. A forgetting result here is an
**exploratory P4b signal**, sent to the P4b row owner, not a P4b red of record. No frozen pre-registration changes.

## 2. Homes, processes, safety

- Scratch homes only (`substrate/home.py:741` `throwaway_home`), `SNDL_LIVE_HOME_GUARD=1` (`home.py:376-378`),
  scratch `NORD_HOME`. Live lake never opened. Brainstem files untouched.
- **Committed home (L1, L4a)** = one `make_brain(seed, persist=True)` Brain in a scratch home: teaching through
  `brain.correct`, reads through `brain.brain.route` (the B8 path, `taught_campaign` b8_twin's route), learning OFF
  on reads via `taught_problems.read_split`. Its digest = the home's file digest after `save`.
- A fork = a copy of the committed home at a recorded digest; red: fork digest == committed digest when taken, and
  the committed digest is unchanged after the fork's read (`LADDER_FORK_WROTE_HOME`).

## 3. Levels registered in v1 (drivers pinned now)

Drivers: main 43bceb2bd; PR 25 head `claude/project-thread-2qdymg` 1eee62485 (includes PR 105); PR 95 head
`claude/g5-d2-es1-1215` 91d83ac2a. A driver at any other sha is refused (red).

| L | Driver | Home | Problems / dial | Pass (pointer) |
|---|---|---|---|---|
| 0 | `tests/test_g0_correction.py` (G0 a), `tests/test_g0b_route_consumption.py` (G0 b), `tests/test_g0c_learner_persists.py` (G0 c) | n/a (construction gate, no dial) | - | all three green on the sitting's build |
| 1 | committed Brain (section 2), G2 contract via `taught_campaign` semantics (`attempt` :211: `stable` + `future_solved`) | committed | base: `i.S0C0` | G2 `solves_stably` AND `solved` on `future` |
| 4a | the same Brain: teach the next problem, then cold `read_split` of every earlier one on `future` | committed | fixed order of the incumbent's registered "solves" problems: `i.S0C0`, `ii.twin`, `aii`, `ac1d` (`taught_campaign.py:280, 290-291, 297`; no shared texts, checked 2026-12-15; word buckets may still collide, disclosed). Dial N = 2, 3, 4 = how many of that list are taught in order | every earlier problem still `solved`: **4 of 4 seeds** required (never-forget is not k-of-n); any loss reported per seed |
| 2 | `instruments/g5_part_d_cells.pd_cell` (main :325) with `pd_pool` modes carry / reset / neuter_carry, on the PR 25 head | own home per cell (the driver builds it) | F = 1 (`i.S1C0`), 4, 16, 64 (`i.S1C0.f{F}`, PR 105 `DELAYS = (4,16,64)`); other F need a G2 amendment | "holds the cue" = carry correct AND carry > reset under G5's cell rule; carry > neuter_carry REPORTED beside (credits the reservoir only there). The F = 4/16/64 cells come from G5's `g5_part_d_campaign.pd_cell_f(seed, cell)` (AMD-L2, PR 25; calls `pd_cell` unchanged; section 10-11) |
| 7 | `g5_part_d2.compose_dev(seed, "cq.and")` at the D2-CQ counted pins (PR 95 head) | own home (`g5_part_d2.py:1435` builds it); DEV ONLY per its docstring (:1388) until PR 95's counted amendment | none (one composite per ledger) | `cq_seed_met` per seed |

**L5 DEFERRED** (lens B): `g9_recut_run.run_row` (:196) accepts only seed 0 (:42, :165), needs a caller-supplied
`arm` (none ships), builds its own home and reads posed actors, not the chat learner L1 teaches. It enters by
amendment once an arm adaptor and a seed amendment exist and it can read the chat learner's problems.

**L3, L4b, L6, L8-L13 DEFERRED** (driver sha owed). L14 report only.

**Problem-set limit, disclosed:** four problems. An L4a pass at N <= 4 is not stress evidence ("range limited by the
set"). A larger separable family is asked of G2 as an owed row; G10's `gen` problems may enter only by amendment
after their contract is checked.

## 4. Order, cumulation, headline

1. Per sitting (one seed): L0 gate; L1 at base; L4a at base N = 2; then, as independent reads, L2 at base F = 1 and L7.
2. An L1 FAIL makes L4a NOT_RUN (red). Independent reads still run.
3. Cumulative re-read after the last committed level: every committed problem cold on `future`; any loss = the
   sitting's never-forget FAIL (exploratory P4b signal).
4. **v1 headline (L3 NOT RUN; not comparable to the design's headline):** the highest of L0, L1, L4a passed in
   order, with L2 ("holds the cue") and L7 listed as independent reads.

## 5. New code, owner: this thread

- R1 `instruments/ladder_run.py`: calls the drivers above at their pinned shas, never reimplements a predicate;
  fsynced JSON lines with header (git head, driver shas, env key platform|numpy|python, home digests).
- R2 the committed Brain loop for L1/L4a (section 2).
- Landed outside this thread: G5's `pd_cell_f` (AMD-L2, PR 25 7939992a, code df5aa2e8; section 11); L5's arm adaptor + seed
  amendment (G9 owner).
- Reds before any read: (a) planted forgetting stub fails L4a and the cumulative re-read; (b) all-pass stub passes;
  (c) a fork writing the committed home is refused; (d) a record without the exploratory label is refused; (e) live
  home refused; (f) a cue-ignoring stub fails L2; (g) break-point routine on a synthetic non-monotone table returns
  the last pass before the first fail; (h) a FAIL is never replaced by a reserve seed; (i) a driver at another sha is
  refused; (j) L1 FAIL -> L4a NOT_RUN; (k) fork digest == committed digest when taken.

## 6. Dial sweep and break point

- One dial at a time, others at base; every dial point above base on a fork (L4a) or the driver's own home (L2).
- The SAME four sitting seeds at every dial point.
- Steps run upward in the listed order. **Break point = the last passing step before the first failing step.**
  Points above it run only for the report and are never "largest passing".
- Pass at a dial point: k = 3 of n = 4 for L2 (descriptive, never quoted as a rate: it passes a true rate of 0.5
  about 31% of the time, 0.9 about 95%); **4 of 4 for L4a and the cumulative re-read**.
- No break within range -> "no break within range [range]".
- Joint cell (problem count x delay): OWED, not in v1.

## 7. Seeds, reserve, budget, report

- Four sitting seeds from one board block claimed through the coordinator before the first sitting; reserve sized
  from the budget run (one dev seed first), at least 12, used in a fixed order and ONLY for VOID / refusals.
- A refusal repeating on 2 or more seeds at one dial point makes that point NOT READ (not reseeded). Reserve
  exhausted -> the rest of the sweep NOT READ. A FAIL is never reseeded.
- Budget measured on one dev seed and written as a dated line before the block is claimed.
- Record per read: `{label: "ladder.exploratory.v1", seed, level, dial, dial_value, verdict (PASS / FAIL / NOT_RUN /
  VOID / REFUSED:<name> / GATE_UNMET:<L>), predicate_ref, driver, driver_sha, home_digest_before, home_digest_after,
  cost: {presentations, ticks, wall_s, peak_rss}}`.

## 8. Lens questions, answered (r1)

- Q1: register v1 as is; "range limited by the set"; ask G2 for a separable family (owed).
- Q2: k = 3 of 4 is acceptable as a descriptive rule only, never for never-forget (4 of 4).
- Q3: L5 is deferred; when it enters it reads its own home or a digest-checked fork, never the committed home.

## 9. Fold log (r1 -> r2)

Lens A: gate rule `GATE_UNMET` (A1 HIGH); L2 needs carry > reset (A2 HIGH); never-forget 4 of 4 (A3 HIGH); fixed
problem assignment and real range (A4); break point = last pass before first fail, same seeds, reserve order,
repeated-refusal NOT READ, reserve sized from budget (A5); mapping rows A4/A5/A6, G-a/G-e committed only, v1 headline
named (A6); reds f-k (A7); wording "exploratory P4b signal", status line (A8).
Lens B: problem set replaced by the incumbent's registered "solves" problems (B1 HIGH); committed home defined as a
`make_brain(persist=True)` Brain on the B8 path (B2 HIGH); L2 driver = `pd_cell`, F = 1/4/16/64, PD_CELLS amendment
owed (B3 HIGH); L5 deferred (B4 HIGH); L7 own home, DEV ONLY, PR 95 sha pinned (B5); L0 names all three G0 tests
(B6); Q3 answered (B7); shas pinned now (B8).

## 10. Dated update 2026-12-15 ~22:00Z: L2 per the G5 row owner

- Driver: G5 adds the F = 4/16/64 cells beside `pd_cell` through a small wrapper in a new, unbound module that calls
  `pd_cell` unchanged. No `PD_CELLS` amendment. The wrapper's sha is pinned in R1's header when G5 sends it; until
  then L2 above F = 1 is NOT_RUN.
- Arms: carry, reset, neuter_carry, plus `RSTDP_BRAIN` and `RSTDP_BRAIN_SHUF`, which `pd_cell` also needs in its arm
  list (G5). The two RSTDP arms are reported beside; they do not enter the pass rule.
- Pass rule unchanged: carry correct AND carry > reset under G5's cell rule, k = 3 of n = 4 seeds per F.
- Expected break point, written before any read from G5's fixture means (carry / reset / neuter_carry):
  - `i.S1C0`: F = 4 0.898 / 0.5 / 0.898; F = 16 0.621 / 0.5 / 0.734; F = 64 0.566 / 0.5 / 0.734.
  - `i.S1C1` (reported only): F = 4 0.621 / 0.5 / 0.637; F = 16 0.531 / 0.5 / 0.566; F = 64 0.570 / 0.5 / 0.543.
  - Expectation: the break comes after F = 4 for `i.S1C0` (the largest passing delay is 4), and reservoir credit
    (carry > neuter_carry) is mostly null: neuter_carry matches or beats carry at every F except S1C1 F = 64.
  These are fixture means, not counted reads; they set expectations only and change no rule.

## 11. Dated update 2026-12-15 ~22:15Z: L2 driver landed (G5 AMD-L2)

Supersedes section 10's first bullet. Driver = `g5_part_d_campaign.pd_cell_f(seed, cell)` (AMD-L2 on PR 25 head
7939992a; code at df5aa2e8, pinned "df5aa2e8 or later" in R1's header). It registers `S1C0`/`S1C1` `.f4/.f16/.f64`
beside `PD_CELLS` in-process only, calls `pd_cell` unchanged, and restores the registry on return or raise; no D1
bound source is edited. F = 1 is plain `pd_cell("S1C0"/"S1C1")`. R1 supplies the throwaway home per call and runs
ONE cell per process (not thread-safe). `RSTDP_BRAIN` and `RSTDP_BRAIN_SHUF` ride along as receipts only.
Reviews: G5's code lens CONFIRMED (all six cells on seed 261003 matched the screen rows; registry restored
byte-identical); plan lens CONFIRMED WITH CHANGES, folded. The expected break point in section 10 stands; the
reservoir-credit read (carry > neuter_carry) is null at every F except `i.S1C1` F = 64, the open case.
