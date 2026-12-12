# SHARED-ADMIT ROW (y): admission onto a multi-problem port's shared population (DESIGN r0, 2026-12-07)

Owner: G3 (PR 23). Draft only; no build until A+B confirm. It was raised by A's finding on the (a) re-run
(1f800e04): on the port Brain today, a new problem near a solved composite cannot grow. 40/40 forced admits
were refused by the door rule below. The unit-source row (selective units) comes after this row, because a
selective unit cannot be admitted on a port Brain until shared admit exists.

## 1. Today (code at 581850f4)

`Brain._g9_door` (brain.py ~6987-6996): on a port Brain with a population, every `admit` is refused with
"multi-problem port: admit on a shared population waits for its own step". The comment gives the reason:
"every unit drives every actor's reads, so neither may change the population yet". Retire got its own
transaction in 2d-ii (brain.py ~6707-6740). Admit did not.

The private admit path below that guard already does the following:
- gate 10 held silence against every SOLVED actor (`held_silence`, worst-case warm bound);
- counters, including the composite pressure counter (step 3);
- G7 ticket, birth rows and `admit_rows` equality.

## 2. Form: mirror the 2d-ii retire transaction (stage, judge every solved actor, install the staged objects)

An admit on a port Brain becomes one transaction (R-NO-GAP, as retire):
1. Stage: a new population object with the admitted units appended to the ADMITTING actor's segment (its
   factory `units` grows by the new rows), its feed columns, and its port rows as the join appends them
   (`_join`'s order and prefix rules). Every actor is restaged on it. The live registry is untouched until
   commit.
2. Silence, before any read:
   - today's `held_silence` against every solved actor;
   - the step 3 composite branch (cold for unkeyed units, worst-case bound for keyed);
   - the step 3 assertion that no cold-path unit holds a keyed row.
   Refusals are counted as today. The refusal names the actor.
3. Retention read, on the STAGED objects, for every solved actor:
   - the held items item by item (as 2d-ii: lost = right before, wrong after);
   - `held_out_check` against a record taken on the live objects just before staging. Same key: the record
     must be unchanged, so no drive moves.
   - every solved composite's probe (`_g9_composite_probe`, R-PART-CHANGE form: any answer change refuses).
   Any loss refuses: "shared admit: held items lost" with the per-actor items.
4. Commit: the staged population and actors are installed. The row records
   `"trial": {"judged": [...], "items": n, "lost": 0, "held_out": "unchanged"}`.
5. The ticket, birth rows and `admit_rows` checks are unchanged. The admitting actor must be UNSOLVED (a solved
   actor's learner is frozen; an admit onto it stays refused as today).

Why both the silence check and the retention read (B's outputs form): silence is the worst-case bound on the
unit's own firing. The staged read sees any other channel, for example arrivals through the port, which the
code comment says can reach every actor's reads.

## 3. Freeze sets, ledger, replay

- The new units belong to the admitting actor's segment. They are frozen only when that actor is solved
  (its freeze set), as today.
- Ledger: the same G7 ticket and birth rows as a private admit; unit ids are lake-unique (`next_unit_id`).
  The population id order follows `_join` (append at the end).
- Replay: the admit row gains `"population_admit": "shared_v1"`, a one-way door; an older build refuses the
  row by field set (git-show red). Replay applies what was decided (no re-judging, as private admit).

## 4. Counters and starvation (A+B 06:17Z line)

- New counters:
  - `admit_shared_refused_silent_session_only` {actor: n} (refused at step 2);
  - `admit_shared_refused_retention_session_only` {actor: n} (refused at step 3);
  - `admit_shared_ok_session_only`.
- Starvation rule: if refusals dominate (> 80% of offers over a run, pre-data), the vocabulary/cue narrowing
  row is triggered, not a looser check.

## 5. Where the EMPTY-CUE line plugs in (B's owed design line)

Starvation comes from step 2. In the (a) re-run, all 6 bind refusals were P's unit firing on c1d's held items.
Q's held items are its cue texts, which share tokens with other actors' texts. An empty or reserved-token cue
for composites would make Q's held texts silent for every unit drawn from other problems' tokens by
construction.
- It plugs in at step 2's composite branch (the cue turns judged) and at join.
- It does not change step 3.
- It is its own row, after this one. This row records the refusal split (cue vs part texts) so the cue row
  can size its effect.

## 6. Reds (written first)

1. A unit silent on every solved actor, with no staged change in any held item or held_out record, is
   admitted. The population, segment, feed and port rows grow exactly as `_join` appends.
2. A unit loud on a solved plain actor's text is refused at step 2, naming it; nothing is installed.
3. A unit loud on a solved composite's cue is refused at step 2, naming the composite; the composite counter
   moves.
4. A planted channel that moves a solved actor's staged held read (silence passes) is refused at step 3
   ("held items lost"). The live objects are untouched.
5. A staged drive move with no answer flip is refused by `held_out_check` (moved), same key.
6. An admit onto a solved actor stays refused.
7. R-NO-GAP: the objects judged are the objects installed (identity check).
8. Replay of a shared admit row reproduces the population byte-identical. An older build refuses the row
   (git show).
9. A non-port Brain's admit path is byte-identical (golden rows unchanged).
10. The refusal split (cue vs part text) is recorded on every step 2 refusal.

## 7. Scale line

Step 3 re-reads every solved actor's held items per admit: sum over solved actors of (epoch length +
held_out record). With S solved actors of about 8 items, that is about 16 S held reads per admit. This is
linear in solved actors, not in population size. At millions of units with thousands of solved problems it
needs a reach filter (only actors the new unit's port rows or feed can reach), owed as its own row; this r0
judges every solved actor.

## 8. Open for A+B

- Q1. Judge EVERY solved actor at step 3 (recommended for r0; it is safe), or only actors the new unit can
  reach (cheaper; needs a proven reach rule)?
- Q2. held_out record compare at step 3 (exact, same key), or held items only? Recommended: both. Items are
  the retention claim; held_out catches margin moves.
- Q3. Starvation trigger: 80% of offers refused, pre-data (proposed), or another value?
- Q4. Should (a) re-run with forced admits right after this lands (fresh seeds), or wait for the unit-source
  row? Recommended: right after, as the T1 test; label "forced growth".

## 9. r1 (A CONFIRMS for build, B CONFIRMS for r1 with changes; 08:32Z)

### MEDIUM 1 (B): numeric false refusals
Red 1 runs at realistic widths: the 256-line pool (the port fixture's pool; Check A at 85ad7b89 already showed
held_out.v1 bit-identical across a JOIN at n = 256) and at 2,048 lines if the fixture accepts that width. After
a silent admit, every solved actor's held_out.v1 must be BIT-identical. If it is not, the cause is written down
and the remedy is fixed-order summation, or per-segment held reads summed in a fixed order. Never a tolerance.

Step 3 refusals with every answer unchanged and only drives moved are counted apart
(`admit_shared_refused_drive_only_session_only`), so a numeric false refusal is visible as such.

### MEDIUM 2 (B): order and crash behaviour
The order is judge (stage, silence, staged retention read), then write the admit row (common writer append),
then install the staged objects, then consume the ticket last. This is the door's existing order: the append
precedes the effect, and `ticket.consume` is the last statement (brain.py ~7176).
- A crash before the row: nothing written, nothing installed, the ticket unconsumed.
- A crash after the row: boot replays the row and installs. Replay applies what was decided and never
  re-judges.
- A refusal writes NO posed row. It raises before the append and moves only the session counters.
- Inside an open trial bracket, the admit carries the bracket tag (mode "trial"/"bracket"): it is staged on the
  trial's registry only. Red: admit inside a trial, then discard: the live population, segment, feed, port
  rows and every held_out record are byte-unchanged.

### LOW (B): ids, ordinals, ticket
- Refused units spend their ordinal and unit id (ruling (b), grower.py ~1507). Their birth and spend rows are
  written by the caller before the door and stand.
- R-TRIAL-EQ's no-fork path carries the same refused births.
- A refused admit does NOT consume the held ticket. The ticket is consumed exactly once, at commit, as the last
  step. A ticket is bound to its birth rows by the `admit_rows` equality, so it cannot pay for different units.
  Red: refuse, then admit the same units with the same ticket (consumed once); a second commit with it is
  refused ("actual unconsumed G7 ticket required").

### Q answers (both)
- Q1: judge every solved actor now. The reach filter is its own later row, owed before any large-population
  run. It must be sound: a red that a planted reachable actor is never skipped (A), and a red that a skipped
  actor keeps a byte-identical staged read (B).
- Q2: held_out + items at step 3.
- Q3: the starvation trigger is pre-data: refusals > 80% over the last 20 offers, firing only after at least 10
  offers in the run. It is reported per admitting actor and per refusal kind (silent / retention /
  drive-only), with the cue vs part-text split. It only opens the narrowing/cue row. It never stops a run and
  never loosens a check.
- Q4: (a) re-runs right after this lands, on fresh claimed seeds, criteria first, labelled "forced growth /
  starvation baseline", carrying the earlier (a) lines.
  - A's prediction goes in pre-data: most admits refused at step 2 or 3, P unsolved in most runs.
  - If P still never learns, retention stays "without pressure" and the result says so.
  - If P learns with Q held, that is the headline.

### Reds added in r1 (to section 6)
11. Red 1 at n = 256, and 2,048 if feasible: held_out bit-identical after a silent admit.
12. A drive-only step 3 refusal is counted apart.
13. Order: a crash injected after the append replays the install; a crash before it leaves nothing.
14. Admit inside a trial, then discard: the live state is byte-unchanged.
15. Ticket: unconsumed on refusal; consumed exactly once at commit; reuse is refused.

## 10. Build record (A+B confirmed r1 for build 08:35Z, with B's crash add)

Reds first, in their own commit: f7bd202b (`tests/test_g10_shared_admit.py`, 14 tests covering reds 1-16;
10/11/12 sit inside 2/3, 1 and 5). Fixture plumbing fixed after that commit, disclosed: the admit helper's
port attachment weight is 0.001 (at 0.2 the warm afferent bound refused the quiet unit at silence); the plant
is `Brain._g9_held` (the transaction's per-item check), not `read_held`, because held_out.v1 reads through
`read_held` and a planted read gives the capture seam no drives; the crash plant raises only on the door's own
final `consume` (the `admit_rows` check consumes a deep copy first); one older-module instance per red.

What was built:
- `posed_problem`: `SHARED_ADMIT = "shared_v1"`; the admit field set accepts `population_admit` + `trial`
  {judged, items, lost 0, held_out "unchanged"} only together (older build at dca7473f refuses: red 8b);
  `PosedActor.admit_factory` (the factory edit, now shared with `expanded`, behaviour unchanged);
  `PosedActor.admitted_onto` (restage on the grown population: reader, out_stats, episode entries by
  (source, target); new rows start empty); `_with_units` (copy of the population plus the new units' rows,
  feed columns, learned rows + weights, factory entries; new ids above every held id; no new source).
- `brain`: the blanket guard is gone; a port admit still refuses while any actor is refused (condition 1). In
  the admit branch: admitting actor solved -> `SHARED_ADMIT` refusal; step 2 = today's `held_silence`, plus
  per-actor counter and the cue / part / other split; ticket checks with the segment (not the population) for
  `admit_rows`; `G7_TICKET_PAID` when the ticket names units the population already holds (consumption derived
  from the admit rows: B's add); then `_g9_shared_admit_judge` (stage via `_g9_population_admit`, held items or
  composite probe, held_out.v1 record per solved actor exact vs a live record taken just before staging);
  then the row (with the fields), install of the judged staged registry (R-NO-GAP), ticket consumed last.
  Replay: a `population_admit` row restages every actor as decided. Counters live in
  `_g9_shared_admit_counts` (apart from `_g9_port_counts`, so spent drivers' reports stay byte-identical).
  `held_output_record(pid, actors=None)` reads a staged registry.
- Crash (B): a raise between install and ticket closes the latch and rolls memory back; the row stands; the
  restart replays it once; the same ticket is then refused `G7_TICKET_PAID` (red 16).

Disclosed limits:
- 2,048 lines: `make_brain` has no pool-width argument, so red 11 runs at the fixture's 256 only. 2,048 is
  owed with a widened port fixture.
- Replaying a shared admit row whose OWNER is refused at a later boot needs the owner's factory from its
  refused carrier: not built. The boot refuses by name (`SHARED_ADMIT_REPLAY_OWNER_REFUSED`) instead of
  skipping a population-changing row. Owed, dated 2026-12-07.
- The old red `test_multi_problem_port_2di::test_admission_on_a_shared_population_is_refused` pinned the
  blanket guard this row lifts. Its helper names the whole population as the segment, so it is still refused,
  now by "full actual segment differs from G7 ticket admission"; the match string was changed to that, no row
  written still asserted.

Runs: 14/14 reds; 298 related tests pass (the /tmp/rel.txt list + the new file), 0 fail after the one
re-pointed match above.

### 10.1 A+B confirmed the build (08:52Z, relayed). First-use list (owed before any live use, not before (a))
- (1, TOP, A 08:53Z) Owner refused at a later boot: today the boot refuses by name
  (`SHARED_ADMIT_REPLAY_OWNER_REFUSED`), which is not acceptable for live use. It must refuse only that actor's
  replay or put the port in a NAMED degraded state, and never stop the whole brain from booting. Red: the other
  actors still boot.
- (2) The 2,048 bit-identity red with a widened port fixture. It also closes before any 2,048 run or any scale
  claim.

### 10.2 First-use items 1 and 2 built (2026-12-07, branch claude/project-thread-gtfq8l off d9c99be1)
- (1) Reds a7f8bd71 (`tests/test_g10_shared_admit_owner_refused.py`), build 32acd780. A shared admit row
  whose owner is refused at a later boot no longer stops the boot. Its population half replays as recorded:
  the owner's KEPT carrier factory (advanced by any earlier such row this boot) is extended by the row's
  segment fields (`admit_factory` refuses unless the row extends exactly that segment), the new units are
  appended by `_with_units`, and every live actor is restaged (`admitted_onto`). The owner stays refused
  and the row is counted in its `skipped`. If no kept factory rebuilds the row (damaged or absent
  carrier, or a retire of the owner's unit replayed earlier this boot), the port enters the NAMED
  degraded state `SHARED_ADMIT_REPLAY_DEGRADED`: every live actor is refused by name with its carrier as
  replayed so far, the population stays at the last row it holds, every later posed row is skipped and
  counted, and `posed_port_report()["degraded"]` names it. Reds: the other actors boot with the
  population byte-identical to apply's and the solved actor's held_out.v1 unchanged; the same checkpoint
  boots to the same bytes twice, and the next boot from that boot's checkpoint keeps the owner refused;
  the degraded state completes the boot. Disclosed at the time: the factory edit for a retire of a refused owner's
  unit is not built (that case degraded rather than replayed; built later as owed item (a)); re-solve stays unbuilt.
- (2) 8aace25d. Red 11 at 2,048 lines with a widened port fixture (`_wide`: the brain's pool law at
  n = 2,048 and PD_H = 2,048; `_bind`'s feed rows now follow PD_H, unchanged at 256). held_out.v1 is
  bit-identical after a silent admit, with non-zero drives in the record. No drift appeared, so no
  fixed-order summation change was needed. The reach filter design r0 sec 2 gives the reason: a silent
  unit contributes exact zeros.
- (3) Reach filter: design r0 only, `g10-shared-admit-REACH-FILTER-DESIGN-1207.md` (c6745acd).
- A+B 09:18Z: items 1 and 2 CONFIRMED. Item 1 folds: reds 4fdc998b, build 4922a7b7.
  - B: a degraded port writes nothing for port actors. Building the red found a gap: a port bind with
    every actor refused took the plain (unjoined) path. It now goes through the join's refused check.
  - A: the rest of the brain (chat teaching, the sleep path) works while degraded.
  - A: the boot report and `posed_port_report()["degraded_recovery"]` carry the recovery note.
  - The degraded state is named again at the next boot (restored from the ledger reasons).
- Owed before first live use:
  - (a) the factory edit for a retire of a refused owner's unit (a plausible live sequence; today it
    degrades);
  - (b) the restated `afferent_bound` red for a shared population (reach filter r1 Q4), which must land
    before the reach filter is used.
- Owed item (b): BUILT at 8b678836 (A+B confirmed with the filter build).
- Owed item (a): BUILT. Red 8a4b1a95, build 8bc75e49. A retire of a refused owner's unit now gives the
  owner's tracked factory the same edit a live actor's factory takes. The edit is one helper,
  `posed_problem.retire_factory`; `PosedActor.retired` and `retired_onto` now call it too, with
  behaviour unchanged. So the owner's later shared admit replays without degrading. The red: retire
  unit 11, then a shared admit of unit 12, then a boot with the owner's carrier damaged. Results: the
  port is not degraded; the population equals apply's except `retired_over == {"ii.twin": [11]}`;
  only the admit's owner half is skipped (count 1, as in item 1). The retire replays as a population
  row and is not counted. A factory that cannot take the edit (absent, or not naming the unit) is
  dropped, and the later admit degrades by name as before. None of the functions changed is on the
  reach filter's pinned path, so REACH_PATH_PIN is unchanged.
- A+B 10:49Z confirmed 8bc75e49 and asked where the `retired_over` difference lives. Reds 204e3eee,
  build 65fbe274.
  - Which side: REPLAY only. Both `_g9_replay_event` retire branches append to it, for each actor
    refused at that boot ("its kept carrier predates the retire"). At apply, a retire with any actor
    refused is itself refused (step 2d-i condition (1)), so apply never writes it.
  - Readers before the fix: the port report (`refused_missing_units`), the population codec, and
    `_g9_slice_digest` (the trial slice digest, through the whole `population.state()`). That digest
    is journaled in `trial_commit_open` rows, so a trial on a refusal boot carried it.
  - Fix: `_g9_slice_digest` deletes it. It is now refusal bookkeeping, read by the report alone. The
    checkpoint keeps it (persistence), as it keeps the refusal ledger and the refused owner's stale
    carrier, which also differ from apply's.
  - Static red: the exact set of functions that name it (codec, the two replay writes, the report,
    the digest's delete). No decision path names it (admit, join, retention read, reach skip), and no
    digest does (held_out.v1, held_digest, prefix guard, slice digest).
  - Poison red: on that boot, poisoning it moves none of those reads.
  - Later rows: on that boot, a later retire and a later shared admit append NO posed row. Both are
    refused by name while any actor is refused, at apply as here.
  - Disclosed: a trial row on a refusal boot still differs from apply's, because its slice holds
    only the live actors. That is not caused by `retired_over`.
  - Both reds fail on 8bc75e49.
- A+B 10:56Z confirmed d6564b38 and asked for three trial-slice reds across a refusal boot. Reds
  0f3fe74c, build 03a372c5.
  - (1) A trial opened before a restart cannot commit after it. The trial registry is held in
    memory only (`_g9_trial_open`: "Nothing is written or appended"), so a restart drops it. After a
    boot that refuses ii.twin, a close is refused by name (G9_NO_TRIAL) and nothing is appended.
    This red is a code cite and passes on the old build too.
  - (2) A trial committed on a refusal boot (slice = ii.xor alone) replays at the next boot with
    the same refusal. ii.xor's carrier and the population are byte-identical to the committing
    boot's.
  - (3) CHOICE: REFUSE BY NAME. Each boot now reads every closed trial bracket after the checkpoint
    against the `trial_digest_masked` its open row recorded, over the boot's own slice (every live
    shared actor, or the problem alone). Before this, the digest was checked at commit only, and
    boot never read it.
    - A mismatch refuses every slice actor by name (G9_TRIAL_REPLAY_MISMATCH), with the carriers as
      replayed. The close row is counted as held back, so the next boot keeps them refused (re-solve
      owes it). The boot completes.
    - The red restores ii.twin at a later boot: the slice becomes (ii.twin, ii.xor), not the
      (ii.xor) that was recorded, so both are refused by name, and still refused at the boot after.
    - On the old build this was a silent accept; the red fails there.
  - Disclosed: the check also fires on any other replay divergence of a closed trial. That is a new
    loud refusal path on every home that commits trials.
- A+B 11:12Z confirmed 03a372c5 with one MEDIUM: recovery became a permanent trap. A trial committed
  over a partial slice mismatches once the refused actor is restored. A's fix taken (no new field, no
  one-way door). Reds 5b99b9c9, build f7f2bba0.
  - On a shared population no trial opens while any actor is refused (G9_TRIAL_REFUSED_ACTOR, the
    join's rule for binds). Nothing is appended.
  - A legacy partial-slice bracket (written by an older build) still refuses by name. The text says
    "a trial committed on a refusal boot (legacy, partial slice), or another replay divergence".
  - Owner restored with no partial-slice bracket: the boot is clean, and both actors take a live read.
  - The legacy fixture is PLANTED: the refusal registry is hidden for the trial's span only, so the
    rows written are the ones an older build wrote.
  - Boot cost: O(closed brackets after the checkpoint x slice size), one slice digest per close,
    bounded by the checkpoint cadence.
- A+B 09:30Z: item 1 CONFIRMED (3133e5a0). Adds: the sleep-while-degraded red also holds every port
  carrier and port row byte-unchanged; the recovery note says "(Luan's action)" for the backup restore.
- LINE FOR LUAN'S LIVE-USE ASK (A 09:30Z): in port mode, ONE refused actor of any kind (a damaged carrier,
  a code-change refusal, a degraded port) blocks EVERY new bind and every shared admit until it is
  resolved. Re-solve, the only resolution short of a lake restore, is not built.
- LUAN'S YES, named (A+B 09:58Z): (i) enabling the reach filter on the live brain; (ii) the first live
  write of the new IMMORTAL posed row kind `reach_retention_loss` (it can only be written by a canary
  FAULT of an enabled filter, so (ii) is reached only after (i)); (iii) any boot of the live lake on a
  build OLDER than this mark: that boot refuses the lake by design. (iii) matters ONLY once a loss mark
  exists on the lake; until then an older build boots as before. These are three separate yeses, not
  one.
- LIVE CENSUS LINE (A 11:21Z): before the first live restart on this build, the live census must CHECK
  (not assume) that Luan's lake holds no partial-slice trial bracket, i.e. no closed
  `trial_commit_open`..`trial_commit_close` bracket written while a posed actor was refused. Expected
  none, since trials have never run live; a bracket found would refuse its slice's actors by name at that
  boot (G9_TRIAL_REPLAY_MISMATCH).
