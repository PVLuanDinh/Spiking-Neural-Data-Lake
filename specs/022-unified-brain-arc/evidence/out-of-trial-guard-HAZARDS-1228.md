# Out-of-trial deposit guard: hazard list and design (G3, gap iii, 2026-12-28)

r1 for reviewers A and B: both said yes to r0 with changes, all in here (section "What r1 changed"). Plan: PLAN-FINAL
"Out-of-trial deposit guard" (build approved 2026-12-14; a refusal, one planted red per path, warm reads stated as not
covered). Read at batch 15, 3f7104b2b. Practice settings and fixtures only. Tests: `tests/test_out_of_trial_guard.py`.

## What is guarded
A grown unit, once a solved problem relies on it: its out weights, and with them every other field of the unit except
`active` (a silenced read switches it off and back; a guarded unit left off is refused at the next live event). Which units:
- every unit in a solved problem's freeze set (`population.frozen`, port on);
- every unit of the solved problem's own segment (wider than the plan's words, ruled by A and B; the freeze set
  holds only what fires on the taught texts, and with the port off there is none).

Not in this row: the reader's own weights (every teach on a solved problem is refused, `G9_SOLVED_FROZEN`; the sleep install
refuses one, `CONSOLIDATE_SOLVED`) and the return rows onto frozen units (masked at the one place that learns them).

## Hazard: every path that can change those weights
Found by a search of `src/` for each write of `.units`, of a unit's `out`, and of the saved unit rows.

| # | Path | Today | With the guard |
|---|---|---|---|
| 1 | Chat deposit, then `sync_actor_context` writes it into the actor | An output mask (PR 171), but only where the context was made by `_g9_actor_context`. A context made another way writes a solved problem's units | The turn is refused by name before its row is written; the write itself is refused too |
| 2 | A composite's own out deposit (`_out_deposit`) on a live teach. Its unit can be in ANOTHER solved problem's freeze set: `freeze_set` reads every unit of the population | **Open, proven by a test**: the frozen weight moves. The return rows honour the freeze set, this deposit does not | The whole teach is refused before its row is written |
| 3 | Another actor's write through the shared population (`actor.units = ...`, `population.units = ...`), any future writer too | Open | Refused at the write, also when a guarded unit is missing |
| 4 | An append: a second bind (`_join`), a shared admission (`_with_units`), an admission on one actor (`expanded`) | Refused by guard 2 (`population_prefix_holds`) and by `expanded`'s own row check. No test planted a moved out weight | Checked again at the swap, before the row is written |
| 5 | A retire (`retired`, `_without`) | One judged transaction; `retired` checks every other unit's row | Checked at the swap: only the named unit may leave |
| 6 | A trial and its commit | Judged by the grower's held read; the commit repeats the lessons and compares digests | Allowed on the copy. The guard is on again from the swap |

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
- One check, `GrownPopulation.refuse_deposit`: every guarded unit must come back, bit for bit. Any difference, or a missing
  one, raises `OUT_OF_TRIAL_DEPOSIT` with the unit ids before anything is written. It runs in the setter of
  `GrownPopulation.units`, and at the swap of a rebuilt population (the old one against the new one).
- `population.judged` (never saved) turns it off. It is off only on a restored copy, so on every trial copy, and inside a
  `with` while a journaled row replays. Actors restored from carriers (boot, a failed event) come back with it on; a trial
  commit turns it on at the swap.
- An install that forgets this is refused by name (`OUT_OF_TRIAL_GUARD_OFF`) at the next live event, before its row.
- Paths 1 and 2 are refused before the append. A refusal after it would latch all learning, or leave a row no boot can replay.
- A census test reads `src/` and fails on a writer (`.units`, `.population`, `replace(..., out=...)`) that is not listed.
- Cost per write at 2,500 units, cloud: 0.25 ms when unchanged units are the same objects (the usual case), 58 ms when
  every unit is a new object. It grows with the number of units: look again before a brain holds tens of thousands.

A restored copy is unguarded by default, not only inside a `with`: the mask search (G6, frozen files) writes zeros onto its own
restored copy of a solved problem.

## What it does not cover
- Warm reads (carried arrivals), as the plan states.
- Feed columns, scopes and the equal pulse can also change a solved answer. This guard does not watch them.
- What a trial decides: the door does not judge a commit itself, the grower's held read does.
- A unit OUTSIDE every freeze set can still learn. On a cold read of the solved texts it does not fire.

- A composite whose own unit another solved problem has frozen: it can learn no more. A composite takes no op in a trial
  either (`COMPOSITE_LIVE_ONLY`), so it stays open under that name until composite trials are built. No lesson is counted and
  nothing retries it: no growth loop teaches a composite. It needs a unit that fires on the other problem's texts; the
  composites built so far have frozen input weights of zero, so their units do not. Owed with composite trials: a way for
  such a composite to go on. Owner: the thread that builds composite trials (until then this thread); review 2027-02-28.

## Added 2026-12-29
- `engine_generation.silence_carried` (PR 294, G10 13b): switches carried units off (`active`) on a discarded exam copy. No out
  weight changes, so the guard lets it through. It names its units in `Brain._g9_silenced_here`,
  which only it sets; any other switched-off unit of a SOLVED problem still refuses the next live event
  (`OUT_OF_TRIAL_SILENCED`). Cases: tests/test_g10_train_pose.py and tests/test_g3_n39_served_port.py.
- `Brain._g9_copy_slice` (cost per problem, 2027-01-02): a trial's copy of the population takes the live one's tuple of units when
  both are equal. The units are frozen, so a write on the copy makes a new tuple there and the live one stays (path 6's case).

## A legitimate correction (G5's correction rule)
Agreed with its thread (2026-12-28 02:40Z): it changes only the solved problem's reader weights, tried on a copy and then
repeated as its own journaled operation. It never writes a grown unit, so the guard needs no exception.

## What r1 changed (A and B, 2026-12-28)
- A missing guarded unit is refused, so a drop and a return with other weights cannot pass (A, B).
- Rebuilt populations are checked at the swap (A, B). They were never unguarded: only `PosedActor.restore` sets `judged`.
- The whole unit is held, not only `out` (B); a solved problem's own segment is held against every writer (A, B).
- Chat is refused before its row (B). An install that forgets the guard is refused by name (A).
- Links, depth and chain are held too (A), and a guarded unit left switched off is refused (B): `OUT_OF_TRIAL_SILENCED`.
- After a refusal the brain restarts with the same weights (B): tested on paths 1, 2 and 6. The others write no row.

## Added 2027-01-02
- `Brain._g9_copy_slice` (batch 37, cost per remembered problem): the copy a trial works on takes the live population's own
  tuple of units, only when the two are equal. The live population isn't written. Path 13, a restored copy.
