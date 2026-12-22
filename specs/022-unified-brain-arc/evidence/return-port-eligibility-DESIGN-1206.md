# Return-port eligibility row: one trace per event (DESIGN r0, draft only, 2026-12-06)

Trigger: why-look reading PR 23 f9b2362a. A+B ruled 21:39Z (union, via coordinator): this fix is its own row,
for EVERY posed actor's return rows, and it lands BEFORE the (b) two-sided credit row. (b) is then designed and
checked on the fixed port. Nothing is built until A+B confirm this text. Cloud scratch only. Live stays off.

## 1. The defect (code fact, f9b2362a)

- `GrownReturnPort.apply` (grown_code.py ~613) decays eligibility only by `start - self.clock`.
- The port clock is set to the event's `end`, and posed events abut: the next `start` is that `end`. So the factor
  is exactly 1.0 between events. Nothing decays within an event either.
- `reward_deltas(self.eligibility, reward, lr)` (~640) then applies lr x R x the WHOLE accumulated trace at every
  teach event, whether or not any pairing happened in it.
- Measured (50110): S-high's trace froze at [2.647, 1.765, 1.765, 2.647] after 5 crossings in epochs 1-2. Every
  later move was lr x R x that frozen trace, with no firing.
- Precedent in the same codebase: the readout learner clears its trace at the start of each trial
  (interaction_learning.py:507, "fresh trial: clear eligibility + spike history"). Grown-output deposits build a
  fresh `e = [0.0]` each call. The port is the odd one out.

## 2. Form (A+B: reset per event, no decay)

- At the start of each `apply`, every row's eligibility is set to 0.0. The trace forms only from this event's
  pairings (causal: this event's post with this event's pre, including delivered rows; anticausal: this event's
  packet arrival with a post). This event's `reward_deltas` consumes it once. After the deltas, eligibility is set
  to 0.0 again, so no trace survives an event (state, carriers and digests hold zeros).
- `decay_eligibility` is removed from `apply`. tau_e stays in the rule dict, unused by the port, with a comment. It
  is not deleted, because the bind row records it.
- Stale pre/post: the trace is reset, but `pre`/`post` times still carry across events (the return context the
  ports were built for). A cross-event pairing therefore still forms eligibility, in the event where the later
  spike falls, and is consumed there. The why-look measured these stale pairings as negligible (< 0.0005). r0 keeps
  that behaviour and asks A+B (Q1) whether to keep it or to pair only within the event.
- Learn OFF (reads, neutered, masked rows): no deltas, and eligibility is still reset at the start and end. So a
  read never leaves a trace that a later teach could consume (the H amendment already restores the port around a
  cold read; this covers warm reads).

## 3. Callers of reward_deltas (complete list, grep at this sha)

1. `grown_code.GrownReturnPort.apply` (~640): THE defect. Fixed here.
2. `posed_problem.chat_grown_deposit` (~2330): `e = [0.0]` is built fresh per call from this turn's latency.
   Unaffected.
3. `r_stdp.RSTDPNeuron.reward` (~270): the generic neuron. Its callers:
   - the readout learner: trace cleared per trial, interaction_learning.py:507;
   - task_set's shifter: `step()` every tick, a tick decay, not a clock gap;
   - `r_stdp` charge measurement: `step()` between deliveries;
   - the plasticity stack: plasticity_rule_stack.py:430, a pinned file, not touched;
   - calibration and self-tests.
   None of these decays by a clock difference. All unaffected. The generic neuron is NOT changed.

Red R-TRACE-ONCE (A+B 3a):
- After a teach that pairs, a second teach with no new pairing (no crossing, no arrival on any row) changes no
  weight, for any reward.
- Put-back: the old code moves the weights.

Red R-TRACE-OWN-EVENT (A+B 3b), one case per caller in the list:
- Each event's teach consumes only that event's trace. Planted: event 1 pairs on row r, event 2 pairs on row s
  only, and event 2's delta on r is 0.
- Cases 2 and 3 are pinned as already satisfying it.

## 4. P4b and replay

- Fact: posed replay recomputes port deltas (`_g9_replay_event` -> `_effect` -> `_pose` -> `port.apply`). So a
  version marker is needed.
- Marker:
  - the port's rule gains `"trace": "per_event"` in the factory written at bind. It is set by the factory builder
    for new binds;
  - `apply` takes the reset path only when the marker is present;
  - a port without it behaves as before (byte-equal).
- One-way door (A+B 4b, dated line in the multi-problem port build record):
  - Older builds refuse a bind row carrying the marker by its exact field set.
  - On the new build, an actor WITHOUT the marker whose journal or carrier holds return-row learning (any port
    teach with learn on) is REFUSED at replay or restore, never replayed under the new rule:
    "G9_RETURN_TRACE_PREFIX: return rows learned under the stale trace".
  - An actor without a port, or with no port teach event, replays byte-equal under its recorded rule.
- Reds:
  - R-TRACE-DOOR, both ends, with the older reader loaded via `git show`.
  - R-REPLAY-BYTE: an old journal with no port teach replays byte-equal (digest equal before and after).
  - R-REPLAY-NEW: a marker journal replays to the live state, with the port state_dict equal.
- Live: the read-only check before landing that no live posed carrier exists.
  - Today, no live caller binds a posed actor: first live pose is Luan's yes.
  - The check is re-run, and its output quoted, before this lands anywhere.

## 5. Retention and the evidence sweep

1. Read-only fact scan, before the build: every reading, pin and golden in which return rows learned with learn on.
   - Candidates from a grep at this sha: test_multi_problem_port(.py, _2di, _2dii), test_g9_posed_actor (H_ROWS
     rows 6-7, port goldens, pool-marked), test_g10_alpha_route, test_gate10_*, test_one_grower_t6c_retire,
     test_r1_solved_line_set, test_stack_on_certificate, test_g3_separability_reader.
   - Evidence: multi-problem-port-build-1205.md, g3-c16-port-control-1205.md (C16 is the arm path; scan
     confirms), g3-posed-retention-block-CRITERIA-DRAFT-1206.md, the alpha learnability result.
   - The scan reports, per item, "uses port learning: yes/no".
2. Each pin that moves is re-pinned by a dated amendment naming the cause. A put-back red (the marker removed)
   restores the old value, showing the move comes only from this fix.
3. Retention check on solved problems: for each fixture with a solved actor and port rows, the held reads are equal
   before and after the fix. Report any item that changes, and do not absorb it.
4. Evidence label: every result that relied on return-row learning reads "pre-fix (stale return trace)" until it
   is re-read. Alpha learnability NOT SHOWN stands as a reading of the code as it was.

## 6. Same bug class: traces decayed by a clock difference

Scan (grep for `decay_eligibility(` and `start - self.` / `- self.clock`) at this sha:
- `grown_code.py:613`, the return port: THE one. Fixed here.
- `r_stdp.RSTDPNeuron.step(dt_step=1.0)`: callers pass ticks, not a clock gap. Unaffected.
- The readout learner: per-trial clear. Unaffected.
- Grown-output deposits (`chat_grown_deposit`): `e` is recomputed from this turn's latency on each call, with no
  stored trace. Unaffected.
- The posed return context (`pending`/`pre`/`post` across events) is a time carry, not a trace. Section 2 Q1
  names it.

## 7. Scale and cost

- Reset is O(rows) per event, the same order as today's decay loop.
- No new state: eligibility is stored as zeros between events, and a later schema could drop it (not in this row).

## 8. Questions for A+B

- Q1: Stale-pre/post pairings across events form eligibility in the later event. Keep them (r0) or pair within
  the event only?
- Q2: The marker lives in the rule dict of the bind row (r0). Or in a separate factory field?
- Q3: A pre-marker actor with port learning is REFUSED (r0). Confirm there is no migration path. A re-pose under
  the new rule starts from the bind.

## 9. Order after this row

(b) two-sided credit at the unit, on the fixed port, plus the (a) w_max guard line. Then the learnability re-run as
a dated amendment on fresh board seeds, with a red that neither start already passes.

## 10. r1: A+B CONFIRMED FOR BUILD (21:42Z, union), folds and build choices (own commit before the reds)

Folds:
- Q1, within the event only. A pairing forms only from times inside the event. Causal pairing needs this event's
  post and a pre at or after `start`: a delivered packet, or a pending arrival from an earlier event that lands in
  this one. Anticausal pairing needs a post at or after `start`. A spike from an earlier event that does not arrive
  in this one is dropped. pre/post times still carry, for the return context.
  Red R-TRACE-NO-CROSS: a pre in event k never pairs with a post in event k+1.
- Q2, the marker is its own top-level field `"trace": "per_event"` in the bind factory, beside `out_band` and
  `composite` (G3's reading of "top-level bind-row field": the factory is the recorded bind payload and travels
  in every carrier).
  - The door adds it to every live bind whose segment has units, so every new port actor carries it. A bind with
    no units has no port and is unchanged, byte-equal.
  - DATED LINE (2026-12-06): `tau_e` in the port's rule dict is UNUSED under the marker.
  - Red R-TAU-E-UNREAD: a marker port with tau_e removed from its rule behaves identically.
- Q3, no migration.
  - OWED before landing: a read-only census of the live lake copy (Luan's machine) for pre-marker actors with port
    teaching. If the count is 0, refusal stands. If it is above 0, STOP and send it to the coordinator (Luan's
    call; A's option is a per-event rule version).
  - The census cannot run in the cloud (no live lake here). The device thread is asked to run it.
- B MEDIUM: a pre-marker port actor with NO port history (teaches == 0) gets a marker row
  `{"op": "trace", "problem_id": p, "trace": "per_event"}`, journaled by the live door BEFORE its first teach row.
  Red R-MARKER-ROW: replay reproduces both rows and the state.
- A: positive control. Re-run the why-look replay on spent 50110 under the fix, report-only. Expected: the trace
  is zero after every teach.

Refusals (`G9_RETURN_TRACE_PREFIX`):
- A teach on a port actor without the marker (and arm not RSTDP_NOTUNE): refused in `validate_effect`, live and
  replay alike. Live, the door writes the marker row first when teaches == 0, so this hits only actors with port
  history. In a trial or bracket the door writes no marker row, so the teach is refused there.
- `PosedActor.restore` of a carrier with a port, no marker, teaches > 0 and a learning arm.
- Older builds refuse the factory's `trace` field (exact factory field set) and the `trace` op (unknown op).
  R-TRACE-DOOR covers both, through `git show`.
- "Port history" = `teaches > 0` on a port actor. DISCLOSED proxy: an RSTDP_NOTUNE port never learns, so it is
  exempt.

Red intents (tests/test_return_port_trace.py):
1. R-TRACE-ONCE: a teach that pairs, then a second teach with no new pairing, changes no weight, for any reward.
   Put-back: a pre-marker port moves.
2. R-TRACE-OWN-EVENT: event 1 pairs on row r, event 2 pairs on row s only, so event 2's delta on r is 0. Caller 2
   (`chat_grown_deposit`) and caller 3 (readout per-trial clear) are pinned as already satisfying it.
3. R-TRACE-NO-CROSS (Q1).
4. R-TAU-E-UNREAD (Q2).
5. Eligibility is all zero in state after every apply, teach or read.
6. R-MARKER-ROW (B): the marker row is journaled before the first teach and replays to equal state.
7. G9_RETURN_TRACE_PREFIX: a pre-marker actor with history is refused on teach and on restore. A no-port bind is
   byte-equal.
8. R-TRACE-DOOR: the older build (git show) refuses the marker factory and the trace op.
9. The pre-marker branch is byte-equal to the old code on the same inputs (put-back).

## 11. Build record (2026-12-06)

Code:
- `grown_code.GrownReturnPort.apply(..., per_event=False)`. When True:
  - eligibility is cleared at the start, with no decay;
  - causal pairing needs pre >= start, anticausal pairing needs post >= start (Q1);
  - eligibility is cleared again after the reward step.
  The False branch is the old code path, byte-equal.
- `posed_problem`:
  - `TRACE_PER_EVENT` and `TRACE_OPS`;
  - factory field `trace`, which may only be `per_event`;
  - the `trace` row type;
  - `PosedActor.stale_trace_learner()`;
  - `validate_effect` refuses a pre-marker teach (`G9_RETURN_TRACE_PREFIX`) and checks the trace row (port, no
    marker, teaches == 0);
  - `_effect` adopts the marker (a new factory dict);
  - `restore` refuses a pre-marker carrier with teaches > 0;
  - `_pose` passes `per_event` from the factory.
- `Brain._g9_trace_marker` (live door only):
  - adds the marker to EVERY live bind. Dated correction to sec 2/10: this includes binds with no units, because
    a later admit creates the port from the bound factory. So a no-unit bind row is no longer byte-equal. What
    stays byte-equal is replay of old journals with no port teach;
  - writes the marker row before the first teach of a pre-marker port actor with no history.

Q3 census (coordinator 21:50Z): 0. The read-only copy D:\AI-project\lanes\lake-copy-1206\g10-copy was taken
2026-12-06 16:57:14Z.
- posed_problem_events 0 and solved 0, over 784,868 episodes.
- A byte scan finds "g9.posed" 0 times and "out_eligible" 0 times.
- The live brain_lake.bin sha256 is 695d01cfd0f3..., the same as the copy.
Refusal stands; no migration.

Reds: tests/test_return_port_trace.py, 15 cases, all pass.
- Port-level, with a put-back for each: R-TRACE-ONCE, R-TRACE-OWN-EVENT (plus callers 2/3 and the caller list),
  R-TRACE-NO-CROSS, R-TAU-E-UNREAD, empty after every apply.
- Brain-level: every bind is marked; R-MARKER-ROW (trace row then teach row; replay through `_effect` equals the
  live state except event ids); G9_RETURN_TRACE_PREFIX on teach and on restore; typed row.
- R-TRACE-DOOR: the d78f568d posed_problem, via git show, refuses the field and the row.

Moved pins, each by a dated amendment in place:
1. test_multi_problem_port one-problem GOLDEN. Cloud re-pinned to 24269d38...
   - New `GOLDEN_PRE_TRACE` keeps the old value on both keys. The put-back red
     `test_the_golden_moved_only_by_the_eligibility_row` matches it byte for byte, so the move comes from this row
     alone.
   - The density and H chains apply the put-back first.
   - The Windows GOLDEN is OWED (None): a named red there until recorded on Luan's machine.
2. test_multi_problem_port_2b flag-on byte-identical: reads the same GOLDEN; passes on the new pin.
3. test_g10_alpha_route delivered-rows red: eligibility is read at the reward step (spy on `reward_deltas`) and is
   empty after.
4. test_g9live_apply bind-row source: the expected row carries the marker.
5. test_grown_output_band R-BAND-DOOR: the marker is stripped so that red pins the band door alone.

Regression: 736 cases in the posed/port/g9/g10/gate10/trial/band/replay files. The only failures are 3
pre-existing ones that also fail at HEAD without this change:
- test_import_direction allowlist;
- test_fcc_e5 (h5py missing in the cloud);
- test_g9live_live_home ledger surface.
Pool-marked, run serially: 41 pass (port goldens, posed actor restarts, trial door, adapter, trial grower, alpha,
band).

Retention (sec 5.3):
- No held-read assertion moved.
- Every solved-fixture suite passes unchanged: gate10 held silence, r1 solved line set, t6c retire, port 2d-ii,
  stack-on certificate, separability reader.
- No other reading or pin moved.

Evidence labels "pre-fix (stale return trace)": the alpha learnability RESULT, the why-look READING, and the
multi-problem port build record. C16 is not labelled: it is the arm path, where grown OUTPUT weights learn and no
return row does.

Owed:
- the Windows GOLDEN value;
- the positive-control why-look under the fix (next, report only);
- the census re-check quoted again before landing.

## 12. Positive control (A): why-look replay under the fix, spent 50110, report only (2026-12-06)

Script: /mnt/project-files/g10/whylook-50110/whylook_fixed.py, at 23e4154e. It is the same driver, with the
identity red dropped because behaviour changes by design. Log: g10-alpha-whylook-50110/log_fixed.json.

- The trace is zero after EVERY teach, and no eligibility is carried in, on all 48 logged trials (both starts).
  This holds as designed.
  - The logger's `e_added` reads 0 because it is computed after the call, which now clears the trace. That is a
    logging artifact.
- S-low: as before. No crossing, so no change: "learning needs a firing start" stands.
- S-high:
  - Unit 40 now crosses on every trial in epochs 1-6, because the rows no longer collapse toward 0.
  - Weights move only on crossing trials, and only on the rows delivered in that trial.
  - End of 40 epochs: x = [0.535, 0.584, 3.039, 2.990]. The GREET rows grow and the GOAL rows shrink.
  - The read still answers GREET on all 4 combinations (FAIL).
  - This is the credit-assignment fault A+B named (P2), now on a clean trace. The reward follows the READ, which
    answers GREET. So the trials that deliver a GREET row (GR, RG, RR) are rewarded, and GG, which delivers only
    GOAL rows, is punished.
- Conclusion: the eligibility row removes the stale trace and nothing more. The runaway without firing is gone,
  and the anti-AND drift from read-based credit remains. That drift is the (b) row's job. Nothing is spent and
  nothing is claimed.

## 13. A+B CONFIRMED 23e4154e (22:12Z). Record lines asked for

- Census source: the count was run on Luan's machine, read-only, on the copy
  D:\AI-project\lanes\lake-copy-1206\g10-copy, taken 2026-12-06 16:57:14Z. It found 0 posed actors, and the live
  lake sha 695d01cf... matched the copy. Section 11 holds the full numbers.
- OWED: the Windows GOLDEN re-pin (test_multi_problem_port PINS, Windows key "GOLDEN": None until recorded).
- PRE-EXISTING failures, which also fail at HEAD without this row and are routed to their owners via the
  coordinator:
  - test_import_direction::test_allowlist_is_exact_and_pins_the_design_inventory: the posed_problem -> g5 cells
    import counts differ from the allowlist; owner is whoever last widened those imports;
  - test_fcc_e5_engine_ports::test_control_growth_stop_entry_found_by_the_same_lookup: h5py is missing in the
    cloud (cloud env);
  - test_g9live_live_home::test_ledger_public_surface_is_unchanged_and_refuses_a_non_owner_store: G9LIVE / landing
    owner.
