# G10 capacity family, arm-path growth look: CRITERIA (r1, 2026-12-06)

Status: r0 (PR 28 61d16030) was confirmed by A+B with changes (relayed 02:42Z). r1 folds the changes. REPORT ONLY.
Nothing runs before:
- both reviewers confirm r1 and the build sha;
- the board's FIXTURE seed line is filled.

UNCERTIFIED.

**Label for every row and for the result note: "arm path, not positive control B, not engine binding; cell `a`,
unprotected".**
- It is not counted toward the rung, and it opens nothing on the engine side. PC-B as written, the port screen
  and the judged rung stay behind gate 10 and the reader decision.
- It claims nothing about `combined` or about PC-A's learner.

## Finding recorded for the judged rung

**`combined` cannot bind to the arm path as built.** G3's `TrialFork.probe` refuses `build(seed, "combined")`:
its instance switch closures (`encode`, `_deposit`, `learn_turn`) are not codec values, so `_snapshot` raises
"unsupported checkpoint value". `arm_binds("combined")` returns that text, and `arm_binds("a")` returns True.
- Owed before the judged rung: rebuild `combined` as a fixture subclass the fork can copy, in the form of G3's
  `OWN_LINES_ATTR` cells, with its own reds.

## What it reads

The question is whether the source finds the right units. Per (seed, id) there is one fresh cell-`a` learner per
read, from zero units, with one problem on the port. Four reads per id:

- **FLOOR-a.** `floor_row(seed, pid, cell="a")`: the bare learner taught to the cap (320 presentations), no growth.
  Reported, never a fault.
- **Static PC-A (A0) on `a`.** As signed in amendment 1: full cover at 0.1 x drive, installed with outputs held,
  one read, no pass. With FLOOR-a, this shows both halves for the cell actually used.
- **TARGETED.** `growth_campaign.run_arm("TARGETED", ...)` as built, with G3's values:
  - `EPOCHS` 400 and `T_POST_G`;
  - BATCH9, `K_PRIMARY` and gated, through `Grower.pose_arm`;
  - `BudgetValues(first=tp.FIRST_BUDGET, beta=None)`;
  - `make_admission` with G3's test site, centre and `DENSITY_FIXTURE_PER_MM2`.

  The adapter is `ArmLearner` as built. The instrument's subclass only records the lift witness's size (its
  non-zero Farkas multipliers) at each diagnosis.
- **SHAM.** The same, with outputs held.

Recorded per TARGETED and SHAM run:
- the terminal state; the reading (below); the units admitted; the number of admissions and the batch size;
- every diagnosis as (kind, size, lift-witness size, the certificate's "why");
- every attempt; `future_solved`.
- **Firing sets (A):** each admitted unit's set S over the problem's four items (it fires on item i when it spikes
  on that item's code), the count of distinct S, and how many units fire on 0, 1 or 2+ items.
- **Selectivity (B):** whether each unit is silent on every other served id's texts in the world and on
  filler-only text. Reported over all units, and over the units that fire on at least one item (a unit firing on
  nothing is trivially silent).
- **Lift witness at each admission (A+B):** the first diagnosis after each admission: its kind, and whether the
  lift witness survives (CAPACITY) with its size.
- **k*-cover (A):** whether the admitted units' sets contain a restricted k*-set from the smallest-k search.
  The sets are compared as index sets over the four items.
- **Stop reason (A):** solved / A_MAX idle, terminal / budget spent (`spend_units` + batch > budget) / paused
  before growth (source dry or early stop) / data / other.
- **Over-growth (B):** units at solve or at the cap, against the witness's 4. Every run with more than 4 units
  is reported as harm, because growth cannot be undone.

**Readings.**
- Terminal UNRESOLVED after at least one admission reads **"REFUSED (instrument cannot read units on stack-ON;
  carried certificate owed)"** (B).
- UNSOLVED while every diagnosis read CAPACITY reads **"source did not find a separating set"**. It is reported,
  not judged.
- Otherwise the reading is the loop's state.

**Stack-ON point (A's counts, TARGETED, per family):**
- the runs that reach UNRESOLVED after an admission;
- the size at the first such diagnosis;
- how many end there;
- how many read CAPACITY at every size despite admissions.

## Pre-run lines (A+B confirm, relayed 02:58Z; computed from what the rows already record, driver unchanged)

1. **Over-growth against k\* = 1 as well.** Each run's excess over k\* = 1 (units - 1) is reported beside the
   excess over the witness's 4. The harm bar stays at more than 4 units, as frozen.
2. **Set sizes and LIFTING sets.** A histogram over every admitted unit's firing set by size: 0, 1, 2, 3, 4. A
   count of units on LIFTING sets: for 4-item XOR one unit lifts the problem when its set has size 1, size 3, or
   is a same-label pair. The item order is readout's `_XOR`: (a c, 0), (a d, 1), (b c, 1), (b d, 0), so the
   pairs are {0, 3} and {1, 2}. **The deciding number (B) is how many admitted units fire on a lifting set.**
   The smoke had none of 45. If the run shows the same, the finding is that the source never draws the
   conjunction unit the problem needs.

## Smoke (seed 11 with the guard widened in-test, epochs 40; not data)

On cap4r w0 i0 the run went to terminal UNRESOLVED (REFUSED) at 45 units over 5 admissions:
- the lift witness survived every admission up to 36 units (size 4 each time);
- 26 units fire on all four items and 19 on none; there are 2 distinct sets;
- no unit fires on one item, and k*-cover is false;
- over-growth is 41.

None of this is read as a result. It shows the instrument records what the look asks.

## Fixed before the look

- **Seeds:** a board FIXTURE line inside 9000-9999 (owner RSI, EXPOSED, SPENT after the run), one seed on world 0
  and one on world 1. **Seed line filled: SEEDS.md line 107 = 9920 (world 0) and 9921 (world 1)** (census zero
  hits on all origin refs; SEEDS.md sha256 f49de871...). `ARM_FIXTURE = ((9920, 0), (9921, 1))`, pinned by a red;
  `run_arm_look` refuses any other pair and any seed outside G3's block.
- **Ids:** every served id of cap4r (21) and cap4 (11) in each seed's world, in index order. World 0 runs first.
  Each (seed, world) runs once and is never re-run.
- **Faults:** an exception inside any read is an INSTRUMENT FAULT row, which stops later ids and pairs.
- **Outputs:** rows go to evidence/g10-capacity-arm-path-look/rows.jsonl, through
  `armlook OUT SEED WORLD` then `readarmlook ROWS`, once.
- **Build:** PR 44 `811796ea` (seed line at 811796ea on top of the driver at 617d4a41). That is PR 23 0c1fdd24 merged in as a pure union (3e1e99a9), the table regenerated
  (3eaeec3e), then this driver with reds first in tests/test_capacity_arm_path_look.py.
- **Not read:** PC-B, the port screen, the judged contrast, `combined`, the engine, the chat learner.

## Sample size (P1)

A fixture look, not a measurement.
- Measured SD: none. Effect: none tested; report only.
- Target: 64 (seed, id) pairs (2 seeds x 32 ids), each with FLOOR-a, static A0, TARGETED and SHAM.
- Looks: one. Spending: none. Futility: none (report only). Cap: the two fixture seeds.

## Alongside: the smallest-k search (A; confirmed with one change, folded)

Construction only: the untaught incumbent's frozen code, no learner taught, no seed read. Built in
`capacity_family` (`pool_of`, `search_k`, `smallest_k_id`, `smallest_k_report`, `--smallest-k`) at PR 44 617d4a41.

- **Method.**
  - A unit "fires on S", where S is a set of the four items. It adds one grown key per item, in the
    certificate's own lift form: ("g", j, 1) when it fires, ("g", j, None) when silent.
  - S is in the pool when one threshold unit can pick it out: S against the rest is separable on the frozen lift.
    This bounds every PSP kernel and weight setting from above.
  - The search finds the smallest k <= 4 where some k pool sets leave no Farkas witness.
- **Simplification.** "Fires on S" simplifies what a grown unit with a temporal window can do. Item-dependent
  latencies can only add separating power, so k* here is an upper bound for latency-varying units.
- **Two forms.**
  - Unrestricted: any unit.
  - Restricted (the witness's own rule): also silent on every other served id of the world and on filler-only
    text. Restricted k* is what FIXED-K and the batch size are compared against; it is <= 4 by the existing
    witness.
- **Reds, written first:**
  - hand XOR reaches k* = 1;
  - the two XOR dichotomies are not single units;
  - a planted literal-only pool reaches no k, and is reported as such, not as an error;
  - silence on a text sharing an item's code empties that item's sets;
  - restricted k* >= unrestricted k* and restricted <= 4 on every served id.
- **Result** (evidence/g10-capacity-smallest-k/report.json, computed at 617d4a41): **k* = 1 on every served id of
  both families on worlds 0 and 1, unrestricted and restricted.** In the lift, one selective unit is enough. The
  qualifying single sets include each singleton {i} and some triples. The signed witness uses 4 units, one per
  item. This bounds the comparison and claims nothing about any learner.
