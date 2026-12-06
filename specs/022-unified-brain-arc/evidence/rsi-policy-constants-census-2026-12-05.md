# G10: census of hand-set learning constants (dated observation, 2026-12-05)

> A count, not a gate and not a rule. Read statically on `origin/main` `f37dd1bf` by a one-off syntax-tree walk
> (uncommitted; the method is below so anyone can redo it). It moves with every edit; re-count before quoting.
> Written for `rsi-top-goal-amendment-DRAFT-2026-12-05.md`.

## 1. Method

Every `.py` file under `src/snn_data_lake/` in `growth/`, `sleep/`, `readout/`, `plasticity/`, `reservoir/`. Counted:
an upper-case module-level name bound to an int or float literal; a class-body name bound to a numeric literal;
an `__init__` argument whose default is a numeric literal. Not counted: literals inside function bodies, tuples,
booleans, strings. So it is a floor on "numbers written by hand" and a ceiling on "values that govern learning"
(it includes counters starting at 0, sizes and test defaults).

## 2. The broad count

| directory | files with a hit | module constants | class-body | `__init__` defaults | total |
|---|---|---|---|---|---|
| growth | 25 | 27 | 10 | 120 | 157 |
| sleep | 11 | 76 | 0 | 20 | 96 |
| readout | 9 | 25 | 4 | 27 | 56 |
| plasticity | 14 | 45 | 0 | 76 | 121 |
| reservoir | 7 | 34 | 3 | 25 | 62 |
| all | 66 | 207 | 17 | 268 | 492 |

Of the 492, 374 are not 0, 1 or -1, and 144 of those carry a learning-flavoured name (rate, threshold, budget,
patience, decay, margin, max, min, and the like).

**Finding.** A rule of the form "every hand-set learning constant becomes brain-set" would start with a list of
hundreds of mixed items. That is the allowlist-sized output this project has twice rejected a gate for. The
writable set therefore has to be a short authored list, which is what the debate decided (D5).

## 3. The decided writable set (D5), located on main

| D5 value | where it is on main | value | note |
|---|---|---|---|
| growth batch size | `growth/column_batch.py`, `K_PRIMARY`, read by `batch_size(arm, k)` | 8 | the growth loop on main does not import it; the binding site is on the engine landing branch (PR 18 / PR 23) and must be re-read on the composed head |
| teaching-to-replay ratio at sleep | no single constant on main. Nearest: `sleep/sleep_consolidation.py`, `_REPLAY_BUDGET` | 16 | R2 sleep replay, where a teaching-to-replay ratio would live, is on the landing branch; OWED: name the one value there |
| readout learning rate | `readout/interaction_learning.py`, `SpikingInteractionLearner.__init__`, `lr` | 0.06 | callers pass their own (0.08, 0.10 in self-checks); the live caller's value must be read on the composed head |
| the chooser's own values | `infra/brain_native_selfbuild.py`: `_SELECT_LR` and `_W0`; plus a NEW step size for the settings source (no site yet) | 0.02; 0.1; OWED | proposed in the amendment's section 6 (r3.1), for the reviewers to confirm. `_FUTILE_LIMIT` (3) is OUT: a circuit breaker |

Decided OUT and located: `growth/growth_loop.py` `A_MAX` (3, the attempt count), `BudgetValues.k_max` (3),
`BudgetValues.beta` (the budget multiplier), `BudgetValues.first` (52).

## 4. What this file owes

Nothing at a battery beyond the doc gates. If a later rule wants a count asserted, the walk becomes a governed
instrument with its own red first; this file does not propose one.
