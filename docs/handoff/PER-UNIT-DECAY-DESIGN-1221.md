# Per-unit decay as a kernel input (2026-12-21)

**Removed 2027-01-02, with the slow quarter, its only use: not needed beside grown memory units (G5-LEAK-MASK-OWED-1224.md). Main f9fccb6de still holds the code.**

The G5 leak-mix row (PR 25 e6c4f10a, section 22; reviewers A+B) found that a seeded random quarter
of pool units at leak 0.99 let a graded reader recover a cue after 64 filler turns. That was at
fixture level and nothing was adopted. The next row needs per-unit decay as a real kernel input.
This build adds it. It is default off everywhere, and nothing is switched on for the live brain.
Branch `claude/per-unit-decay-1221`, off main b4480db3f.

## What is built

1. **Kernel (N1).** `KernelTick(..., unit_decay=None)`.
   - `None` is today's path: `self.decay` is read live at every tick, as before (a fixture that
     sets it after construction still works).
   - A vector holds one float32 retention per unit, each entry in (0, 1]. It is cut once into a
     slice per (partition, model) group and passed to that group's `integrate`.
   - float32 is chosen so that a uniform vector equals the scalar path bit for bit. numpy
     multiplies a float32 `v` by a Python float in float32.
   - A unit whose model ignores decay (izhikevich, adex, resonate, srm) may not carry an entry
     other than the scalar. Such an entry is refused by model name. Only LIF and ALIF read decay.
2. **Snapshot.** `replay_gate.capture` writes `unit_decay_crc` only when the kernel has a vector,
   so a scalar snapshot gains no member. `restore` refuses a mismatch in either direction.
3. **Pool (N3, N6, N7).** `make_pool`/`make_reservoir(..., slow_units={"frac", "decay"})`.
   - The vector lives on the pool (`pool.unit_decay`, read-only; N5). The kernel is built from it
     at every `_start`, so it survives a posed fork (deepcopy plus `reset_carriers`), a reset and
     a join.
   - It is in `params()` only when masked, the way autapse `self_w` is. A lost vector therefore
     fails the fork's params check, and an unmasked pool keeps its `{pre, w}` dict.
   - `apply_join` stages the n+1 vector on its one path, so the live join and the record replay
     agree.
   - A `neuron_models` pool with slow units is refused: no per-kind slow rule is defined yet. The
     kernel itself allows ALIF.
4. **Rule (A (b)).** `SLOW_RULE = "splitmix64-v1"`: unit u is slow when
   `splitmix64((recording_seed << 32) | u) >> 11` times 2^-53 is below `frac`.
   - It is counter-based, keyed per unit, and uses integer arithmetic only, so it is the same on
     any host and numpy version.
   - It is vectorized: no per-unit Python loop, one O(n) pass cached per pool size.
   - A joined unit gets the rule's answer for its own index.
   - A red pins a table of bits for born units 0-63 and joined units 256-319 of the brain-seed-3
     pool.
5. **Record.** `_reservoir_binding` gains `slow: {rule, frac, decay, born_mask_crc}` only when the
   pool has slow units, so an unmasked record keeps its exact keys.
   - `restore_reservoir(..., slow_units=)` refuses by name when the record and the restore
     disagree on whether there are slow units.
   - A different slow value is refused through the binding (`slow`, `params_crc`).

## Two lenses

**Correctness and determinism.**
- The flag-off path is the same code, reading `self.decay`. The related suites (kernel, phase B,
  reservoir record/restart/join, G5 cells, pool IR, g11 cost; 26 files) fail only where main
  fails (6 recflag golden reds on the base in the cloud).
- The kernel, replay_gate and determinism_gate self-checks pass.
- A mixed vector gives the same train at P = 1, 3 and 4 with LIF+ALIF groups, and differs from
  the scalar run, so the reds have teeth.
- Kill and restart equal a live twin bit for bit: after a join on the record path, between a
  join and the next flush on the journal path, and for a slow joined unit.
- The built vector equals G5's `lh.py` per-step override (`kt.decay` = the same float32 vector)
  on the same pool, mask and drive.

**Scale (millions of units).**
- The rule is one vectorized integer pass.
- The kernel adds one slice per group, cut once at construction. Each tick does the same number
  of elementwise ops as before, with an array operand in place of a scalar.
- The vector costs 4 bytes per unit in memory and in `params()`, and it enters the params crc
  hash once per fingerprint.
- No per-unit Python loop is added anywhere. `_decay_vector` is cached per pool size, because the
  kernel is rebuilt at every reset.

## Choices the reviewers asked to have named

- **Source receipt (A, 12:36Z; reason corrected per reviewer D, 12:48Z).** The posed
  `_source_receipt` already covers `recurrent_pool.py` and `replay_gate.py`, and this build
  changes both. So landing this build ALREADY makes every saved carrier a code crossing: a default
  (strict) boot refuses each saved actor with `G9_CODE_CHANGED`, and only the opt-in boot
  (`posed_code_crossing=True`) keeps them, with an equal probe. The landing note and the first
  restart note on a real home must name this crossing. The receipt does NOT cover
  `kernel_tick.py` or `alif_neuron.py`; this build leaves the receipt unchanged (that gap
  predates the build; see the owed line below).
  - For the kernel file, N2's flag-off reds are the only guard.
  - The crossing itself is covered by a new red in `tests/test_g9_posed_actor.py` (B's N2
    receipt probe). It saves a carrier with the pre-build tree (b4480db3f, `git archive`, in a
    child) and boots this build with `posed_code_crossing=True`. The actor is kept,
    `recurrent_pool` is named as changed, and the probe reads equal.
  - OWED (dated 2026-12-21, reviewers D and C): `kernel_tick.py` is missing from the posed
    `_source_receipt`. On the same host a kernel-only change is still caught whenever it moves a
    bound carrier's behaviour probe (G9_BEHAVIOUR_CHANGED). The blind spot is a kernel-only change
    seen at a boot on ANOTHER host: no receipt file changed, so the carrier takes "host changed"
    with no comparison. Adding the file is its own dated decision (it is itself a crossing for
    every saved carrier); no change here.
  - Standing landing line (reviewer C): the crossing is not this PR's alone. Every landing that
    edits `recurrent_pool.py` or `replay_gate.py` (G11's PRs 126/132/142 edit the pool) does the
    same, so the first live restart after any of them needs the opt-in boot with probe equal.
  - L4: the crossing red needs commit b4480db3f in the clone (CI checks out with fetch-depth 0;
    a shallow cloud clone fails it at `git archive`).
- **Leave rows (reviewer D, 12:48Z).** A leave keeps N, so its staged params carry the pool's
  current `unit_decay` (as a join carries the vector for N + 1). Red:
  `test_a_leave_journals_the_masked_pools_own_params_and_replays_to_them`.
- **The rule is not G5's.** G5's fixture draws `default_rng(3000 + seed).random(n) < 0.25`, a
  sequential stream. That is not keyed per unit, and numpy does not pin its float stream across
  versions. The kernel rule is SLOW_RULE, keyed on the pool's recording seed. G5's row must
  recompute its slow counts from `slow_unit_mask(recording_seed, n, frac)` or read
  `pool.slow_mask`.
- **Joined-unit firing (B).** An encoder row can leave a joined unit silent under the test drive:
  seed 3's first slow joined unit (267) never fires, whatever the join sign or seed. The joined
  red therefore uses brain seed 4, whose slow joined unit 257 fires, and it compares every joined
  unit's firing count between the twins.
- **Dormancy (P3, reviewer C F1, 2026-12-21).** No new module. No src caller passes
  `slow_units` yet: the path is reached by tests only, and `make_reservoir`'s default is None.
  Dated line in `make_reservoir`'s docstring: trigger = the G5 live-pool leak-mix row's
  instrument becomes the first src caller (PR 25 sec 9.7), expiry 2026-12-31. Static red
  `test_no_src_caller_passes_slow_units_while_the_path_is_dormant` pins zero callers (a function
  forwarding its own `slow_units` parameter is not a caller), so the line falls when the first
  caller lands. Tightened 2026-12-22 (C's low): the red reads every pass form (keyword, dict key,
  subscript store, setdefault-style call; module level and lambdas too), each form pinned by
  `test_the_dormancy_red_sees_each_pass_form`. Expiry (D): by 2026-12-31 the G5 leak-mix
  instrument is the first src caller, or the date is renewed with a reason. Live use is a
  separate, later decision.
- **Main 28dfb929 merge (G11 one-pass restart).** `rebuild_joins` checks the first and last
  rows' params; on a masked pool both now carry the vector, as `apply_join` stages it (without
  that, a masked record with joins is refused at restart). The restart red asserts the one-pass
  route was taken.
- **Scale (reviewer C L1-L3).** SLOW_RULE keys `(seed << 32) | unit`, so a pool past 2**32 units
  is refused by name. The mask is cached as a prefix (the rule is prefix-stable): a join hashes
  only its own new index, and a commit reuses the cache (the float32 vector is one O(n) `where`,
  no hash). The pass runs in chunks of `SLOW_CHUNK` = 2**22 units (it peaks near 24 bytes per
  unit), so a billion-unit mask does not hold 24 GB at once.
- **Merge note for G11 (L5).** PRs 132/142 rework the fingerprint path: `params_fingerprint`
  must keep hashing every params key, or a masked pool's vector drops out of the fingerprint.
  `test_the_vector_is_in_params_only_when_masked_both_directions` catches that; keep it in those
  lanes' batteries.

## Reds

`tests/test_per_unit_decay.py` (43), plus one in `tests/test_g9_posed_actor.py`.
