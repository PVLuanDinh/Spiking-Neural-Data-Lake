# G3 composite budget: one composite's problems budgeted together, without beta (design r0, 2026-12-15)

Owner: G3 (PR 23, branch claude/project-thread-sc86l2). Asked by the coordinator (03:57Z) and G5 (03:57Z) after
amendment (h) point 9 (892a1fb5f): BETA stays None, so G5 D2's composite (parts ii.xor + ii.twin, Q = c1d over them)
cannot open its second and third problems on one ledger after the first part solves with positive spend. Settled on
two reviewer lenses under Luan's 2026-12-11 rule. PRE-DATA: no seed is read for it; nothing here sets BETA.
Disclosure (lens A): the author knew G5's dev seed 9901 spends (45 + 18 + 1 units) when choosing per-member `first`
(sec 4 Q1, sec 5). Current text: r1 (sec 5) as built (sec 6), with the as-built folds in sec 7.

## 1. The gap (code at PR 23 6cf953e41 = held batch 5f6dd2888 for the Ledger)

- `Ledger.budget_for` (growth_loop.py:288-310): a problem's budget is fixed at its `open` row; `first` while
  `baseline()` is None, else beta x baseline. With beta None and a baseline, `taught_problems.budget` raises.
- `baseline()` (:271-278) = median spend of SOLVED problems with positive spend, over every opened problem.
- A composite's members are not a sequence. Q reads its parts' answers; the parts and Q are one task posed together.
  Today the ledger has no way to say so, so the only routes are "open early to dodge the baseline" (v2pre: not a
  rule, never counted, (h) point 9) or waiting for (h)'s read.

## 2. The rule (proposed)

1. **One composite open row set.** `Ledger.open_composite(composite_id, members)` writes, in one call and in member
   order, an `open` row for every member, each carrying `composite = composite_id`, then one `composite_open`
   event row (`kind: "composite"`, id, ordered member ids, n_codes per member, the baseline seen = None). The
   composite id is the LAST member (Q), the parts come first.
2. **Allowed only before any baseline.** Refused (LedgerError, no row written) unless `baseline()` is None at the
   call, every member is unopened, there are at least 2 parts + Q, ids are distinct, and none is the standing
   percept problem. So it never stands in for beta: once a ledger has a positive-spend solve, a composite needs
   beta like any problem. Refused, too, if any composite_open row already exists on the ledger (one composite per
   ledger until (h); widening that needs its own dated line).
3. **Budgets.** Each member's open row carries `first` (the 2.7 rule "first while no positive-spend solve exists",
   applied at the single open instant every member shares). No member's budget depends on another member's spend.
4. **Baseline.** Composite members never enter `baseline()` one by one. When every member is SOLVED, the composite
   enters as ONE entry: the SUM of its members' positive spend. Until then its members contribute nothing. (So a
   later beta read sees the composite as one problem, at its whole cost.)
5. **Nothing else changes.** k_max, new_teaching, attempts, retire, the readiness refusal, `open_problem` (which
   returns an already-open member's record unchanged, so G5's `_bind_q` and the loop's own open call are no-ops on
   members), BETA = None, amendment (h).
6. **Restart.** The fold reads only rows; the composite row is replayed by `problem_ids`/`baseline` from the lake,
   so a restarted ledger answers the same.

## 3. Reds (intents committed before the build)

- C1 open_composite on a fresh ledger writes one open row per member at `first`, `composite` set, then the
  composite row; parts then Q in order.
- C2 refused with a baseline present (a solved positive-spend problem first); no row written (lake byte-equal).
- C3 refused: a member already open; fewer than 2 parts; duplicate ids; the percept id; a second composite.
- C4 baseline: a solved member alone adds nothing; all members solved adds one entry = sum of positive spend.
  A plain problem solved beside it keeps its own entry; median over both.
- C5 G5's order works: open_composite, part 1 solves with spend, parts 2 and Q still run under `first`;
  `open_problem` on a member returns its record and writes nothing.
- C6 a plain problem opened AFTER a composite member solved still raises "BETA is unset" (no widening).
- C7 restart: a new Ledger on the same lake folds the same budgets and baseline.

## 4. Questions for the lenses

- Q1 Per-member `first` (recommended) vs one pooled `first` for the whole composite (would have refused 9901's
  45 + 18 + 1 = 64 units).
- Q2 Baseline as one summed entry on full solve (recommended) vs members entering separately vs never.
- Q3 One composite per ledger until (h) (recommended) vs any number before the first baseline.
- Q4 Does G5 D2's counted run need anything else from G3 (e.g. a record that the composite was opened by this
  rule, read off the composite row)?

## 5. r1: both lenses' changes (A and B, 2026-12-15 ~04:10Z, both CONFIRM WITH CHANGES; folded, supersedes sec 2-3 where they differ)

Disclosure (A): the r0 author knew G5's dev seed 9901 spends (45 + 18 + 1 = 64 units) when writing Q1; per-member
`first` was chosen knowing a pooled `first` would refuse that dev seed. No other seed was read.

1. **Row order and torn writes (A3, B3).** The `composite` row is written FIRST, then the member open rows. The fold
   (`Ledger.composite_groups`) raises LedgerError ("COMPOSITE_TORN") when a composite row lacks any member's open row
   or a member open row names a composite with no row or a different member list. A torn ledger refuses every
   further open (fail closed); it never leaves members outside the baseline while plain problems open at `first`.
2. **Who may still open at `first` (A2, B1).** The plain-problem test becomes "needs beta = a SOLVED problem with
   positive spend exists on this ledger" (composite members included), not "baseline() is None". So a plain
   problem opened after any member solved raises "BETA is unset" exactly as before; C6 holds. On a ledger without
   composite rows this is byte-identical to today (every positive SOLVED entered the baseline).
3. **open_composite allowed only while no positive-spend SOLVED problem exists** (same test as 2), plus r0's
   refusals (members unopened, >= 2 parts + Q, distinct, no percept id, one composite per ledger).
4. **n_codes (B2).** open_composite applies the `budget < n_codes` refusal to each member against `first`, with
   n_codes the caller passes from the SAME seed pose_taught uses (`problem.n_teach_codes(factory["seed"])`,
   grower.py:1554). An already-open member's n_codes is never re-read (unchanged).
5. **Tie to the bind (A1, B).** A live bind of a composite actor Q (`factory["composite"]`) on a Brain whose grower
   ledger holds a composite row for Q is refused ("COMPOSITE_BUDGET_MISMATCH") unless
   `factory["composite"]["parts"] + [Q]` equals that row's members, in order. Live door only (brain.py posed door
   beside TEACH_KEY_MISMATCH), never on replay. `Ledger.composite(qid)` is the reader.
6. **Fake composites (A1).** There is no registry of composite problems to check against, so the rule is held by
   (a) the bind tie (5), (b) a static red: `open_composite` has no caller in src outside an allow-list
   (instruments/g5_part_d2.py only), and (c) the counted record copying the composite row (8). Disclosed: a test
   or instrument could still open a composite and never bind Q; such a run is not a composite run and is never
   counted.
7. **Baseline (B4) and (h) (A5).** `baseline()` adds one entry per composite only when every member is SOLVED and the
   summed spend is positive. A ledger with a composite row is never a setting-half or check-half seed of
   amendment (h), and its summed entry is not (h)'s m. Each member keeps k_max fresh budgets at its own `first`
   (up to 3 x 52 each). B notes G5's driver never writes SOLVED for Q, so in D2 the composite never enters the
   baseline and point 2 is what holds the line.
8. **What G5's counted amendment must say (A Q4, B Q4).** Cite this rule's commit; call `open_composite` before the
   first part is posed; copy the composite row (read through `Ledger.composite(qid)`) into the result; void a run
   whose bound parts differ from that row; state every budget is `first`, not beta, and claim nothing about
   sequence budgeting or beta.

Reds (replace sec 3): C1 order + budgets; C2 refused after a positive-spend SOLVED problem (plain or member), lake
byte-equal; C3 refusals (member open, < 2 parts, duplicates, percept, second composite, n_codes above `first`);
C4 baseline (member alone nothing; all members one summed entry; median with a plain entry); C5 G5's order;
C6 plain open after a member solved raises "BETA is unset"; C7 restart folds the same; C7b torn write (composite
row without all opens, an open naming a missing composite) refuses every further open; C8 bind tie refused on
mismatch, accepted on match, untouched when no composite row; C9 static caller allow-list; C10 a ledger with no
composite rows: budget_for/baseline byte-identical to the pre-change functions on a fixture sequence.

## 6. As built (2026-12-15)

- `Ledger.open_composite`, `composite`, `composite_groups`, `_positive_solve_exists`; `baseline()` groups members;
  `budget_for` uses the needs-beta test of 5.2. A positive-spend member solve with no whole composite gives a plain
  open "BETA is unset" (beta None) or LedgerError "composite is not whole" (beta set). `taught_problems.BETA_UNSET`
  names the existing refusal text (unchanged).
- `growth_loop.composite_bind_check`, called by the Brain's posed door on a composite bind (beside
  TEACH_KEY_MISMATCH). It acts only when the grower's ledger holds a composite row for Q.
- Deviation (disclosed): r0's "no standing problem" refusal is built as "every member is a registered taught problem
  (`taught_problems.PROBLEMS`)". The percept id is not one. This is stricter, and it keeps STANDING_PROBLEMS's
  pinned reader census (test_one_grower_t5_commit) unchanged.
- Reds: tests/test_g3_composite_budget.py, 19 pass. The related suites pass: growth_loop, first budget, canonical
  adapter, g10 composite port and shared admit, one-grower t5/t6/t6b/t6c, posed trial grower, g9 posed actor,
  grower and posed cold teach (370 pass). The one failure, test_grower::test_brain_five_arm_matches_t0, is the known
  machine-pinned failure that fails before this change too.
- No caller in src yet (the allow-list names instruments/g5_part_d2.py, which is G5's to wire per sec 5.8).

## 7. As-built read (lenses A and B, 2026-12-15; both CONFIRM WITH CHANGES, folded)

- B1: `CanonicalGrowthAdapter.readiness` used `baseline() is not None` for needs-beta. Once a member solved while its
  composite was not whole, it claimed readiness that `budget_for` then refused. It now uses
  `Ledger._positive_solve_exists()`. Red C11.
- A2: the door red was a string grep. C8b is an AST red: the `composite_bind_check` call sits inside the door's
  `if op == "bind" and "composite" in value["factory"]` branch.
- A3: red C12 covers the branch where beta is set, a member has solved and the composite is not whole. A plain open
  raises LedgerError "not whole".
- A4: owed condition on amendment (h), recorded there as point 10: (h)'s setting-half and check-half seed readers
  must refuse any ledger that holds a composite row. This is not built: (h)'s read has no runner yet.
- B note for G5's amendment: if a member never solves, every later open on that ledger is refused for its life.
  This is accepted (sec 5.7), and G5's counted amendment must name it.

## 8. Compose-kind guards (G2 amendment 2.19 r2, docs PR 92 bb85cc952; assigned to G3 by 2.19.7 item 3)

- `Ledger._compose_parts(pid)` returns a registered problem's `parts` when its kind is `compose`, else None.
- **COMPOSE_AS_PART:** `open_composite` refuses a compose id as a part.
- **COMPOSE_PARTS:** `open_composite` refuses a compose Q whose parts differ from its own `parts`, in order.
- **COMPOSE_SOLO:** `budget_for`, and so `open_problem`, refuse an unopened compose id outside a composite. An
  already-opened compose Q's `open_problem` is a no-op.
- **2.19.7 item 2:** a compose problem's spend never enters 2.7's baseline. It is left out of the composite's summed
  entry and of any plain entry, and a solved compose Q alone is not a positive-spend solve.
- **Unchanged:** ledgers without compose ids behave as before (reds C1-C12 still pass).
- **Reds:** tests/test_g3_compose_guards.py G1-G8. Intents were committed before the build. The compose kind is not
  registered in this tree yet, so a stand-in registered under a test id plays it.
- **Not G3's:** the posed-side bind guard and the posed-side refusal of a compose part (2.19.8 item 1), the engine
  pairing refusals (2.19.8 item 7), and the 2.19.8 preflight red that waits for every guard. These belong to the
  posed-path, G10 and G2 owners.

### 8.1 As-built read (lenses A and B, 2026-12-15; both CONFIRM WITH CHANGES, folded)

- **B: the positive-solve test counts a compose Q.** Item 2 keeps compose spend out of the BASELINE only. Excluding
  Q from `_positive_solve_exists` would have let a plain problem open at `first` once Q alone had solved. Red g7 is
  flipped to the opposite expectation, on the lenses' ruling, before any data. Intents are in their own commit.
- **A1: no G3 attempt and no K.** `new_teaching` on a compose id, and `GrowthLoop` constructed for one, raise
  COMPOSE_NO_ATTEMPT (reds G9, G10).
- **A3:** static red G11: no id in `CANONICAL_PROBLEMS` is compose.
- **A2: "never an (h)/beta seed" holds through (h) point 10.** (h)'s runners must refuse any ledger with a composite
  row. That condition is owed, not built, because (h) has no runner yet.
- **A4:** once cq.and and cq.null are registered by the 2.19 build, G1-G11 are owed again on the real ids, replacing
  the stand-in. Owner: whoever lands the registration, run against this file.
