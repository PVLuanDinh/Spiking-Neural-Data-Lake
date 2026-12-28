# Out-of-trial deposit guard: hazard list and design (G3, gap iii, 2026-12-28)

DRAFT r0 for reviewers A and B. Plan: PLAN-FINAL "Out-of-trial deposit guard" (build approved 2026-12-14; a refusal, one
planted red per path, warm reads stated as not covered). Read at batch 15, 3f7104b2b. Practice seeds and fixtures only.

## What is guarded
A grown unit's out weights (`GrownUnit.out`), once a solved problem relies on the unit:
- every unit in a solved problem's freeze set (`population.frozen`, port on);
- every unit of the solved problem's own segment (wider than the plan's words; with the port off no freeze set exists).

Not in this row: the reader's own weights (every teach on a solved problem is refused, `G9_SOLVED_FROZEN`; the sleep install
refuses one, `CONSOLIDATE_SOLVED`) and the return rows onto frozen units (masked at the one place that learns them).

## Hazard: every path that can change those weights
Found by a search of `src/` for each write of `.units`, of a unit's `out`, and of the saved unit rows.

| # | Path | Today | With the guard |
|---|---|---|---|
| 1 | Chat deposit, then `sync_actor_context` writes it into the actor | An output mask (PR 171), but only where the context was made by `_g9_actor_context`. A context made another way writes a solved problem's units | Refused at the write |
| 2 | A composite's own out deposit (`_out_deposit`) on a live teach. Its unit can be in ANOTHER solved problem's freeze set: `freeze_set` reads every unit of the population | **Open.** The return rows honour the freeze set, this deposit does not | Refused before the row is written; the same teach in a trial is allowed |
| 3 | Another actor's write through the shared population (`actor.units = ...`, `population.units = ...`), any future writer too | Open | Refused at the write |
| 4 | An append: a second bind (`_join`), a shared admission (`_with_units`), an admission on one actor (`expanded`) | Refused by guard 2 (`population_prefix_holds`) and by `expanded`'s own row check. No test planted a moved out weight | Unchanged; the planted cases are added |
| 5 | A retire (`retired`, `_without`) | One judged transaction; `retired` checks every other unit's row | The one-actor path is unchanged; a planted case is added. `_without` writes through the guard |
| 6 | A trial and its commit | Judged by the grower's held read; the commit repeats the lessons and compares digests | Allowed. The guard is on again from the swap |

Shown not to need the guard:
| # | Path | Why |
|---|---|---|
| 7 | Rollback of a failed event (`restore_in_place`, `rollback`) | It puts back what was there when the event began, under the same lock |
| 8 | Boot: the saved carrier, then replay of the journal | Replay repeats what was decided when the row was written. Refusing it would stop the boot for good. Unnamed chat holds no grown context at boot (P11b) |
| 9 | `actor.factory["units"]`, the second copy of the weights | Port off: a restart compares it with the saved units and refuses the carrier by name. Port on: a restart takes the weights from the population |
| 10 | Silencing (`silenced()`) | Changes `active`, never `out`; put back after the read |
| 11 | Training core (`many_brains.install`) | Writes reader weights only, and only on an unsolved plain problem |
| 12 | Sleep, rewiring, plasticity stack | None writes a grown unit's out weights |
| 13 | Instruments that restore a copy (G6 mask search) or build their own learner (`growth_campaign`, `capacity_family`, `g10_shared_weights`) | Not the live population; a restored copy counts as a trial copy |

## Design
- One check, in the setter of `GrownPopulation.units`: compare the out weights, bit for bit, of the guarded ids held before and
  after; any difference raises `OUT_OF_TRIAL_DEPOSIT` with the unit ids, before anything is written. `PosedActor.units` adds the
  solved actor's own segment.
- `population.judged` (never saved) is True on a restored copy, so on every trial copy, and while a journaled row replays.
  The Brain sets it False when it installs actors: boot, rollback from carriers, trial commit.
- Path 2 is refused in `validate_effect`, before the append. A refusal after the append would leave a row no boot can replay.
- A census test reads `src/` and fails on a writer of a unit's out weights that is not in this list.

## What it does not cover
- Warm reads (carried arrivals), as the plan states.
- What a trial decides: the door does not judge a commit itself, the grower's held read does.
- A unit OUTSIDE every freeze set can still learn. On a cold read of the solved texts it does not fire.

## A legitimate correction (G5's correction rule)
It must run in a trial: on a copy, every saved answer counted before and after, then the commit. The guard needs no exception for
it. A live correction by a plain teach stays refused.

## Questions to A and B
1. Is the wider set (the solved problem's whole segment) right, or only the freeze set?
2. Is "refuse the whole teach" right for path 2, where the return rows are masked row by row instead? The plan says refusal.
3. Is a path missing?
