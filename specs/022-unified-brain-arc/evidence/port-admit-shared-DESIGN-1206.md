# DESIGN r0: admission onto a shared population (PORT-ADMIT-SHARED, gate 9 of the posed retention block)

**Status: r1, 2026-12-06, DESIGN TEXT ONLY. Nothing is built. r1 folds A and B's round 1 on r0 (bec2981b, relay 04:13Z: both CONFIRM FOR BUILD after the fork, leans on Q1-Q3 taken; section 8). The steps 6-8 owner's answer on section 6 is folded (relay 04:14Z). It waits on the posed trial fork
(posed-trial-fork-DESIGN-1206.md) and is built after it: every shared admit runs inside a trial and is
installed only by the fork's commit, never directly (A+B order, relay 04:07Z). Nothing runs on a live
home; the first Brain use of the port, and turning `multi_problem_port` on for any home, stay Luan's own
yes.** Author: the G3 runners thread (PR 23, the port's builder). For reviewers A and B. The door-side
points (section 6) go to the steps 6-8 owner.

Read for this design, not run (PR 23 b79cb56f):
- brain.py `_g9_apply_source`, the admit branch and the 2d-i refusal "admit on a shared population waits
  for its own step";
- brain.py `_g9_port_join`;
- posed_problem.py `GrownPopulation`, `afferent_bound`, `held_silence`, `PosedActor.expanded`;
- grown_code.py `GrownReturnPort` / `ReturnLearned`;
- growth_loop.py `CanonicalGrowthAdapter.admit`.

## 1. Today

- With the port on, a second bind JOINS the population (2d-i). Every unit drives every actor's reads,
  deposits honour the freeze row (`frozen_by` per solved problem), and episode views are sparse and per
  actor.
- An `admit` while `_g9_population` is set is refused at the door, so after a join nothing can grow.
- The adapter's admit also refuses a segment whose births are not all the admitting problem's
  (`different posing birth owner`). On a shared population the segment holds other problems' units, so
  it would refuse anyway.

## 2. The premise of held silence, restated for interleaved clocks (bab94619 owed line)

`afferent_bound` assumes one row's successive arrivals are at least 1.0 apart: one packet per event, and
an event lasts more than 1.0 on ONE actor's clock. The open worry was that on a shared population two
actors' events could land on one row closer together. As built they cannot. Only the LEARNED half of the
return port (`ReturnLearned`: rows and weights) lives in the population. `pending`, `pre`, `post` and
the clock are each actor's own episode view (`actor.port`). An arrival is appended to the view of the
actor whose event emitted it, and a read sums only that view's `pending`.

So the spacing premise holds per actor view, unchanged, and the bound stays per-actor (Q1, decided). Red
**R-INTERLEAVED**:
- Teach two actors on one population in strict alternation, one event each, 64 events.
- Every arrival in each actor's `pending` comes from that actor's own events.
- Successive arrivals per row per actor are at least 1.0 apart.
- Control: a planted shared `pending` (both views pointing at one list) fails the spacing check.

**Beside the bound (A):** "weights at admission" goes stale once neighbours teach. That affects warm reads
only, which are out of scope. The line "re-check or cap weights before warm reads" is BINDING on a shared
population.

What interleaving DOES change: the shared WEIGHTS. A row onto a held problem's unit can learn under
another actor's teaching. That affects only reads with carried arrivals, and judged reads are cold
(H: empty arrivals), so the cold licence is untouched. Warm reads stay out of scope. The owed line
("re-check or cap row weights before any warm read") becomes binding for a shared population, with
the warm-fire fixture report.

## 3. Owner rules on a shared population

1. **Owner of a unit = its birth row's problem.** It is fixed at birth and never recomputed
   (`line_owner`). An admit carries births of the admitting problem only, checked on the NEW units. The
   segment it extends is the population's, in id order. This replaces the adapter's
   all-births-same-owner check, which reads the whole segment.
2. **Who teaches a unit.** As 2d-i decided: every unit drives every read, and its output weights take
   deposits under any actor's teaching unless it is frozen. A frozen unit (any solved problem's
   `frozen_by` list) takes no deposit from anyone. No new rule.
3. **Who may admit.** An unsolved problem bound on the population. A solved problem admits nothing (as
   today), and an admit while any actor is refused is refused (as a bind waits while refused).
4. **New ids** are greater than every held id (2d-i P5). Views grow, and guard 2 runs on the prefix.
5. **Retire of a shared unit: EXTENDED (A+B asked for a citation or an extension).** As built, the 2d-ii
   transaction judges by a zero-loss held read over every solved actor (R-RETIRE-SHARED,
   tests/test_multi_problem_port_2dii.py:43 and :78). It does NOT refuse a unit merely because it is in a
   solved actor's freeze set: no `frozen_by` check exists in `retire_posed_unit`. Extension, built with
   this design:
   - on a shared population, a retire of any unit in ANY solved actor's `frozen_by` list is refused by
     name before the judged read;
   - the freeze set is what that actor solved with, and taught items alone do not cover what else it
     reads.

   Red R-RETIRE-FROZEN: a frozen unit whose removal reads zero loss on every held item is still refused;
   an unfrozen shared unit with zero loss retires as today. **DECIDED F (A+B, relay 04:16Z). The dated
   amendment is at the end of multi-problem-port-build-1205.md:**
   - the refusal is uniform wherever a `frozen_by` exists (a lone flag-on actor too);
   - every passing retire compares items to the solve snapshot, never to a live or post-retire read;
   - any future lift needs a per-actor margin floor;
   - the scale note goes to Luan.

## 4. The admission path (inside the trial, through the fork's commit)

1. The grower opens the trial (fork design 3.1). The slice is the population and EVERY actor on it.
2. The admit goes through `_g9_trial_apply` (fork design 3.2), with the live door's checks:
   - reconcile;
   - births of the admitting problem only, on the new units;
   - `admit_rows` over the population's segment;
   - the ticket checked on a copy;
   - **held silence over every SOLVED actor on the population, on the trial registry.**
3. **Held silence on a shared population.** `held_silence(actors, pid, new, attachments)` already walks
   every actor sharing the owner's population. The bound reads the admit's `attachments`, which are the
   rows the new units receive. Red **R-SHARED-SILENT**:
   - two solved actors and one unsolved actor on one population, and a planted unit that fires cold on
     the SECOND solved actor's taught text only;
   - the admit is refused, naming that actor;
   - a unit silent on both is admitted;
   - a unit that fires only on the unsolved actor's texts is admitted and counted (section 5).
4. Teaching and the retention read run on the trial, and the commit is the fork's bracket (fork design
   3.4).
5. **No direct install.** The live door keeps refusing an `admit` on a shared population outside a
   bracket. Inside a bracket it is accepted only as a re-executed trial op. Red **R-NO-DIRECT**: a live
   shared admit outside a trial is refused before any append; the same admit as a trial op commits.
6. **Unsolved actors mid-episode** at the commit get the 2d-i reading for a mid-episode append: the
   carrier stays valid, the next reads equal a fresh read with the new units, and it is counted in
   `mid_episode_binds`' sibling list `mid_episode_admits`.

## 4a. Why a solved actor's held answer is safe on cold reads (four things together; B)

Held silence alone is not the argument. These four hold together:
1. **A cold read starts from empty arrivals.** Under H a judged read clears `pending`, `pre` and `post`.
   `context()` puts port weights into the drive ONLY through `pending` (A), so the shared return-port
   weights never enter a cold read.
2. **The freeze set** recorded at solve blocks deposits on every unit the actor's held reads use
   (`frozen_by`; deposits honour it, 2b and 2d-i).
3. **The actor's reader learner is its own.** Only its own teach events change it, and the trial slice's
   exclusivity keeps every other writer off it.
4. **A grown unit's `w_in` and threshold are frozen at admission.** `GrownUnit`: only `out` learns after
   admission. So a unit silent on the held texts at admission stays silent: no crossing means no output
   on those texts, whatever its `out` learns.

Reds:
- **R-SHARED-COLD / R-SHARED-HELD (union):** actor B's teaching and B's admissions, alternating, run
  until the shared port weights move.
  - After every op, solved actor A's cold held reads, its `posed_keys` keys and its `held_digest` are
    byte-identical.
  - Control: the shared weights really moved.
- **R-NEIGHBOUR-UNTOUCHED:** B's teach op leaves A's reader learner snapshot, A's feed and A's episode
  view unchanged.

## 5. Per-unsolved-actor fire counts go live (durable)

Today `admit_fires_on_unsolved_session_only` is a session-only dict. Under this design the bracket's
`admit` op carries a `held_report` field:
- `checked`: the solved actors read;
- `unsolved_fires`: {unsolved problem: [unit ids that fire cold on its taught texts]};
- `bound_only`: refused-by-bound counts are not in it, because a refused admit appends nothing; they stay
  session counts with that name.

It is written by the live door from the same `held_silence` call that decided the admit; section 6
point 3 has the exact rules. Replay applies what apply decided and does not recompute it. A test-side red
recomputes it at replay on the fixture and asserts equality, so a drift is seen.

`posed_port_report()` then reads the durable counts from the population's admit history, under keys
without `_session_only`.

## 6. Door-side points (steps 6-8 owner's answer, relay 04:14Z: all four accepted with changes)

These are built by me on PR 23 after the fork door half lands (they touch my 2d-i code). The owner reviews
each door commit.

1. **The refusal lift is decided from the door's OWN state, never from a field in the value.** A
   bracket-in-progress marker is set by the commit routine under `_r2_lock`; at replay, "inside a closed
   bracket" comes from the pre-scan. Red: a live shared admit carrying any extra field is refused before
   any append. R-NO-DIRECT stands.
2. **The birth-owner check moves to the new units, and the segment check reads the population's units.**
   Accepted as written.
3. **`held_report` is door-computed, never caller-supplied.**
   - A value arriving with `held_report` is refused.
   - The door fills it from the same `held_silence` call that decided the admit, before the append.
   - At re-execution it is recomputed on the staged registry and must equal the trial's report, as part
     of the masked equivalence check. It is NOT a masked field.
   - It is required iff the admit lands on a shared population.
   - Replay accepts its absence on earlier single-problem admits (versioned, the `read_v` pattern) and
     does not recompute it.

   Reds: a caller-supplied `held_report` is refused; a staged report that differs from the trial's leaves
   the bracket unclosed with the latch closed.
4. **`mid_episode_admits` is a carrier schema addition.** The readers rule applies before any row carries
   it. Restoring an older carrier defaults it to empty (red).

## 7. Decided (A+B round 1, relay 04:13Z)

- Q1: the per-view bound plus R-INTERLEAVED.
- Q2: replay applies the recorded `held_report`; a test red recomputes it.
- Q3: fires on other unsolved actors stay report-only.
- The owner rules are accepted.

## 8. Changes from r0

- R-SHARED-COLD / R-SHARED-HELD and R-NEIGHBOUR-UNTOUCHED added.
- Retire: there is no freeze-set refusal in the guard as built, so the guard is extended
  (R-RETIRE-FROZEN).
- The four-part safety statement (section 4a).
- The stale-weights note beside the bound, with the warm-read line binding.
