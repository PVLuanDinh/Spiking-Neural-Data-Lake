# G3 beta: the rule that turns a dev read into the value (r3, 2026-12-05, pre-data)

Status: r3, CONFIRMED by reviewers A and B (r2 at 1e8887f9 plus their three lines) and entered in the frozen
plan as g3-growth-loop.md amendment (h), 2026-12-05. The RULE is in force; the VALUE is not: no seed has been
read, `taught_problems.BETA` stays None. r1 (8afd76df) was challenged by both reviewers; r2 folds their joint fixes and the round 3 text
they signed (relays 11:00Z and 11:01Z). Numbers marked [PROPOSED] are this thread's and need their confirm
before the rule is appended to the frozen plan. Plan text served: g3-growth-loop.md 2.7 ("`beta`
[PROJECTION; fixed on dev seeds]") and 2.8 (the SEQUENCE family, D-G2-10).

## 1. Why a rule is owed

The plan fixes the mechanism (a later problem's budget = beta x the median positive spend of solved problems)
and says the value is fixed on dev seeds. It gives no read, statistic or fallback. Without a rule written
first, any beta is a number picked after seeing spends.

## 2. Configuration (recorded with the read)

The confirmatory configuration as it will run: G2's repaired stack, the selection rule in force after G4's O1
contest, TARGETED, unit arm BATCH9, E = 400, first budget 52. The code sha of the read is recorded in the
amendment. **Void and read again:** any later change to the stack, the selection rule, the unit arm or E voids
beta; it returns to unset (second growing problems refused) until the read is repeated under this same rule.

## 3. The first problem, and the pre-written fallback

The first problem is (ii) = ii.xor. It will likely never qualify (ii.twin is separable; ii.xor's witness is not
expressible, C16; the stacked learner did not learn (ii) on seed 9000). So, written now, pre-data, to be
entered by its own dated plan line: **if (ii) is not readable, the read is taken once with c1d as the first
problem.** Which applies is decided only by the feasibility read of section 4. The second problem is i.S0C1.
(Reported to the owner after, under the standing rule; not asked.)

## 4. The feasibility read (signed, round 3)

One counts-only read, after G2's repair and the O1 contest, on the setting half 9000-9007 only: how many seeds
solve each problem with positive spend. No spend value is printed or stored; its throwaway homes and ledgers
are discarded after the counts are taken. It decides only which first problem applies under section 3. The
check half 9008-9015 is not run in any form before the check itself. No stack-off read before the repair.

## 5. Setting half: seeds 9000-9007

- **Read.** Per seed, two SOLO runs on fresh homes, each as a first problem at budget 52: the first problem
  and i.S0C1. Recorded: state and spend in units.
- **Not readable.** Fewer than 6 of 8 seeds solve the first problem with positive spend: beta is not set.
- **Statistic (pooled, never per seed).** m = the median positive spend of the first problem over the seeds
  where it solved. q = the LARGEST i.S0C1 spend over the 8 seeds, where a seed that did not solve at 52 enters
  censored at the cap ("52 or more"). If q is a censored value, the read is not readable: beta is not set.
- **Grid (closed, fixed here; confirmed A+B).** {1.0, 1.5, 2.0, 2.5, 3.0}. Whole batches only (D5): a budget
  of g x m buys floor(g x m / 9) batches of 9, so its EFFECTIVE size is 9 x floor(g x m / 9); the stored budget
  is never rounded. beta = the smallest grid value g whose effective size is >= q. Ceiling 3.0: if no grid value
  meets it, beta is not set. The two neighbouring grid values are reported beside the chosen one with their
  g x m and effective sizes. In the check, "inside its beta x s_B budget" likewise means the effective size.
- No widening of the grid, the seeds or the statistic after the read.

## 6. Check half: seeds 9008-9015

- **Read.** The real carried SEQUENCE with the set value: the first problem, then i.S0C1 on the SAME home and
  ledger chain, the second arm carrying the first problem's learner (beta is a budget on one home).
  Runner: `growth_campaign.sequence_outcome` with a `make_arm` that carries the learner.
- **Retention comes first.** Because the learner is carried, a retention read of the first problem (C11, or a
  minimal learning-off read before and after each batch of the second) must exist before this half runs. A
  check seed where the first problem's retention breaks while the second is taught counts as a MISS for the
  check (A). If retention breaks on ANY check seed, the value is not entered until both reviewers have read
  the break (B).
- **Share, written before the setting half is run (confirmed A+B).** PASS iff at least 6 of 8 check seeds give a
  baseline (first problem solved with positive spend) AND, among those, the second problem solves inside its
  beta x s_B budget on at least three in four (rounded up: 5 of 6, 6 of 7, 6 of 8).
- **A failed check:** beta is NOT set, and it is not refit on all 16 seeds.

## 7. When beta is not set

No positive-spend baseline, a censored q, nothing on the grid, or a failed check: beta stays unset, second
growing problems stay refused, the SEQUENCE reading is INCONCLUSIVE / REFUSED. It is never set by hand.

## 8. Entering the value, and old spending

One commit sets `taught_problems.BETA`; the change row's dated note carries that commit's sha
(`Grower.accept_values(dated, record)`). Spend rows stand as written. A problem's budget is fixed at its open
row, so a problem opened before the change keeps its budget; beta applies only to problems opened after the
`taught_values_change` row. No budget is recomputed.

## 9. Beta is not a setting the brain can write

`BETA` is assigned in one place, `readout/taught_problems.py`, and `Grower.accept_values` has no caller in
`src`. Static reds: `tests/test_g3_sequence.py::test_beta_is_assigned_only_in_taught_problems` and
`tests/test_one_grower_t6b.py::test_nothing_in_src_calls_accept_values`.

## 10. Scale: what this value does not settle

- **Creep over a long sequence.** Each later budget is beta x the median positive solved spend. If problems
  spend up to their budgets, the median rises and with beta above 1 the budgets rise with it; the plan sets no
  ceiling on a budget. The amendment reports the projected budgets of problems 2 to 10 under "every problem
  spends its whole budget" for the chosen beta. Whether a ceiling is needed is an owed scale decision.
- **Transfer (A).** A beta read on G3's two registered problems may not transfer to G10's generated problems.
- **K = 3.** `k_max` counts fresh budgets per problem lifetime (`Ledger.new_teaching`), not per home; it
  does not stop growth at a fourth spending problem. (A's earlier scale flag is withdrawn.)

## 11. Losing positions (recorded)

All 16 seeds with no split (A first, then B). No feasibility read at all (B first, then A). Any read before
G2's repair. The per-seed ratio's quantile (r1's alternative). r1's 0.90 quantile with unsolved seeds dropped.

## 12. What must be true before any run

1. G2's stack repair landed and C16 re-run on it. 2. The O1 contest decided and entered in G3 if it wins.
3. A retention read exists. 4. This rule, with its [PROPOSED] grid and share confirmed, appended to the
frozen plan as a dated amendment, and section 3's fallback entered by its own dated line.

## 13. Which path reads the value (A+B, 11:04Z; does not reopen the signed rule)

Beta is read through G3's ARM reader and runner (`ArmLearner`, `run_arm`, `sequence_outcome`), both the solo
runs and the carried check sequence. It is not read on the Brain's posed path. Before its first use on the
posed path (in practice G10's growth stream with generated capacity problems) a check on that path, with the
problems actually posed there, is owed.
