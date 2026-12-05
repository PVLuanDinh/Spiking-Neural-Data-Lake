# D1-SLOTS PREREG v1 -- pre-allocated unit slots with an active bit in the kernel (D-352 row D1)

Author: Opus row subagent of g5-builder-1 (kernel group), written 2026-11-06 (clock time stamped at the freeze post).
STATUS: DRAFT for g5-reviewer GO + g5-reviewer-2 enforcer AGREE; frozen by sha256 before ANY D1 data (D-239).
Code read at: worktree `D:\AI-project\lanes\b1-d1-slots-1106`, branch claude/b1-d1-slots-1106, HEAD 2f5a9c22 (int3).
Phase 1 only: nothing in src was edited and no python was run to write this file. Every file:line below is at 2f5a9c22.

## Engine part served (D-353, binding)
- **Part:** the ENGINE'S TICK for the liquid reservoir (the kernel group's part) AND GROWTH INTO THE RESERVOIR.
  P4d (docs/POLICIES.md:542-622) draws the brain growing new neurons and feeding them into the reservoir, and
  binds two sentences this row mechanizes for the reservoir: *"Units are journaled into the lake when grown; a
  prune removes a unit from the active network, never its lake record"* and *"Reservoir state in the lake,
  rebuilt at start ... a restart rebuilds it exactly."*
- **Today:** the reservoir (`KernelLsmPool`, reservoir/recurrent_pool.py:554) grows one unit per join by
  rebuilding the whole kernel. `apply_join` (recurrent_pool.py:770-839) recompiles the full synapse table, builds
  a new KernelState and KernelTick, and copies every array through Python lists (:812-836). The reservoir has NO
  prune at all: a fed unit, once joined, can never leave the active network. The P4d prune sentence is unmet for
  the reservoir.
- **How the engine's own outcome changes:**
  (a) **Behaviour: unchanged on purpose.** A grown pool's spike trains must be byte-identical to the exact-size
      lake rebuild (section 4, E1). Any change in the engine's solve outcome is a RED, not a result.
  (b) **New capability:** a reservoir unit can be pruned (bit cleared, lake row kept). A restart rebuilds the
      pruned pool exactly from the lake (E4).
  (c) **Cost of growth in the engine's own growth path:** wall time per join of `feed_readout.join_fed_unit`
      (the engine's join seam), and the reservoir tick cost at equal active units (E5, E6).
- **How it is measured:** on the engine's join seam and reservoir class themselves (`join_fed_unit`,
  `rebuild_joined_pool`, `KernelLsmPool.step`), never on a synthetic kernel bench alone.
- **Disclosure, load-bearing:** the live brain does not tick this reservoir's growth today. The join seam is
  EXEMPT "wire" in dormancy_gate.py:131-142, with owner T117a (tasks.md:258, unticked). So (b) and (c) reach the
  live engine only when T117a binds the join into the live grower. See section 5 and open question Q1. If the
  reviewers judge that this makes D1 an isolated-benchmark row under D-353, D1 waits for T117a or rides with it.
  D1 does not argue that point.

## 0. Raising-ambition self-apply (SNDL hook)
- **Axis:** SCOPE of the slot mechanism (how much of the growth/prune contract it carries).
- **Ladder:**
  1. Grow-only slots in KernelTick (flip a bit, no prune), with a synthetic bench.
  2. **PICKED:** grow AND prune as bit flips on the engine's reservoir. Both events are journaled lake rows. The
     restart rebuild (`rebuild_joined_pool`) replays both. The proof is byte-identity against an independent
     exact-size oracle, with planted reds on every gating path and tick cost under a pre-registered bound.
  3. Rung 2 PLUS binding the join and the prune into the live grower and sleep (GrowthLoop admission -> join;
     sleep prune -> silence).
- **What rules out rung 3:** rung 3 is T117a's scope. That task has a named owner (tasks.md:258, launcher
  D-92) and its own retire condition in dormancy_gate.py:136-142. Folding it in would make one row's diff carry
  two rows' claims and one battery verdict, which breaks "one change per commit" (Cross-cutting invariants).
  It would also move the kernel-group stack head, which builder-1 keeps local (D-352).
- **Range considered:** BrainCog CustomLinear masks (a weight mask, gated per forward pass). SD-SNN/DSD-SNN
  (structure masks). The rejected variant is a per-tick mask multiply in `_propagate`: it costs every tick, while
  a member-list gate costs only at a flip. Persistence-counted regrowth stays refused (DESIGN-STUDY "Do not
  adopt").
- **Outside judges:**
  - the exact-size oracle (section 4, built by an independent code path in the test module);
  - the lake-tracking control, which must DIFFER when a ledger row is dropped;
  - g5-reviewer-2's enforcer pass.

## 1. The claim and exactly what changes
**Claim.** The kernel can hold a pre-allocated capacity C >= N of unit slots, each with an active bit. Then:
- a reservoir join = activating the next free slot plus an incremental bundle merge, with no new KernelState or
  KernelTick;
- a prune = clearing a slot's bit, editing its bundles out of routing, and journaling a lake row;
- runs are byte-identical to the exact-size lake rebuild;
- the tick costs no more than the exact-size kernel at the same active set (bound in E5).

### 1.1 Capacity rule (P1: derived, no magic constant)
- `C = N + h`. `h` = the caller's remaining P4d unit budget for the open problem, i.e. GrowthLoop's
  `ProblemRecord.budget - spend_since_teach` (growth/growth_loop.py:88-91). The budget is itself relative to a
  persisted running baseline (P4d "pause at a budget"; growth_loop.py:1-18).
- Until T117a binds the grower, `h` is an explicit constructor argument with **default 0**. At h = 0 a pool is
  exactly today's size, and every join takes the exhaustion branch (1.5), i.e. today's cost and arithmetic.
- Free slots exist only at the tail. Unit ids are never reused (grown_code.py:57 "minted at admission, never
  reused"; growth_loop.py:261 births are IMMORTAL), so the slot index IS the unit index. A pruned slot stays a
  tombstone in index space.
- The partition rule `unit_index % P` is unchanged (kernel_tick.py:5-20: grown units join existing partitions).

### 1.2 The active bit
- **Storage:** a new SoA field `("active", "|b1")` appended to `FIELDS` (kernel_state.py:56-62). Born units start
  True; free slots start False.
- **Frame:** per the module's own rule (kernel_state.py:24-25, :51-53), a layout change ships a new frame name.
  `_FRAME` becomes `"kernel_state.v2"`. Migration disposition: `from_blob` (:126-148) reads a v1 frame as
  all-active, because a pre-slot frame has no free slot. It refuses whole on everything else, as today. See Q3.
- **The tick reads the bit only through `_members`** (kernel_tick.py:198): partition p's member array =
  `idx[(idx % P == p) & active]`. It is rebuilt only for partition p, and only at a flip. Therefore:
  - `_propagate` (kernel_tick.py:206-235): **body unchanged.** An inactive slot is not a member, so it is
    never integrated, never fires and never resets.
  - `_route` (kernel_tick.py:237-245): **unchanged.** Only fired units route, and an inactive slot never fires.
    `by_pre` holds no entry for a free slot. A prune deletes the pruned unit's `by_pre` entry.
  - `_deliver_and_rotate` (kernel_tick.py:254-280): **unchanged.** A free slot has no incoming edge. A prune
    removes the pruned unit from every bundle's posts at the flip (1.4). So no accumulator cell of an inactive
    slot is ever written, and the invariant `acc[p][inactive] == 0` holds after every tick (R3 tests it).
  - `tick` (kernel_tick.py:282-307): `ext_q` is indexed over the full slot space. KernelLsmPool pads its
    length-N drive to C with zeros (1.6).
  - `partition_imbalance` (kernel_tick.py:309-314) counts members, so it now reports ACTIVE balance. That is
    honest under P4d prune, and disclosed.
- **New KernelTick methods**, after :314, local to the file:
  - `activate_slot(u, sign)`: refuses a slot that is active, out of range, or not the lowest free slot;
  - `silence_slot(u)`: refuses an inactive slot. On success it writes the tombstone: v = v_reset, refrac = 0,
    acc = 0, last_spike kept as history. It drops `by_pre[u]` and filters u out of every bundle keyed to
    partition u % P.
  - The names avoid method_dormancy_gate's LEARN_VERBS substrings (method_dormancy_gate.py:48-60). That gate
    therefore CANNOT see these methods. P3 rests on section 5, disclosed.
- **New Synapses method:** `Synapses.merge(pre, post, weight, delay)` (Synapses at kernel_tick.py:144-176). It
  calls `compile_bundles` (kernel_tick.py:91-141) on the DELTA edges only, then merges the result per key, posts
  in post order. `compile_bundles` stays THE ONE compiler (its docstring, :92-96): quantize and key happen only
  there, and merge never quantizes. `Synapses.empty` (:163-176) already names an "incremental compile" as its
  intended successor. D1 is that successor, and `empty` gains its first caller (provisioning free capacity).
  A re-targeted entry (a join's A4 coin) is a remove-from-old-key plus an add-under-new-key, through the same
  merge.

### 1.3 Growth -> bit flip + lake record
- `KernelLsmPool.apply_join` (recurrent_pool.py:770-839):
  - **KEEP:** every refusal, verbatim (:786-818); the staged params fingerprint and its journaled-params check
    (:819-823); `dry` (:824-825); the boundary re-anchor (:837-838).
  - **REPLACE** the rebuild block (:812-836). The new path writes the row-N entries and the retargeted cells
    into a C-row backing buffer of `pre`/`w`, whose live views are `[:N+1]`. It then calls
    `Synapses.merge(delta)` and `KernelTick.activate_slot(N, sign)`. No new KernelState or KernelTick, and no
    `grow_vector` carry.
  - The dry run stages the fingerprint from the MERGED canonical edge set, without writing. A test asserts that
    it equals the full-compile fingerprint (T3).
- **The lake record is unchanged:** one `"join"` row via `Ledger.record_event` (feed_readout.py:150;
  growth_loop.py:345), written ahead of the apply.

### 1.4 Prune -> bit clear + lake record kept
- New `KernelLsmPool.silence(unit)`:
  - **refuses:** an unknown unit, a born unit (born units are the drawn network; see Q2), an already silenced
    unit, a lesioned pool, or a bundle in flight (the same rule as the join, recurrent_pool.py:787-788);
  - **otherwise:** calls `KernelTick.silence_slot`, then re-anchors the boundary.
- New `feed_readout.silence_joined_unit(pool, unit_id, ledger)` journals ONE `"silence"` row, write-ahead,
  then applies it. The op name is REUSED from the grown segment's existing journal op
  (grown_code.py:65-66, `apply_unit_row` "silence" at :203-204). That keeps one prune vocabulary for a unit,
  not a second (P2).
- `rebuild_joined_pool` (feed_readout.py:156-177) replays `"silence"` rows in lake order, beside `"join"` rows.
- The join row and the unit's birth row are never removed (P4d; growth_loop.py:261).

### 1.5 When slots run out (N == C)
- One reprovision: `_provision(C')` with `C' = N + 1 + h_now`. `_provision` is THE builder for birth, restart
  and exhaustion (`reset_carriers`/`_start`, recurrent_pool.py:624-637, :682-685, re-parameterized by capacity).
  It copies state bytewise, exactly as today's join does. With h = 0 this equals today's per-join path, so the
  exhaustion branch is the incumbent behaviour, not a second mechanism.
- A grown edge with delay > `max_delay` cannot fit the rings. Today every join edge has `DELAY = 1`
  (recurrent_pool.py:579), so this is REFUSED, not silently reprovisioned.

### 1.6 Other touch points in recurrent_pool.py (the grower's write path)
- `__init__` (:582-600): a new keyword `headroom=0`.
- `_start` (:624-637): `KernelState([("pool", C)])`, free slots inactive, thr = THR.
- `step` (:687-699): pad the drive to C; `s` stays length N.
- the `acc` property (:671-680): sliced to N.
- `fingerprint` (:841-855): hashes the N-prefix of the state arrays plus the active field. Free-slot bytes are
  excluded, so headroom cannot move a fingerprint.
- `__deepcopy__` (:891-910): the replay capture carries the active field and the capacity.
- `lesion` (:701-...): recompiles at capacity.
- `_FloatTwin` (:1151-1186) subclasses the pool. Its step must keep working: it is the R-b3 float oracle, and
  T7 checks it.

### 1.7 Stack order (builder-1 owns every kernel_tick change)
D11 (recording flag on KernelState) -> **D1** -> D4 -> D6 -> D5 -> P5ROUTE v2.
- **D1 rebases onto D11 as landed.** If D11 adds a FIELDS entry, D1's frame bump folds into the same v2 name
  with one migration disposition, not v3. That is Q4.
- **What the next rows will see:**
  - **D4** (pluggable dynamics in `_propagate`): `_members[p]` is already active-only. A plug-in must take its
    unit set from `_members` and never from `range(n)`. The `active` field is a SoA field like `v`. Byte-identity
    vs the exact oracle (T1) becomes D4's LIF-parity baseline too.
  - **D6** (int8 per-group weights in `compile_bundles`): `Synapses.merge` and `silence_slot` edit bundles as
    `(posts, q)` tuples. If D6 adds a per-group scale to a bundle, merge must carry the scale and filter must keep
    it. D6 owes a merge-vs-full-compile equality test, the same as T3.
  - **D5** (synaptic trace in delivery): delivery is unchanged by D1. A per-synapse trace array must be
    filtered with the posts in `silence_slot` and extended in `merge`.
  - **P5ROUTE v2** (`_route`): `_route` is untouched by D1. `by_pre` loses pruned keys, which only shortens
    routing.

## 2. Existence check BEFORE proposing anything new (P2)
**Instrument first.**
- My first sweep used `grep -E "def join\b\|def apply_join"`. In ERE `\|` is a literal pipe, and it returned
  **0 files**. That was a false negative of the instrument, not of the tree.
- Re-run as `grep -rnE "def (join|apply_join)\b" growth reservoir`, it found the KNOWN POSITIVE
  `reservoir/recurrent_pool.py:730 def join` and `:770 def apply_join`. Every grep below uses that corrected
  form. The integrator re-runs the same sweep with `git.exe grep -nE` on int3 and origin/main (Q5).

**Searches over `src/snn_data_lake/growth` and `reservoir` (file counts):**

| pattern | files | finding |
|---|---|---|
| `add_unit` | 2 | function_preserving_growth.py:149 `add_unit_gradmax` + placement.py:956. SpikingGrowthLayer in-weight init, not a kernel slot. |
| `rebuild` | 7 | feed_readout.py:156 `rebuild_joined_pool` (THE restart path; D1 extends it). The others are NGSNN tensors and docs. |
| `active` | 6 | **grown_code.py:63 `GrownUnit.active: bool = True` + `silenced()` :65-66 + op "silence" :203-204.** |
| `alive` | 2 | prose only. |
| `mask` | 13 | basic_components.py:83 `Connections` (a dense masked matrix; kernel_tick.py:83-85 already records it as distinct). No kernel unit mask. |
| `prune` | 8 | candidate_lifecycle.py prune_unearned/heldout_prune (NGSNN rate columns: a different substrate). No reservoir prune. |
| `slot` | 10 | `__slots__` and the ring slots of kernel_tick only. |

Two more checks: `"silence"` / `.silenced(` across all of src has **0 emitters** (only apply_unit_row's own
branch). `grow_rows`/`grow_vector` are used by recurrent_pool.py:812-836, feed_readout.py:128 and
growing_learner.py:170.

**graph-exists** (`node C:\Users\vinhl\.claude\hooks\graph-exists.js "<q>" --root <worktree>`):
- "pre-allocated unit slots active bit" -> 1 hit, engine/signal_ring.py (a record ring, not units; distinct);
- "kernel unit active mask" -> kernel_tick.py:206 `_propagate` and recurrent_pool.py:554 `KernelLsmPool`
  (the code D1 edits), plus mask helpers in other instruments (h01_distance_kernel, eprop_kernel offdiag);
- "grow reservoir pool unit join" -> recurrent_pool.py, kernel_tick.py, feed_readout.py, grown_feed.py.
- The KNOWN POSITIVE fired: the third query found the join seam I already knew exists.

**Verdict: MERGE, not a new mechanism.**
- (i) The active-bit-with-kept-record semantics already exists once, for the brain-side grown segment
  (`GrownUnit.active` + journal op "silence"). D1 does not add a second vocabulary. The kernel bit is the
  reservoir-side application of the same op, driven by the same journal row kind. Source of truth = the lake
  row; the bit is derived on rebuild.
- (ii) The reservoir's only grow path is `apply_join`. D1 replaces its rebuild block in place, so one apply path
  survives (P2 merge-specific guard: no flag, no mode switch).
- (iii) `Synapses.empty` + `compile_bundles` are reused as the provisioning and merge base. No second compiler.

## 3. P2 retirement: grow-by-rebuild
- **The path:** `KernelLsmPool.apply_join` lines 812-836. It runs `grow_rows` of pre/w through Python lists,
  a full `_compile`, `_start()` (new KernelState + KernelTick), a `grow_vector` carry of every state array and of
  every partition accumulator, a copy of tick_index, and a regrown `s`.
- **Every caller:**
  - `KernelLsmPool.join` (recurrent_pool.py:732);
  - `feed_readout.join_fed_unit` (:148 dry, :151 apply);
  - `feed_readout.rebuild_joined_pool` (:175);
  - tests: test_recurrent_pool.py:1409-1582 (10 join tests incl. `test_join_carries_carriers_bytewise` :1498,
    `test_join_breaks_identity_with_unjoined_twin` :1528, `test_join_r_b3_agrees_at_257_and_512` :1557);
  - tests: test_feed_readout.py:350-464 (7 join/rebuild tests).
  - No live-brain caller (dormancy_gate.py:131-142; tasks.md:258).
- **Unique capabilities, ported FIRST and each tested before the old block is deleted:**
  1. carriers bytewise, with unit N at rest (`fill=fresh[n].item()`, :832) -> a free slot is provisioned at
     the same rest values (T4);
  2. tick_index continuity (:835) -> the same KernelTick, so it is trivially kept (T4);
  3. the staged params fingerprint before any write (:819-823) -> computed from the merged table, and equal
     to the full compile (T3);
  4. every refusal (:786-818) -> unchanged code, the existing refusal test (:1538) re-run;
  5. the boundary re-anchor (:837-838) -> unchanged;
  6. encoder-row growth (:825-827) -> `w_in` rows kept at N (percept_drive's matrix), unchanged semantics.
- **Retirement step:** lines 812-836 are deleted in the same commit that lands the slot path. Survivor count after:
  - one apply path (`apply_join`);
  - one builder (`_provision`);
  - one compiler (`compile_bundles`).
- The exact-size rebuild survives only as the TEST oracle (`tests/test_kernel_slots.py::_oracle_rebuild`).
  src never imports it.

## 4. P8: success criteria, reachable reds, the non-method control
**Control (NOT the method):** `_oracle_rebuild`, an independent exact-size lake rebuild in the test module.
- **At each join event:** it calls `compile_bundles` over the FULL current edge list at n_units = N+1, builds a
  fresh exact-size KernelState and KernelTick, and carries the state bytewise. That is the incumbent algorithm,
  re-implemented from its contract and not imported.
- **At each silence event:** it uses a DIFFERENT formulation. It does not remove the unit. It zeroes every q into
  and out of the unit and sets its thr to float32 +inf (neuter-by-weights, not by member list).
- **Comparison (canonical, P-independent):**
  - fired trains, byte-equal `fired.tobytes()` per tick;
  - state arrays on ACTIVE slots, byte-equal;
  - canonical live edges (`_live_edges`, recurrent_pool.py:645-657), restricted to edges whose endpoints are
    both active and whose q != 0, equal. The same restriction is applied to both sides.

**Endpoints. All are exact equalities except E5/E6; no inferential statistics:**
- **E1 (byte-identity):** the slot pool (headroom h) vs `_oracle_rebuild`, through a scripted schedule:
  - born pool N0 = 256 (the birth N, recurrent_pool.py w_in docstring :141);
  - 3 joins at ticks 5, 9, 9+1;
  - 1 silence at tick 20;
  - 1 more join at tick 25;
  - 40 ticks, drive = `fixture_percepts()` (recurrent_pool.py, DIAG_SEED 777).
  - h is crossed over {0, 1, 4, 52}: 0 = the incumbent-cost branch; 52 = the G2 first budget,
    growth_loop.py:78. Threads T in {1, 4}.
  - MET iff equal at every tick for every cell.
- **E2 (inactive never fires):** fired is a subset of active after every tick, every E1 cell.
- **E3 (inactive never receives):** `acc[p][~active] == 0` after every deliver, every E1 cell.
- **E4 (prune keeps the record, restart exact):** after E1's schedule on a throwaway Ledger,
  `rebuild_joined_pool(born, ...)` returns a pool whose `fingerprint()` equals the live slot pool's, and whose
  next 20 ticks are byte-equal. The ledger still holds every join row and the silence row.
- **E5 (tick cost):** r = median(T_slot x k*) / median(T_exact x k*), at equal active set (N = 260 after the
  joins), h in {0, 52, N}.
  - Bound: **r <= 1.05**. Basis: P5b criterion 1's materiality ("moves the tick by >= 5%", POLICIES P5b).
  - k* and the noise bar come from P5ROUTE PREREG-v1b sections 2-3, by reference and unchanged:
    - sigma1 from K0 = 30 A/A timings on 5 dev seeds 9041-9045;
    - sd_k = sqrt(2) x 1.2533 x sigma1 / sqrt(k);
    - k* = the smallest k >= 3 with 2.576 x sd_k <= 0.025;
    - K_MAX = 25, and k* > K_MAX -> INCONCLUSIVE-BY-INSTRUMENT, no credit.
  - The floorcheck (A/A within the bar on all 5 seeds) runs before any E5 ratio.
  - r > 1.05 + B_nc is a measured HARM: the slot path is reverted (P8 amendment item 4: harm = no re-test).
- **E6 (join cost, the engine's own seam):** wall time of `join_fed_unit` per join, slot (h = 52) vs
  incumbent (h = 0 branch), at N in {256, 512, 1024}, k* rounds as E5.
  - One-sided: slot <= incumbent + B_nc at every N, else HARM -> revert.
  - The speedup is reported descriptively and credited only at the N measured.
  - **Disclosed:** `draw_join`'s A4 retarget coin walks every existing entry (recurrent_pool.py:756-759). Per
    the join RULING that draw stays O(N k), so no asymptotic claim is made for a join.

**Reachable REDs. Each is constructed in the test and must FIRE first:**
- **R1 (planted divergent slot, edges):** after the 2nd join, add +1 LSB to one q of the joined unit's merged
  bundle. E1's edge equality must red.
- **R1b (planted divergent slot, trains):** activate a free slot behind the API (set its bit and its member entry
  without a join row), with ext drive on it. E1's train equality must red.
- **R2 (inactive fires):** append a free slot to `_members[p]` with the bit left False, and drive it over
  threshold. E2 must red.
- **R3 (inactive receives):** plant one edge with post = a free slot (via merge, bypassing the join). E3 must red.
  Second variant: silence a unit with the bundle filter skipped. E3 must red.
- **R4 (dropped lake row):** drop the silence row from the ledger before the rebuild. E4's fingerprint must
  DIFFER. This is the lake-tracking control in the `lake_rebuild_gate` pattern (lake_rebuild_gate.py:12-15).
- **R5 (oracle not vacuous):** `_oracle_rebuild` must distinguish a 1-join pool from its unjoined twin (pattern:
  test_recurrent_pool.py:1528).
- **R6 (thread invariance):** T = 1 vs T = 4 on a slot pool with a tombstone must be byte-equal. A planted
  float32 order arm is not needed: determinism_gate already carries that red (POLICIES Cross-cutting).

**Attribution (per item):** E1 is run with each gating site neutered alone. Each neuter must red a NAMED
endpoint, or that site is dead code and is deleted:
- member-list filter off -> E2;
- bundle filter off -> E3;
- by_pre drop off -> R1b-shaped train divergence after a silence.

**A red that does not fire -> the row is DELETED, not weakened (F11; P8 item 1).** The red's absence means the
equality is vacuous. NULL scale (P8 amendment): units acted on = 4 grown + 1 pruned on N0 = 256, 40 ticks,
deterministic (seeds are coverage, not power). E5/E6 null -> NULL-RECORD with mde from sigma1. The scaling axis
for a re-test is N (capacity mechanism).

## 5. P3 runtime-use check (D-351 method)
- **Setup:** a throwaway NORD_HOME (`assert_not_live_home` pattern, lanes\tickets\SHOWCASE-EXP\brain\brain_run.py),
  never the live lake. A `sys.setprofile` counter keyed on (file, function) counts calls into
  reservoir/kernel_tick.py, reservoir/kernel_state.py and growth/feed_readout.py.
- **Known positive FIRST:** in Run A, calls into reservoir/criticality_regulator.py must be > 0. D-351 counted
  them on 800 ticks / 33 nights, so the detector fires on the live brain.
- **Run A (live brain):** `make_brain()` on the throwaway home, 800 ticks + 33 nights (D-351's run).
  - **PRE-REGISTERED EXPECTATION: 0 calls** into `activate_slot`, `silence_slot` and `apply_join`.
  - Basis, structural: engine/brain.py and engine/live_brain.py construct no KernelTick (dormancy_gate.py:283,
    quoted there), and the join seam is EXEMPT wire (dormancy_gate.py:131-142).
  - A nonzero count would mean an unknown live caller. The run stops and is reported.
- **Run B (the engine's join seam, the only runtime that reaches the bit today):** `join_fed_unit` x 4 +
  `silence_joined_unit` x 1 + `rebuild_joined_pool`, on a throwaway Ledger.
  - Must count `activate_slot` = 4 + 4 (live + rebuild) and `silence_slot` = 1 + 1.
  - **This is the kernel-file known positive:** it proves the counter reaches kernel_tick.py.
- **Disposition:** D1 does NOT claim "growth at runtime flips bits" on the live brain. Its new methods ride
  feed_readout's existing EXEMPT "wire" row. D1 widens that row's reason text, not its count, so that the row's
  RETIRE CONDITION binds D1's slot methods too: when T117a ticks, Run A is repeated and must count > 0 flips;
  otherwise the seam, D1 included, is DELETED per that row.
- `method_dormancy_gate` cannot see these methods (no learning verb), disclosed in 1.2.

## 6. Tests, gates, run class
**New tests: `tests/test_kernel_slots.py`. Written FIRST and red before the src change (they import names that
do not exist yet):**
- `test_slot_pool_trains_byte_equal_to_exact_rebuild[h, T]`: E1.
- `test_inactive_slot_never_fires` / `..._never_receives`: E2 / E3.
- `test_planted_divergent_slot_reds_edges` / `..._reds_trains`: R1 / R1b. Each asserts the comparison FAILS.
- `test_planted_member_leak_reds_e2` / `test_planted_free_slot_edge_reds_e3` / `test_skipped_bundle_filter_reds_e3`:
  R2 / R3.
- `test_merge_equals_full_compile_fingerprint`: T3. The merged table's canonical edges and params fingerprint
  equal compile_bundles over the full list, over 20 joins at h = 52.
- `test_free_slot_starts_at_rest_and_tick_index_continues`: T4.
- `test_silence_keeps_lake_rows_and_restart_is_exact` + `test_dropped_silence_row_changes_rebuild`: E4 / R4.
- `test_oracle_distinguishes_joined_from_unjoined`: R5.
- `test_slot_trains_equal_across_threads_with_tombstone`: R6.
- `test_exhaustion_reprovisions_bytewise` (N == C at h = 0..1) and `test_long_delay_grown_edge_refused`: 1.5.
- `test_float_twin_still_steps_after_join`: T7, `_FloatTwin`.
- `test_v1_frame_reads_all_active` + the refusal of a v2 frame with a missing `active`: kernel_state migration.

**Existing suites, re-run unchanged (no test edited to pass):** tests/test_kernel_tick.py, test_kernel_state.py,
test_recurrent_pool.py, test_feed_readout.py, test_grown_code.py, test_h01_ingest.py,
test_binlog_resident_replay.py. Exception: test_kernel_state.py:83 asserts `_FRAME == "kernel_state.v1"` and
says "update me". That premise change is the one disclosed test edit, made in the same commit as the frame bump.

**Per-commit gate.** Python is `D:\AI-project\spiking-neural-data-lake\.venv-lake\Scripts\python.exe`, with
PYTHONPATH=<worktree>\src and CUDA_VISIBLE_DEVICES= set. Each rc is reported verbatim.
- ruff on touched files;
- `pytest --no-cov -p no:cacheprovider tests/test_kernel_slots.py tests/test_kernel_tick.py tests/test_kernel_state.py tests/test_recurrent_pool.py tests/test_feed_readout.py tests/test_grown_code.py`;
- `python -m snn_data_lake.gates.dormancy_gate` (bare: it has no --assert, ci.yml:403);
- `python -m snn_data_lake.gates.method_dormancy_gate` (bare);
- `python -m snn_data_lake.gates.import_manifest`;
- `python -m snn_data_lake.gates.replication_guard`;
- `python -m snn_data_lake.gates.determinism_gate --assert`;
- `python -m snn_data_lake.gates.replay_gate --assert`;
- `python -m snn_data_lake.gates.lake_rebuild_gate`;
- `python -m snn_data_lake.gates.p5b_gate --assert`;
- `python -m snn_data_lake.gates.null_scale_gate --assert`;
- `python -m snn_data_lake.gates.eprop_transport_gate`;
- `python -m snn_data_lake.gates.gradient_claim_gate --assert`;
- `python tools/p6_gate.py --assert`;
- `python tools/red_reachability.py --assert`;
- `python tools/p4c_ratchet.py --assert`;
- `python tools/dependency_ledger.py --assert`;
- `python run_selfchecks.py` (kernel_state/kernel_tick self-checks: kernel_state.py:158-225 must gain the v2
  field and still pass its own reds).

**Run class: LIGHT.**
- E1-E4 + reds are unit tests, est. < 1 min.
- E5/E6 are one process per batch, est. 2-3 min.
- The P3 runs A/B are one process each, est. 3 min (D-351's run).
- Each < 4 GB RSS, measured. Any run over the bound goes to the integrator's queue.
- CPU only; throwaway home only; never the live lake.
- HEAVY-RUN.lock / GATE-LIVE.txt are checked in a separate call before every python call (D-20b).
- Board LIGHTRUN start/end posts by builder-1.

## 7. Pre-mortem
- **The member-list gate is right, but bundle editing on silence is wrong:** a stale post left in a bundle
  silently charges a tombstone. R3's second variant and E3 exist for exactly this. Reachable, constructed.
- **Merge order differs from compile order inside a bundle.** Trains are order-invariant (integer sums), so E1
  would pass while the fingerprint drifts. T3 compares canonical edges and the params fingerprint, never bundle
  byte order. A journaled `params` (feed_readout.py:149) that mismatches on restart is caught by the existing
  refusal (recurrent_pool.py:821-823).
- **The frame bump breaks a pinned value.** `fingerprint()` hashes `state.arrays` (recurrent_pool.py:853), and
  a new field changes every such crc. Grep found one JSON with pinned fingerprint/params-shaped values
  (specs/022-unified-brain-arc/evidence/g3-t0-baseline.json). If any pinned value moves, that is a disclosed
  frame-bump consequence, re-pinned under review, never silently.
- **E5 noise makes k* > K_MAX** (v1b saw 2-22% single-sample noise) -> INCONCLUSIVE-BY-INSTRUMENT, and no cost
  claim is made.
- **D-353 / P3:** the live brain never reaches the bit before T117a. The row could be judged benchmark-only, and
  then it waits (Q1).
- **D11 lands a FIELDS change first:** D1 then folds its field into one v2 frame (Q4), and the rebase re-runs the
  full gate.

## 8. Open questions for the reviewer
- **Q1 (D-353 + P3):** with the live brain not reaching the join seam until T117a, should D1 land now under
  feed_readout's EXEMPT wire row (section 5 disposition)? Or wait and ride in the same arc as T117a?
- **Q2:** may a BORN reservoir unit be silenced? D1 refuses it: born units are the drawn network, and pruning
  them changes the g1 candidate (R-b rows). Sleep prune of fed units only. Owner/reviewer call.
- **Q3:** frame migration. Read v1 frames as all-active (proposed), or refuse v1 outright? `KernelState.save` has
  zero src callers; only replay snapshots (replay_gate.py:76) and h01_ingest blobs carry frames. The live lake
  was not read, so I cannot prove no v1 frame is persisted there.
- **Q4:** if D11 adds a field, should D1 and D11 share ONE v2 frame bump (proposed) or bump twice?
- **Q5:** the tree check above ran on the worktree (= int3 2f5a9c22) with grep. The P2 "tree check on main + every
  unlanded branch" (feedback 1029) is owed with `git.exe grep` on origin/main and every unlanded kernel-group
  branch. Should builder-1 or the integrator run it before the GO?
- **Q6:** the reprovision on exhaustion (1.5) reuses the one builder. Does the enforcer count that as one
  mechanism (proposed: birth, restart and exhaustion share `_provision`), or as the retired rebuild surviving?
- **Q7:** `silence_joined_unit` has no live emitter until a sleep-prune row binds it. Is the "silence" op's
  existing zero-emitter state (grown_code.py:203-204, 0 callers) a P3 debt D1 must not deepen? If so, D1 ships
  grow-only and the prune half waits for its consumer: rung 1, a disclosed downgrade, not a weakened criterion.

## A1. Amendment 2026-11-06 (orchestrator ruling D-354; BEFORE any D1 data)
**Status: PENDING D11's interface.** Written against the relayed contract: `KernelState.observer(state, fired)`
per tick, a callable-or-None read at the `KernelTick.tick` tail (kernel_tick.py:306-307). D11 merges the existing
`ReservoirPool.observer` into it. When D11's amendment lands, this section is re-pinned to its exact signature by
a further amendment, before the freeze. D1 is D11's FIRST consumer. The two are promoted together, back to back,
D11 first (the stack order in 1.7 is unchanged).

- **A1.1 (the trace comes through the hook, and only through it).** E1, E4 and R6 read their tick trace ONLY via
  `KernelState.observer`.
  - The harness installs one recorder per arm: the slot pool AND `_oracle_rebuild`, so the control is read by the
    same instrument.
  - The recorder appends `(tick_index, fired.tobytes())`. It also appends the active-slot state bytes that
    section 4's comparison needs, taken from `state.arrays`.
  - The return value of `tick()` is no longer the compared trace. The one recording flag is the instrument
    (D11/D-354).
- **A1.2 (REFUSE on an empty record = flag OFF).**
  - `compare_traces(a, b, n_ticks)` RAISES `TraceRefused` before any comparison when:
    - either record is None (no recorder was installed: the flag is OFF);
    - either record has 0 rows;
    - `len(record) != n_ticks`;
    - either record's tick_index sequence is not exactly `range(t0, t0 + n_ticks)` (a gap or a duplicate tick).
  - So two empty traces can never compare equal, and a refusal is never a pass.
  - New red **R7:** run E1 with `state.observer = None` on either arm; `TraceRefused` must be raised. A second
    variant drops one recorded row; it must refuse.
  - The refusal is tested before E1 is trusted: `test_parity_refuses_with_observer_off`,
    `test_parity_refuses_a_missing_tick`.
- **A1.3 (the hook survives every D1 event).**
  - A join and a silence keep the same KernelState, so the observer is untouched. That holds by construction and
    is asserted.
  - A reprovision on exhaustion (1.5) and a restart (`rebuild_joined_pool`) build a new KernelState through
    `_provision`. `_provision` must carry `observer` over.
  - New test `test_observer_survives_reprovision_and_rebuild`. A dropped observer reds through A1.2's row-count
    refusal, so the hook's loss is itself a reachable red.
- **A1.4 (what D1 adds to D11's hook: nothing).** D1 defines no second recording flag and no second observer
  (P2). If D11's interface does not expose `fired` and `state` at the tick tail, D1 holds at the freeze and asks.
  It does not add its own hook.
- **A1.5 (pool observer interplay).** `feed_readout.pool_first_spikes` (feed_readout.py:47-58) swaps
  `pool.observer` per read. D11's merge decides whether that becomes the KernelState hook. Either way, the parity
  harness never runs inside a `pool_first_spikes` call, so the two recorders never chain. If D11 makes them one
  slot, the harness asserts it owns the slot for the run, and refuses otherwise.

## A2. Amendment 2026-11-06 17:16 CT (coordinator relay; D11 PREREG A1.I/A1.R at sha 3FB6D4772FAB; append-only, this PREREG is submitted as #8581)
**A2.1 Re-pin of A1 to D11's fixed interface (D11 PREREG A1.I). This supersedes A1.1 and A1.2 wherever they
differ.**
- **Install.** Before the first tick, each arm gets its own `tr = TickTrace()` on its own KernelState:
  - **Slot arm (a `KernelLsmPool`):** `pool._kt.state.observer = tr`. The pool-level `observer` property is NEVER
    used on that pool in the same run (A1.I: one or the other, never both). The harness asserts the pool-level
    property is None at install.
  - **Oracle arm (`_oracle_rebuild`, a bare KernelState/KernelTick):** `state.observer = tr`. The oracle builds a
    NEW exact-size KernelState at every join (section 4, by design), so it re-installs the SAME `tr` on each new
    state. One record spans the whole run.
- **Record content.** What is recorded is exactly A1.I's rows: `(tick_index, fired.tobytes())`.
  - A1.1's extra "active-slot state bytes in the trace" is WITHDRAWN. The fixed interface records trains only.
  - Section 4's state comparison (active-slot arrays, canonical live edges) stays a SEPARATE per-event and
    end-of-run equality, outside the trace. It is unchanged.
- **Compare.** `TickTrace.compare(tr_slot, tr_oracle, expect_ticks=N)`, with N per check: E1 N = 40; E4 N = 20
  after the restart; R6 N = 40.
  - Outcomes are read as A1.I fixes them. `None` = parity MET. `AssertionError` = a parity FAILURE, naming the
    first differing tick. `TraceRefused` = a REFUSAL, which is never a pass and never a failure verdict.
  - The planted reds R1b and R2 (train divergence) must raise `AssertionError`. R7 must raise `TraceRefused`.
- **Refusal.**
  - D1's own `TraceRefused` definition and its `compare_traces` (A1.2) are RETIRED before they exist. Both are
    imported from D11 (`reservoir/kernel_state.py`), so D1 defines no second refusal class or comparator (P2).
  - A1.2's four refusal conditions are covered by A1.I's three (an empty, a partial or a non-contiguous record).
    The None-record case becomes "no TickTrace installed -> 0 rows -> empty record".
  - `test_parity_refuses_with_observer_off` sets `observer = None` on one arm and asserts `TraceRefused`.
  - `test_parity_refuses_a_missing_tick` uses a record one tick short and asserts `TraceRefused`.
- **Exit.** Every harness and test restores `state.observer = None` on exit in a `finally`, on BOTH arms. For the
  oracle, that is the state live at exit. A new assertion in each test's teardown checks observer is None.
- **Survival (A1.3, kept).** A join and a silence keep the KernelState, so the slot arm's observer is untouched.
  - A reprovision or a restart builds a new state via `_provision`. Two possible cases, each covered by a
    row-count refusal:
    - D11's `_start` re-installs on a rebuilt state (A1.I "Pool-hosted arms"): the slot arm's state-level
      observer survives `_provision` by that re-install;
    - it does not re-install a STATE-level observer: `_provision` carries `state.observer` over.
  - `test_observer_survives_reprovision_and_rebuild` names which path holds, at the freeze.

**A2.2 Pairing (D11 PREREG A1.R).**
- D1 is D11's FIRST consumer. D11 is promoted only together with D1: stacked D11, then D1 immediately, each commit
  with its own per-commit gate, both onto int3 in one promotion step.
- **The pairing evidence D1 supplies:**
  - **R7 (= D11's R6)** fires on D1's OWN E1 check: flag OFF on either arm -> `TraceRefused`;
  - D1's E1 parity passes with the flag ON on both arms.
  - Without both, the pair is not promoted.
- If D1 is deleted on its own null, D11 waits for the next consumer (A1.R). D1's deletion does not delete D11.

**A2.3 Answers recorded (from the coordinator, relayed; not my findings).**
- **Q4 answered:** D11 adds NO frame field. `observer` is a plain attribute, not in `FIELDS`, never in `to_blob`,
  and `from_blob` returns it OFF.
  - So there is no shared v2 bump. D1's `active` field alone takes `kernel_state.v1 -> v2`, with the migration
    disposition in 1.2 (Q3 stays open).
  - D1 must also keep `observer` out of its v2 frame and OFF after `from_blob`. That is a new assertion in
    `test_v1_frame_reads_all_active`.
- **Q5 answered:** the coordinator's `git.exe grep` over all 344 refs found only
  `SpikingGrowthLayer.add_unit_gradmax`. It is already in section 2's table and is distinct (an in-weight init, not
  a kernel slot). No unlanded branch holds a slot or active-bit mechanism. The P2 tree check is closed.
- Q1, Q2, Q3, Q6 and Q7 remain open for g5-reviewer.

## A3. Amendment 2026-11-06 17:26 CT (g5-reviewer-3 CHALLENGE, board #8604, on sha 2e095923a2d7; append-only; BEFORE any D1 data; trace contract per D11 PREREG A3 at sha 06EF6952D1DF)
Every line cited below was re-read at worktree HEAD 2f5a9c22 (clean), or at the named commit in the SNDL repo.
Read-only git only. Where this section says "supersedes", the earlier text is void for that point.

### A3.0 STEP 1: why T068's mask branch was deleted, and whether D1 is a re-proposal
- **Sources:**
  - `git log -S "resident"` over the kernel file finds three commits: 53e4bc3f (T066 add), 1b0bc1c1 (T066 fix) and
    **5b3fa469** (the delete: "refactor(022): delete KernelTick's residency-mask branch and replay_gate's paged
    refusal", 2026-09-09; the file was then at `substrate/kernel_tick.py`);
  - evidence `specs/022-unified-brain-arc/evidence/s5-paging-null.md` sections 3.4, 3.5, and 3.7 item 4;
  - `replay_gate.py:49-62`.
- **Why: a MEASURED, pre-registered LOSS.** The paging layer met its memory claim (R2: 0.602, t 203.8, both
  instruments). But its pre-registered cost bound was <= 3.0x the twin's tick, and it measured **RAW 35.2x
  (34.3-37.6)**. So R2 was not a WIN and the layer's verdict was LOSS (3.4). The layer was deleted per its
  pre-written disposition 2.6, after the panel (3.5).
- **The mask's own share** (3.7 item 4, the panel's ablation): with page-ins and evictions set to zero, the masked
  kernel's own tick, an all-True mask vs `resident=None` with byte-identical trains, was **2.485 / 3.046 / 3.388x**
  the twin's. "The residency-mask branch consumes the whole 3.0x budget before any page-in". 3.7 item 4 also
  states "The successor does not inherit the mask branch ... a fact about the deleted mechanism, not a constraint
  on a successor."
- **Memory re-proposal guard:** project-snn-refuted-and-negatives.md is 470 lines. 14 lines match refuted/null, so
  the detector fires. It has 0 hits for `pag|mask|T06`, so T068 is not listed there. The evidence file is the
  record.
- **What the deleted branch did EVERY tick** (the removed lines of 5b3fa469):
  - in `_propagate`: a gather `here = resident[m]`, `np.where(here, drive, 0)` on the external drive, a pending
    route for the non-resident members, and `can_fire &= here`. Every member, resident or not, was still
    integrated: "CHANGES WHO FIRES AND WHO IS DRIVEN, NEVER WHO DECAYS";
  - in `_deliver_and_rotate`: for EVERY bundle in the slot, a gather `keep = here[posts]` and TWO `np.add.at`
    (resident into acc, the rest into `pending`). That replaced the one scatter per slot with a per-bundle loop.
- **What D1 does differently, concretely:**

  | | T068 mask branch | D1 slots |
  |---|---|---|
  | `_propagate` per tick | gather + np.where + pending route + extra AND, over ALL members | **zero added ops**: `_members[p]` is precomputed, so free slots are not in it and are never touched |
  | `_deliver_and_rotate` per tick | per-bundle gather + 2 scatters (loses the one-scatter-per-slot path) | **unchanged**, including the one-scatter path (kernel_tick.py:269-279); no edge targets a free slot |
  | when the gating costs | every tick | only at a join (the member array of ONE partition is rebuilt) |
  | non-member units | still decay every tick | free slots are not integrated at all |

  D1's per-tick code path is byte-for-byte the incumbent's. That is the difference, and E5 measures it.
- **E5 is re-anchored to the T068 decomposition.** E5 is exactly 3.7 item 4's ablation arm: two kernels over the
  same active table, state and drive, the slotted one vs the exact-size twin, trains byte-identical, with no join
  inside the timed window. The T068 mask measured 2.485-3.388x on this arm. D1's bound stays r <= 1.05.
- **Disclosure:** the 1.05 is borrowed from P5b criterion 1's 5% materiality. Section 4 measured it at a single
  N = 260; that is widened here to N in {260, 1024, 4096}, which covers 3.7's 4,096-unit scale. The bound is
  credited only at the N measured. Any cell with r > 1.05 + B_nc is a HARM, and the row reverts.
- **Verdict: NOT a re-proposal.** The deleted mechanism's measured cost came from per-tick masking work, and D1
  adds none. D1 also does no paging (no page-in, no pending, no eviction). The row stands.

### A3.1 Scope decision (B6 + B5): GROW-ONLY now; the prune half is deferred to its consumer
- **The prune half is withdrawn from this landing.** That is ladder rung 1 for prune (Q7), a disclosed downgrade,
  not a weakened criterion. Reason: the shared silencing operation `candidate_lifecycle.silence_units`
  (candidate_lifecycle.py:111-135) has no src caller. A grep over src, tests and lanes finds only its definition
  and tests/test_candidate_lifecycle.py. So a pool branch of it would charge 0 at merge (P3), with no owner and no
  expiry.
- **A3.4 and A3.6 are written for the follow-up row that binds sleep prune.** That row owes its own PREREG: owner,
  expiry, `silence\w*` added to PRUNE_VOCAB (sleep_pruner_census.py:51), and an EXEMPT_METHOD row with its test.
- **With prune gone, the active bit cannot vary independently of the slot count:** active == (index < N) always.
  A stored `active` field would be dormancy shape 5, a constant wearing a signal's clothes (POLICIES P3 family
  table). So grow-only ships as **capacity C plus a high-water mark N**. Slots [N, C) are free. KernelTick holds
  `n_active = N`, and `_members[p] = idx[(idx % P == p) & (idx < N)]`.
- **Consequences:**
  - NO FIELDS change and NO `kernel_state.v2` frame. Q3 is moot, and `lake_migrate.py:49` needs no line in this
    landing.
  - Withdrawn here and carried to the prune row: section 1.2's `active` field, section 1.4, the prune variants of
    E2/E3, R3's second variant, R4's silence variant, and Q2.
  - Kept, on free slots: E2 and E3 ("a free slot never fires / never receives"), and R1b, R2 and R3.
- **Survivors after this landing:**
  - `KernelTick.activate_slot(u)` (u must equal n_active, and n_active < C);
  - `KernelTick.resync_members()`;
  - `Synapses.merge`;
  - `apply_join`'s new body;
  - `KernelLsmPool.provision` (A3.3).
  - No `silence_slot`, no `silence_joined_unit`, no Ledger silence row.

### A3.2 B1: the restart proof is a NEW process, and states align by P4d's restart contract
- **The facts:**
  - `fingerprint()` hashes the tick index, the carriers, every state array, the params and the live edges
    (recurrent_pool.py:841-855).
  - `rebuild_joined_pool` re-applies join rows and replays no drive (feed_readout.py:156-177).
  - P4d's restart contract (POLICIES:602-606) persists the reservoir's "seed, learned deltas, transport record and
    fed-in neurons" as lake records and rebuilds the NETWORK. Carriers (v, s, acc, tick_index) are not lake state.
- **Alignment rule (fixed now):** both arms are put at rest by the one builder before the compared window:
  - live arm: the process-1 pool after its joins, then `reset_carriers()`;
  - restart arm: `rebuild_joined_pool(born, w_feed, units, ledger)` in process 2, which ends at rest.
  - Both then get the same drive (`fixture_percepts()`, DIAG_SEED 777) for 20 ticks.
  - There is no persisted state frame and no drive replay: carriers are aligned at rest, as P4d specifies. If the
    enforcer's #8564 bar requires carrier continuity across a kill (a mid-run membrane restored), that is a
    persisted-carrier row, not D1 (Q8).
- **The test** (`test_restart_in_a_new_process_is_trace_exact`):
  1. Process 1 is a subprocess (`python -I`, a throwaway NORD_HOME). It builds the born pool, provisions it, runs
     4 `join_fed_unit` calls on a lake-backed Ledger under that home, then `reset_carriers()`. It installs
     `pool._kt.state.observer = TickTrace()`, runs 20 ticks, and writes `tr.rows`, `fingerprint()` and
     `params_fingerprint()` to a JSON file in the tmp dir.
  2. Process 1 exits with `os._exit(0)`, so no finalizers run (the kill).
  3. Process 2 is a NEW subprocess. It opens the same home and rebuilds from the Ledger rows only: the born pool
     from its seeds, then `rebuild_joined_pool`. It records the same three things the same way.
  4. The parent rebuilds both traces with `TickTrace.from_rows` (D11 A2/A3) and calls
     `TickTrace.compare(a, b, expect_ticks=20)`. It also asserts that both fingerprints are equal.
- **Reds:**
  - R4' (dropped lake row): process 2 runs over a ledger with the 3rd join row removed. Its `params_fingerprint`
    must DIFFER, and `compare` must raise `AssertionError`. This is the lake-tracking control.
  - R4'' (no silent empty rebuild): process 2 run on an empty home must refuse rather than return a born pool as
    if rebuilt. This is asserted: the ledger has no join rows while process 1 journaled 4.

### A3.3 B2: refuse and record at capacity; a real source of h > 0; the per-join rebuild truly retires
- **At N == C, a join is REFUSED, never overwritten or silently reprovisioned.**
  - `apply_join` raises `CapacityRefused`.
  - `join_fed_unit` journals ONE row via `Ledger.record_event` (growth_loop.py:345), then re-raises:
    `{"kind": "join_refused", "reason": "capacity", "unit_id", "n", "capacity"}`.
  - The grower reads that as P4d's "pause at a budget": report UNSOLVED and keep the problem OPEN.
  - Section 1.5's reprovision branch is WITHDRAWN.
- **Source of h > 0: the budget itself, journaled, and applied by the one builder.**
  - New `KernelLsmPool.provision(capacity)` grows C through `_start` at the new C, with a bytewise carry.
  - Its only caller is new `feed_readout.provision_pool(pool, ledger, problem_id)`. It computes
    `C = pool.n + ceil(rec.budget - rec.spend_since_teach)`, where `rec` is the problem's ProblemRecord as the
    Ledger reconstructs it. Those are growth_loop.py:88 `budget` and :91 `spend_since_teach`, re-read at
    2f5a9c22. The reviewer's :90/:93 do not match this ref: there, :90 is `spend_units` and :93 is `evidence`.
  - It journals `{"kind": "provision", "problem_id", "capacity", "budget", "spend_since_teach"}` write-ahead.
  - It REFUSES when the computed C <= pool.capacity, because then no fresh budget exists.
- **Bound on rebuilds:** capacity grows only when a FRESH budget is drawn, at most `k_max = 3` times per problem
  lifetime (growth_loop.py:80). So a pool is rebuilt at most once per budget draw, never per join. Between
  provisions, every join is `activate_slot` plus `Synapses.merge`, with no new KernelState or KernelTick.
- **The retirement claim:** the per-join rebuild is deleted, and no join path constructs a KernelState.
  - New test `test_no_join_constructs_a_kernel_state` counts `KernelState.__init__` calls across 20 joins between
    provisions and requires 0.
  - Its red: the deleted block reinstated must count 20.
- **Restart:** `rebuild_joined_pool` applies `provision` rows and `join` rows in lake order. Capacity is not
  observable, because `fingerprint` hashes the N-prefix only (1.6).
- **Honest P3 statement:** `provision_pool` has no live caller today, for the same reason the join seam has none.
  It rides the same feed_readout EXEMPT "wire" row, owner T117a, with the retire condition widened in text
  (section 5).
- **Supersedes 1.1:** the default `headroom` keyword is REMOVED. A born pool has C = N, and growth needs a
  journaled provision first.

### A3.4 B3: join after silence
- This case is **moot in the grow-only landing**: no unit can be silenced (A3.1).
- **For the prune row (binding on it, recorded here so it is not lost):**
  - `draw_join` sign-matches over every row including a tombstone's (recurrent_pool.py:754-757), and may draw a
    tombstone as a pre (:750-753). The join RULING's stream must not change, so `draw_join` stays as is.
  - The rule: every compile or merge EXCLUDES each edge whose post is inactive, and drops the `by_pre` entries of
    inactive pres. The pool's `pre`/`w` record keeps the entries, so params stay the journaled ones.
  - The oracle's neuter (q = 0 into and out of the tombstone, thr = +inf) is re-applied after EVERY oracle
    recompile.
  - A hand-built join record must force both cases: `retargeted` holding a cell in the tombstone's row with a
    sign-matched weight, and `pre_row` naming the tombstone. It is asserted against E1 and E3.

### A3.5 B4: restore and deepcopy re-derive the members
- **The fact:** `replay_gate.restore` copies arrays, tick_index, acc and rings, and never touches `kt._members`
  (replay_gate.py:150-162). `__deepcopy__` runs `_start` and then `restore` (recurrent_pool.py:891-909).
  replay_gate.py:49-62 already records T068's lesson: "A successor paging row owes a snapshot format that carries
  residency ... with SNAPSHOT_VERSION bumped".
- **Fix (touch points):**
  - `capture` (replay_gate.py:66-~100) adds `n_active` to the snapshot's `params`, and SNAPSHOT_VERSION goes from
    1 to 2 (replay_gate.py:42).
  - `restore` (:130-162) refuses a v1 snapshot onto a kernel with C > N (residency unknown, the T068 lesson).
    Otherwise it sets `kt.n_active` and calls `kt.resync_members()`, the same function `activate_slot` uses.
  - A v1 snapshot onto C == N restores as today, with n_active = n_units.
- **The deepcopy test under D11's A3 contract.** D11's `__deepcopy__` REFUSES while a state-level recorder is
  installed. So D1 does BOTH, as two tests:
  - `test_deepcopy_after_joins_is_trace_exact` copies with the recorder REMOVED. It sets
    `pool._kt.state.observer = None`, then `copy.deepcopy(pool)` after 3 joins at C > N, then installs a fresh
    `TickTrace` on each pool's state (rule W, A3.7). The next 20 ticks of the copy and the original are equal
    through `compare(expect_ticks=20)`. Its red: `restore` with the `resync_members` call removed must make the
    copy's trace diverge (AssertionError), since the copy's members would be the born set.
  - `test_deepcopy_refuses_with_state_recorder` calls `deepcopy` with the recorder installed and expects D11's
    ValueError. This consumes D11's refusal as specified and does not work around it.
  - The prune row extends the first test to "copy after a join and a silence".

### A3.6 B5 for the prune row (recorded, binding on it)
- **(a) MERGE into `candidate_lifecycle.silence_units`** (orchestrator binding, P2). It gains a third duck-typed
  consumer, a pool, and returns a silenced COPY as its contract requires (:112-117). The copy is made with the
  recorder removed, per A3.5. There is no second silencer.
  - I correct section 2's claim: `.silenced()` has 3 hits (candidate_lifecycle.py:135, grown_code.py:204, and
    the self-check at grown_code.py:610). "0 emitters" was false. The true, narrower statement is that
    `silence_units` has no src caller.
- **(b) T068:** see A3.0.
- **(c) Row kinds:** the pool's Ledger row would be kind `"pool_silence"`, a Ledger event row with its own shape.
  grown_code's `"silence"` is a unit-row OP on a segment (grown_code.py:203-204). They are NOT the same journal
  row kind. Section 1.4's "the op name is REUSED" is withdrawn.

### A3.7 Trace use (SETTLED by D11 PREREG A3, sha 06EF6952D1DF; supersedes A1.3 and A2.1's "Survival" item and every "pending D11" marker)
- **Numbering:** `TickTrace` numbers its OWN calls 0, 1, 2, ... and does not read `tick_index` (D11 A3 B1). A
  multi-percept or reset run is therefore one contiguous record. `compare`'s refusals apply to those ordinals:
  empty, `len != expect_ticks`, and ordinals not `0..len-1`.
- **Install point:**
  - Slot arm: `pool._kt.state.observer = tr`. This is safe because D11's `_start` carries a STATE-installed
    recorder across `reset_carriers` and `apply_join`, and so also across D1's `provision`, which goes through
    `_start`. One record therefore spans a whole join run.
  - The slot arm never also sets the pool-level `observer`: D11 refuses mixing (setter ValueError).
  - The harness must not call `feed_readout.pool_first_spikes` while recording, because its `pool.observer =
    collect` (:54) now refuses. E1, E4 and E6 drive through `step`/`percept_drive` only.
- **Oracle arm:** `_oracle_rebuild` builds a bare KernelState at each join by design. It re-installs the SAME `tr`
  on each new state. Because the ordinal is the trace's own, there is no `tick_index` carry obligation on the
  oracle.
- **Rule W, kept as a cost-free guard:** each compared window starts with a fresh `TickTrace` installed after the
  arm's last `__deepcopy__`, the only rebuild that refuses a recorder. `reset_carriers`, `provision` and joins may
  sit inside a window, because D11 carries the recorder across them.
- **Exit:** `state.observer = None` in a `finally` on both arms (A2.1, unchanged).
- **Pairing:** unchanged (A2.2). R7 (= D11's R6) fires on D1's own E1 check: observer None on either arm raises
  `TraceRefused`.

### A3.8 Non-blocking items, folded
- **budget lines:** they are :88 / :91 at 2f5a9c22 (A3.3).
- **Section 1.3 corrected range** (it kept lines that sit inside the replaced block):
  - KEEP verbatim in function: :786-811 (the refusals) and :817-825 (stage, journaled-params check, dry);
  - REPLACE :812-816 and :826-836;
  - KEEP :837-839.
- **Section 1.6:** the `v` getter/setter (recurrent_pool.py:663-668) are sliced to `[:N]`, so a carrier read never
  shows free slots. T4 covers it.
- **lake_migrate.py:49 0x07:** no frame change in this landing (A3.1). The prune row, which adds `active`, owes
  the `kernel_state.v2` line in the same commit (P4b).
- **Oracle shares the compiler, disclosed:** `_oracle_rebuild` also calls `compile_bundles`, so a compiler defect
  common to both arms is invisible to E1. That class is covered by the existing compile tests and the
  determinism gate's FP64 reference, not by D1.
- **Attribution fix:** "by_pre drop off -> train divergence" is DROPPED (a tombstone never fires, and prune is
  withdrawn). The remaining attribution is kept: member filter off -> E2 (a free slot driven over threshold
  fires).
- **E5:** the borrowed bound and the widened N are as stated in A3.0.

### A3.9 Answers, one per blocker
- **B1:** a new-process restart test. Both arms are aligned at rest by P4d's restart contract, compared via
  `from_rows` + `compare`, with a dropped-row red. Carrier continuity is raised as Q8.
- **B2:** at capacity, refuse plus a `join_refused` row. h > 0 comes from a journaled `provision` row computed
  from the problem's budget. Rebuilds happen at most once per budget draw (k_max = 3). The h = 0 default is
  removed.
- **B3:** moot under grow-only. The prune row's rule is written: exclude inactive posts at every compile,
  re-apply the oracle neuter after every recompile, and force the case with a hand-built record.
- **B4:** the snapshot carries `n_active` (SNAPSHOT_VERSION 2), and restore re-derives the members. The deepcopy
  test copies with the recorder removed, and a second test expects D11's refusal with it installed.
- **B5:** (a) prune merges into `silence_units` in the prune row, and my "0 emitters" claim is corrected;
  (b) A3.0; (c) separate row kinds.
- **B6:** grow-only now; no `active` field ships. Prune is deferred to its consumer row, with owner, expiry,
  PRUNE_VOCAB and EXEMPT_METHOD.
- **New open question Q8:** does #8564's restart bar require carrier continuity across a kill? If so, that is a
  persisted-carrier row outside D1.

## A4. Amendment 2026-11-06 17:30 CT (coordinator relay: a SNAPSHOT_VERSION conflict with D5; append-only; BEFORE any D1 data)
This supersedes A3.5's "SNAPSHOT_VERSION goes from 1 to 2" and its v1-refusal rule. Every line below was re-read at
worktree HEAD 2f5a9c22.

**Facts checked:**
- **`restore` refuses ANY version mismatch, for every kernel.** At replay_gate.py:114-117,
  `if int(z["version"]) != SNAPSHOT_VERSION: raise SnapshotRefused`.
- **`restore` compares a parameter dict by EQUALITY.** It builds `have` from the kernel (replay_gate.py:136-144)
  and requires `have == params` (:145-149). The snapshot's `params` is written by `capture` (:79-88).
- **G9 carriers persist `capture` blobs in the lake.** `PosedActor.state_dict` stores
  `"kernel_hex": capture(pool._kt, {}).hex()` and `"fingerprint": pool.fingerprint()`
  (readout/posed_problem.py:97-135, the capture import at :104). `load_state_dict` restores through `restore`
  (:140).
- The brain carries those dicts as `_g9_carriers` (engine/brain.py:5524-5526).
- So a global bump would REFUSE every lake-persisted G9 carrier and every golden built from one. That violates
  P4b, the lake is part of the brain. D5's PREREG says the same (D5 PREREG :151-153).
- **I could not prove that no persisted snapshot would be refused:** the live lake is never read. So the
  additive route is taken.

**The rule now (the ADDITIVE route; no bump):**
- **`SNAPSHOT_VERSION` stays 1** (replay_gate.py:42).
- **`capture` writes `n_active` as a NEW top-level npz key** `n_active=np.array(int(kt.n_active))`. It does NOT
  go inside the `params` JSON. Putting it there would break the equality at :145 for every old blob, because the
  old `params` lacks the key while `have` would carry it.
- **`restore` reads the key only if present.**
  - `n_active = int(z["n_active"]) if "n_active" in names else n_units`. A missing key means today's semantics:
    every slot active, C == N.
  - Then it sets `kt.n_active` and calls `kt.resync_members()`.
  - It REFUSES (SnapshotRefused) a snapshot whose `n_active` exceeds the kernel's capacity, or is below 1.
  - It REFUSES an old (keyless) snapshot restored onto a kernel whose capacity exceeds its `n_units` snapshot
    param. That case cannot arise from an old blob, because old blobs come from exact-size kernels; it is refused
    rather than guessed.
- **Old carriers restore byte-identically.** A born pool (C == N) captures and restores exactly as today, and
  `fingerprint()` over the N-prefix (1.6) equals today's full-array fingerprint when C == N.
  - So every persisted G9 `"fingerprint"` value stays valid.
  - New test `test_keyless_v1_snapshot_restores_as_today`: a blob built by today's `capture` (no `n_active` key),
    restored onto a C == N pool, gives an equal `fingerprint()` and an equal 20-tick TickTrace.
  - Red: the same blob onto a C > N kernel must REFUSE.
- **B4's test (A3.5) is unchanged in substance.** `test_deepcopy_after_joins_is_trace_exact` runs over the
  additive key. Its red, `resync_members` removed, must still diverge.

**Disclosure, shared rule:**
- `SNAPSHOT_VERSION` and the npz key space are SHARED with D5, which adds its own keys additively with no bump
  (D5 PREREG :151). Both rows must follow ONE rule:
  - new snapshot content is an optional top-level npz key;
  - a missing key means the pre-row semantics;
  - never a version bump and never a new key inside `params`;
  - a key name collision between rows is refused at review.
- D1's key is `n_active`; D1 asks D5 to confirm its key names do not collide. Stack order is D1 before D5
  (section 1.7), so D5 rebases onto D1's `capture`/`restore` and keeps the same rule.
- If a later row truly needs a refusing format change, it owes a carrier migration for the G9 lake records first.
  That is not D1 or D5.
- This also corrects my reading of the T068 note at replay_gate.py:49-62. It says a successor paging row owes a
  snapshot carrying residency "with SNAPSHOT_VERSION bumped". That note predates lake-persisted G9 carriers.
  D1 carries its residency (`n_active`) additively instead, and states why.

## A5. Amendment 2026-11-06 18:20 CT (g5-reviewer-3 re-review, board #8662, on sha 1c93994431aa; append-only; BEFORE any D1 data)
Every cited line was re-read for this amendment: this file at sha 1c93994431aa, the worktree at 2f5a9c22, and D11
PREREG :503-515. Where an item says "SUPERSEDES", the earlier text is void for that point.

### N1. Engine charge of grow-only
**N1: parked per D-367, pending the orchestrator's ruling.** (The ruling is the orchestrator's. Per D-367, D1
either rides with T117a when the join seam goes live, or is re-framed. Nothing below pre-empts that ruling.)

### N2. Body text that contradicted A3.1, superseded line by line
- **:21-22, "Engine part served" (b), "a reservoir unit can be pruned ... A restart rebuilds the pruned pool
  exactly":** SUPERSEDED. It now reads: "(b) New capability: a reservoir unit joins by activating a pre-allocated
  slot, with no kernel rebuild; capacity grows only by a journaled provision per budget draw; a restart rebuilds the
  grown pool exactly from lake rows (A3.2). Prune is NOT in this landing (A3.1)."
- **:317, Run A "0 calls into `activate_slot`, `silence_slot` and `apply_join`":** SUPERSEDED. It now reads "0 calls
  into `activate_slot`, `provision` and `apply_join`." `silence_slot` does not exist in this landing.
- **:321-323, Run B "`join_fed_unit` x 4 + `silence_joined_unit` x 1 + `rebuild_joined_pool` ... `activate_slot` =
  4 + 4 and `silence_slot` = 1 + 1":** SUPERSEDED. It now reads: "`provision_pool` x 1 + `join_fed_unit` x 4 +
  `rebuild_joined_pool`, on a throwaway Ledger. Must count `activate_slot` = 4 + 4 (live + rebuild) and
  `provision` = 1 + 1."
- Every other mention of `silence_slot`, `silence_joined_unit`, a silence row, E4's silence and R4's silence variant
  in sections 1-6 and A1/A2 is likewise superseded by A3.1. Those items belong to the prune row.

### N3. How every existing join caller gets capacity (A3.3 removed `headroom`; a born pool has C = N)
- **Two provisioning entry points, one builder.**
  - **(a) `KernelLsmPool.provision(capacity)` is the unjournaled primitive.** It grows C through `_start`, carrying
    state bytewise, and refuses `capacity <= self.capacity`. Fixtures and instruments call it with an explicit
    capacity: the number of joins the test makes, stated in the test. That is a fixture size, not a behavioural
    constant. A born pool never provisioned has C = N, exactly as today.
  - **(b) `feed_readout.provision_pool(pool, ledger, problem_id)` is the journaled engine entry.** It needs that
    problem's ProblemRecord on the Ledger.
- **Problems share ONE provisioned pool** (P4d: one reservoir). `provision_pool` computes
  `C = pool.n + sum over OPEN problems on the Ledger of ceil(rec.budget - rec.spend_since_teach)`
  (growth_loop.py:87 `open`, :88 `budget`, :91 `spend_since_teach`). It journals the per-problem terms in the
  `provision` row, and REFUSES when the computed C <= pool.capacity. A second problem opening adds its budget at
  its own provision; no problem gets a private pool.
- **`KernelLsmPool.join` (recurrent_pool.py:730-732)** keeps its body (`apply_join(draw_join(...))`). On a full
  pool it raises `CapacityRefused`. It does NOT auto-provision: that would reinstate a rebuild per join on that
  path and falsify `test_no_join_constructs_a_kernel_state`.
- **Test sites** (test_recurrent_pool.py :1396-1522, the `_joined` helper at :1396 and its users;
  test_feed_readout.py :353-464):
  - test_recurrent_pool: the `_joined` helper calls `pool.provision(n)` once before its join loop, which covers its
    users.
  - Direct `pool.join(...)` sites each get a `pool.provision(pool.n + <joins in that test>)` line.
  - test_feed_readout: the sites get a fixture `_provisioned(pool, ledger, k)`. It writes the same problem-open
    and budget rows the Ledger already supports (growth_loop.py:155-182), then calls `provision_pool`.
  - Disclosed as API-change edits: the setup lines change, and **no assertion is edited or removed**. The review
    diff must show only setup additions at those sites.
- **D11's T12 "join" red** (D11 PREREG :506-510) needs a `_start` call on the growth path. After D1, `join` no longer
  calls `_start`; `provision` does. In the SAME D1 commit, T12's join case moves onto provision:
  1. `pool.provision(pool.n + 1)` with a state-level TickTrace installed. The recorder must be the one installed
     on the post-provision state (identity check).
  2. Then `KernelLsmPool.join(sign=+1, join_seed=9001)` and 1 percept: rows == pre-join rows + T_in, and the
     recorder is still the same object, because join builds no new state.
  - The planted variant (`_start` monkeypatched to the section-1 body) must fail the identity check at step 1.
  - D11's other T12 cases (reset, deepcopy, mixing) are untouched.
  - The commit carries D11's test-file edit, with D11's and D1's gates green on that commit (A2.2 pairing). It is
    stated in the commit body and posted to D11's owner before the edit.
- **Grower pause on `CapacityRefused`:** D1 owns and tests the CONTRACT. `test_capacity_refusal_journals_and_leaves_pool_unchanged`
  checks four things:
  - `join_fed_unit` on a full pool raises `CapacityRefused`;
  - exactly one `join_refused` row is journaled;
  - `fingerprint()` and `params_fingerprint()` are equal before and after;
  - the feed `w_feed` is returned unchanged.
  The grower-side behaviour ("pause, report UNSOLVED, keep OPEN") lives in GrowthLoop, which calls no join today
  (T117a). That test, `test_capacity_refusal_reads_as_unsolved`, is pre-registered here as a binding obligation on
  T117a's landing. D1 does not claim it.

### N4. B4: the red re-derived so it can fire
- **`_start` derives membership from the pool.** It builds the KernelState at `self.capacity`, sets
  `kt.n_active = self.n`, and calls `kt.resync_members()`. So `reset_carriers` keeps joined units (B1's live arm),
  and `dup._start()` inside `__deepcopy__` already builds the right members from `dup.n` (it rides `__dict__`).
  Removing `resync_members` from `restore` therefore cannot make a deepcopy diverge, and A3.5's red is
  SUPERSEDED.
- **The new red `test_restore_sets_n_active_from_the_snapshot`** restores onto a kernel with the SAME table and the
  SAME C but a DIFFERENT n_active:
  1. Pool X: provision C = N0 + 4, then 4 joins (n_active = N0 + 4). Capture blob B, which carries
     `n_active = N0 + 4` (A4 additive key).
  2. Target kernel K: a fresh `_start` of the same pool X (same table, same C), then `K.n_active` forced to N0 and
     `resync_members()`. This is the planted stale residency. The params check (replay_gate.py:136-149) passes,
     because `n_units` = C on both.
  3. `restore(B, K)` with `restore` intact gives K's next 20-tick TickTrace equal to X's under `compare`.
  4. With the `n_active`/`resync_members` lines removed from `restore`, the 4 joined units are not members of K.
     Their drive is never integrated, and compare must raise AssertionError.
  - **Firing precondition, checked before the red is trusted:** at least one of the 4 joined units fires in X's
    20-tick window. If none does, the drive is raised by the fixture's own gain (asserted, not tuned after the
    fact), or the red is recorded as unreachable and the row follows F11.
- `test_deepcopy_after_joins_is_trace_exact` stays as a positive check with no red claim, plus its D11-refusal
  sibling (A3.5).

### N5. R4' re-derived so it can fire
- **Dropping the 3rd of 4 join rows makes the 4th row's `n` mismatch.** `apply_join` refuses at
  recurrent_pool.py:785-786 (the reviewer's :786-787 is one line off at 2f5a9c22), before any params or compare
  step runs. So A3.2's R4' is SUPERSEDED by two pre-registered reds:
  - **R4'a, the refusal IS the red (D-239):** process 2 over a ledger with the 3rd join row removed must raise
    `ValueError("REFUSED: the join row makes unit ...")` from `rebuild_joined_pool`. Asserted by exception type
    and message prefix.
  - **R4'b, drop the LAST row:** process 2 over a ledger with the 4th join row removed rebuilds 3 joins. Its
    `params_fingerprint()` and `fingerprint()` must DIFFER from process 1's.
- Those two fingerprints are the red, because they differ by construction (the edge table differs). The 20-tick
  compare is reported but is NOT the red: unit 4 may stay silent for 20 ticks.

### Non-blocking items, folded
- **A4's clause "REFUSES an old (keyless) snapshot restored onto a kernel whose capacity exceeds its `n_units`
  snapshot param"** (:784-786): DELETED. It is unreachable, because replay_gate.py:136-149 already refuses
  `n_units` C vs N by parameter equality. A4's test red "the same blob onto a C > N kernel must REFUSE" stays,
  credited to that existing check.
- **R4''** (A3.2): relabelled as a HARNESS GUARD, not a red. It checks the fixture (process 1 journaled rows the
  restart can see) and proves no code defect.
- **Shared pool:** see N3.
- **Grower pause test:** see N3. It is D1's contract test, plus T117a's binding obligation.

## A6. Amendment 2026-11-06 19:55 CT (answers kernel-enforcer g5-reviewer CHALLENGE #8778 B1-B4 + notes a-c on sha ad510d757daa; append-only, before any D1 data)
Every cited line was re-read for this amendment: this file at ad510d757daa; the worktree at 2f5a9c22
(`replay_gate.py:134-146`, `tests/test_recurrent_pool.py:1390-1396`, `:1534-1548`, `dormancy_gate.py:128-143`);
board #8765 and #8778. Where A6 conflicts with anything above, A6 wins.

### B1. Parking: built, not merged (D-367, reviewer-3 #8765), with an expiry
SUPERSEDES A5 N1 (`:816-817`, "pending the orchestrator's ruling"); it is ruled.
- **Status:** D1 is the slot mechanism of the growth -> reservoir feed. It is BUILT on its branch
  (`claude/b1-d1-slots-1106`) and NOT merged. A parked branch claims nothing (P4c amendment): no engine charge, no
  capability and no retirement is claimed for D1 until it is on int3 under the conditions below.
- **Promotion conditions (#8765, verbatim in substance):**
  1. no promotion onto int3 until the live caller of `provision_pool`'s seam exists (T117a, or its successor) and
     D1's engine charge is pre-registered ON that caller (re-review then);
  2. when D1 rebases onto the D11 -> D4 -> D6 -> D5-PRE -> D5 stack, R1-R7 and D4's derived-group text (D4 A3.1)
     re-run on the rebased head;
  3. code AGREE per commit, with the test-site diff checked by B4(a)'s counter.
- **Expiry and delete rule:** the park is reviewed when T117a ticks (`dormancy_gate.py:131-142`, owner T117a) or at
  **2026-12-06**, whichever comes first.
  - If T117a ticks with a live caller: the conditions above run.
  - If T117a ticks WITHOUT `provision_pool` as its join path, or the date passes with no live caller and no dated
    extension amendment approved by the orchestrator: the D1 branch is DELETED. This PREREG and its board record
    stay as the record of a parked, unmerged row.

### B2. Stack and pairing text restated for D1 after D6
SUPERSEDES, point by point:
- **Section 1.7 (`:155`):** the kernel chain is D11 -> D4 -> D6 -> D5-PRE -> D5 -> P5ROUTE v2 (D-367). D1 is parked
  and rebases onto whatever head carries the live caller, after D5 at the earliest.
- **A2.2 (`:499-504`):** D11 is NOT promoted "only together with D1". D11 pairs with D4 Phase A, and D6 commit 1 is
  its second consumer (D-367, D-376). D1 keeps R7 (flag OFF on either E1 arm -> `TraceRefused`) as a consumer check
  of its own; it is no longer D11's pairing evidence.
- **A4 (`:803-804`):** D5 does NOT rebase onto D1. D1 rebases onto D5's `capture`/`restore`, keeps the shared
  optional-top-level-key rule, and confirms at rebase that `n_active` collides with none of D5's keys.
- **N3 (`:858-866`, D11's T12 join red):** D11's T12 is on int3 before D1. D1's commit moves T12's join case onto
  `provision` as written in N3. This is the ONE assertion-site exception in B4(a), named in the commit body and
  posted to D11's owner before the edit.

### B3. Restart and replay of capacity, corrected
SUPERSEDES `:645-646` ("Capacity is not observable, because fingerprint hashes the N-prefix only"). That holds for
`fingerprint` only. It is FALSE for replay: `restore` compares `n_units: kt.state.n_units` in `params`
(`replay_gate.py:136-145`), and with slots `n_units = C`, so any capacity mismatch after a restart REFUSES.
- **Pre-registered rule:** `rebuild_joined_pool` applies each `provision` row's JOURNALED capacity verbatim. It
  never re-derives C from budgets. It skips `join_refused` rows (a refused join changed nothing).
- **New test `test_capture_at_capacity_restarts_and_restores`:** provision to C > N, join 2 units, run 10 ticks,
  `capture`; in a NEW process (A3.2 harness), `rebuild_joined_pool` from the lake, `restore`, run 10 more ticks; the
  continuation trains must be byte-equal to the uninterrupted run (D11 `TickTrace.compare`).
  - **Red:** with C re-derived from the current budgets (a planted rebuild where one budget row is spent, so C'
    != C), `restore` must raise `SnapshotRefused` naming `n_units`.
  - **Second red:** a lake with one `join_refused` row that the rebuild applies (planted) must fail the
    byte-equality.

### B4. The test-site rule made checkable, and the site list corrected
- **(a) The counter.** `git.exe diff --unified=0 <base> HEAD -- tests/test_recurrent_pool.py tests/test_feed_readout.py`
  piped to a count of lines matching `^-\s*(assert\b|with pytest\.raises)` must print **0** on every D1 commit. An
  edited assertion shows as a removed line, so edits count too. The one exception is D11's T12 file
  (`tests/test_kernel_recflag.py`), which is excluded from the path list and named in the commit body (B2).
  - **Planted red (fired before data):** on a scratch commit that edits one `assert` line in
    `tests/test_recurrent_pool.py`, the counter must print 1. If it prints 0, the counter is broken and is fixed
    first. The counter command and both outputs go in D1's gate log.
- **(b) The helper** is `_join_to` at `tests/test_recurrent_pool.py:1393`, not "`_joined` at :1396". N3's site text
  reads `_join_to` throughout.
- **(c) The refusal order and a distinct capacity message.** At `:1538-1546`, `_born().join(...)` sites assert
  `pytest.raises(ValueError, match="REFUSED")`. A born pool has C = N, so if the capacity check fired FIRST with a
  "REFUSED" message, those tests would pass vacuously. Pinned:
  1. `join`'s argument checks (Dale sign, encoder row shape, lesioned window) run BEFORE the capacity check;
  2. `CapacityRefused(ValueError)`'s message is `"capacity full: n_active == C ... provision first"` and does
     NOT contain the token `REFUSED`, so `match="REFUSED"` can never be satisfied by it;
  3. new test `test_join_argument_refusals_precede_capacity`: on a full pool (C = N), each of the three bad
     arguments raises its own argument refusal, not `CapacityRefused`. On a pool provisioned to C = N + 1, the same
     three still raise. Its red: the capacity check moved first makes the full-pool case raise `CapacityRefused`.
  - The `:1538-1546` sites get NO setup line and no assertion edit: with the order pinned, they keep testing the
    argument refusals they were written for.

### Notes (a)-(c)
- **(a)** `determinism_gate` never builds a slotted kernel. Thread invariance at C > N therefore rests on E1's
  T in {1, 4} arm alone. Disclosed; no claim of determinism_gate coverage is made for slots.
- **(b)** SUPERSEDES R6 `:296` ("on a slot pool with a tombstone") -> "on a slot pool at C > N with 4 active
  joins". SUPERSEDES E1 `:255` ("1 silence at tick 20"): removed, since A3.1 withdrew silence/prune. E1's schedule
  is 3 joins at ticks 5, 9, 10 and 1 join at tick 25.
- **(c)** The remaining-budget term is clamped: `max(0, ceil(budget - spend_since_teach))`, so an overspent problem
  contributes 0 slots, never negative.

### A6.1 (20:34 CST by the system clock; factual time correction, no design change)
A6's header "19:55 CT" is wrong (written without reading the clock). A6 was appended at about 19:51 CST (file mtime
19:51:21; posted #8821 at 19:51:36). The content is unchanged.
