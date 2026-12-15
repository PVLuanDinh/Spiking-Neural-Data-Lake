# G3 composite budget: one composite's problems budgeted together, without beta (design r0, 2026-12-15)

Owner: G3 (PR 23, branch claude/project-thread-sc86l2). Asked by the coordinator (03:57Z) and G5 (03:57Z) after
amendment (h) point 9 (892a1fb5f): BETA stays None, so G5 D2's composite (parts ii.xor + ii.twin, Q = c1d over them)
cannot open its second and third problems on one ledger after the first part solves with positive spend. Settled on
two reviewer lenses under Luan's 2026-12-11 rule. PRE-DATA: no seed is read for it; nothing here sets BETA.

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
