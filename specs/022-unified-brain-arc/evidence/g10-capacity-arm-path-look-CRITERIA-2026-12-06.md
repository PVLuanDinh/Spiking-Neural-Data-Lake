# G10 capacity family, arm-path growth look: CRITERIA (r0, 2026-12-06)

Status: r0, criteria only, for A+B. REPORT ONLY. Nothing is built or run before both confirm these criteria, the
two open binding items below are settled, the fixture seeds are on the board, and the build sha is pinned.
UNCERTIFIED. Asked for by A+B (relayed 02:36Z) after the signed BOTH HALVES SHOWN on PC-A amendment 1
(g10-capacity-bare-fails-a1-RESULT-2026-12-06.md, PR 28 31b23323 / 8441ccec).

**Label for everything this look reports: "arm path, not positive control B, not engine binding".** It is not
counted toward the rung. It opens nothing on the engine side: PC-B as written, the port screen and the judged rung
stay behind gate 10 and the reader decision.

## What it reads

Does G3's growth loop, as built, grow and solve capacity-family problems from zero units on a testbed learner, when
it runs through `ArmLearner`? `ArmLearner` diagnoses and teaches the same learner, so gate 10 does not block this.
And how often does growth stop at UNRESOLVED once units are admitted (the stack-ON point)?

Per (seed, id): a fresh learner, zero units, one problem on the port (the port holds one problem).

- **FLOOR-a.** The bare learner taught to the cap with no growth, as `floor_row` does (cap 320 presentations), on
  the learner the loop runs on. This is needed because FLOOR was signed on `combined`, and the loop cannot run on
  `combined` (binding item 1). A FLOOR-a solve is reported beside that id's growth rows. It is not an instrument
  fault here, because this look gates nothing.
- **TARGETED.** `growth_campaign.run_arm("TARGETED", ...)` as built, with every value at G3's registered value:
  - `epochs = EPOCHS` (400) and `t_post_g = T_POST_G`;
  - `unit_arm = "BATCH9"`, `unit_k = K_PRIMARY` and `gated = True`, through `Grower.pose_arm`;
  - the ledger at `BudgetValues(first=tp.FIRST_BUDGET, beta=None)`;
  - `make_admission` with the site, centre and fixture density G3's own tests use (`DENSITY_FIXTURE_PER_MM2`).
- **SHAM.** The same, with outputs held (`hold_outputs=True`). It separates "the units carried the solve" from
  "more teaching epochs did".

Recorded per run:
- the terminal state (SOLVED / UNSOLVED / UNRESOLVED / any other the loop returns) and the units admitted;
- every diagnosis in order, as (kind, size), and every attempt, as (size, epochs, solved);
- `future_solved` when solved.

**Stack-ON reading (B's rule).** The testbed learner is stack-ON. A run whose terminal state is UNRESOLVED after
at least one admission reads **"REFUSED (instrument cannot read units on stack-ON; carried certificate owed)"**,
never UNSOLVED and never a solve.

**Stack-ON point (A's count).** Per family, the look counts:
- how many TARGETED runs reach an UNRESOLVED diagnosis after an admission;
- the segment size at the first such diagnosis;
- how many of those end there (terminal UNRESOLVED);
- how many of them still read CAPACITY at every size, even after admissions.

## Binding (how the testbed learner meets G3's code)

1. **The fork probe refuses `combined`.** Checked on a scratch merge of PR 44 80aa4908 with PR 23 00b4f45f, not
   pushed, seed 11. `TrialFork.probe` (growth_campaign.py, the probe at about lines 395-418 on 00b4f45f) refuses
   `build(11, "combined")`. Its instance switch closures (`encode`, `_deposit`, `learn_turn`) are not codec
   values: `_snapshot` raises "unsupported checkpoint value: builtins.function". `build(11, "a")` (no switches)
   passes the probe.
   - **Proposed:** run the look on cell `a`, and report `combined` as "cannot bind to the arm path as built".
   - The alternative is to rebuild `combined`'s switches as a fixture-side subclass whose attributes the fork
     copies, the way G3's own-lines cells do (`OWN_LINES_ATTR`). That is a testbed build in its own right, with
     its own reds. It is not proposed here.
   - Cell `a` has no protection. That does not matter for one problem from zero units on a fresh learner, but the
     look says nothing about `combined`.
2. **Seed block.** `make_admission` and `ArmLearner` accept only G3's block (9000-9999) or the join contrast's
   named block (`growth_loop.seed_block`). A testbed fixture seed outside both is refused. `growth_loop.py` is
   G3's file, so this look does not edit it.
   - **Ask (to G3 via the coordinator):** add a dated, named testbed-look block to `seed_block`, accepted only
     when this look's caller passes it, in the same form as `JOIN_CONTRAST_BLOCK`. The other option is for the
     board to place this look's FIXTURE seeds inside G3's block, if G3 agrees.
3. **Build home.** The arm path with the fork, gate 10's reader and the current loop is on PR 23, which is 356
   commits ahead of PR 44's base. The scratch merge has three conflicts, and each is two independent additions:
   - `engine/brain.py`: PR 40's harness-settings init lines next to PR 23's `_g9_port_mode` line;
   - `gates/dormancy_gate.py`: rows next to rows;
   - `tests/test_g8_move_gate.py`: two count comments; the count must be re-measured.

   The capacity table must also be regenerated, because the merge moves the `capacity_certificate` and
   `interaction_learning` blobs. On the scratch merge only the provenance shas change, and the goldens hold.
   - **Ask:** may PR 44 take this re-merge with the union resolution (both sides kept verbatim, no new line in
     `brain.py`)? Or does the stack owner resolve `brain.py`? This thread does not author `brain.py` lines.

## Instrument smoke (not data)

On the scratch merge: seed 11, cell `a`, `epochs = 80` rather than 400, a monkeypatched seed guard, and the first
id of each family, world 0. Recorded only to show the instrument runs.
- cap4 i0: UNSOLVED with 45 units; CAPACITY at every size.
- cap4r i0: terminal UNRESOLVED with 27 units; CAPACITY at 0, 9 and 18, then UNRESOLVED.

None of this is read as a result.

## Fixed before the look

- Families and ids: every served id of cap4r (21) and cap4 (11) in each fixture seed's world.
- Seeds: two FIXTURE seeds, one on world 0 and one on world 1, asked of the board once these criteria are
  confirmed. Order: world 0 seed first. Each (seed, id, arm) runs once and is never re-run.
- A stored INSTRUMENT FAULT row stops later pairs. An exception inside the loop is an INSTRUMENT FAULT row.
- Rows file: evidence/g10-capacity-arm-path-look/rows.jsonl. Reading: per family and arm, counts of each
  terminal state, admitted sizes, and A's stack-ON counts. FLOOR-a solves are reported beside.
- Not read: PC-B, the port screen, the judged contrast, `combined`, the engine, the chat learner.

## Sample size (P1)

A fixture look, not a measurement.
- Measured SD: none. Effect: none tested; report only.
- Target: 64 (seed, id) pairs (2 seeds x 32 ids), each with FLOOR-a, TARGETED and SHAM.
- Looks: one. Spending: none. Futility: none (report only). Cap: the two fixture seeds.

## Alongside: the smallest-k search (A; owed before the judged rung's pre-registration freezes)

Construction only: no learner is taught and no seed is read. It is built on the same untaught encoder (fixed keys)
that the CAPACITY proof uses.

For each served id of both families on worlds 0 and 1, the search finds the smallest k such that k added units
make the id's four items separable under the same exact rational check the proof uses (`check_farkas`).
- A unit is a single threshold unit on the item codes, so it fires on a set S of the four items that one
  threshold unit can pick out. The candidate pool is every such S (the linearly separable dichotomies of the four
  codes), each a 0/1 column added to the code matrix.
- The search runs k = 1, 2, 3, 4 in order and stops at the first k where some k-subset of the pool makes the check
  return SEPARABLE.
- Reported per family and world: the distribution of k*, the sets S that reach it, and any id where no k <= 4
  reaches separability. Such an id is reported, and is not an error.
- k* bounds what the judged rung's FIXED-K reference and the loop's batch size can be compared against. It is a
  property of the codes and says nothing about any learner.

Built in `instruments/capacity_family.py` with reds first: a hand-made XOR fixture where one conjunction unit is
enough (k* = 1), and a planted case that needs more. It is not run until A+B confirm this text.
