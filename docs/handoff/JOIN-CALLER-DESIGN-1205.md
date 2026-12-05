# Join-fed unit live caller (T117a): design note, options and recommendations

Draft, 2026-12-05, cloud thread "Build the join-fed unit live caller". UNCERTIFIED, NOT TO MERGE. Nothing here is
ruled. It is written for the reviewer A + B debate under Luan's standing delegation of 2026-12-05 08:39Z (research
rounds + debate rounds, then proceed on the outcome). Code cites are to PR 23's head (claude/project-thread-sc86l2,
4a5af21) unless a line says main (f37dd1bf). Nothing in src is edited by this note.

## 0. What exists and what is missing

Built (main since 78e317c6, unchanged on PR 23 except one import):

- `growth/feed_readout.py::join_fed_unit(pool, w_feed, units, unit_id, encoder_row, ledger)`: refuses a unit with no
  birth row (`Ledger.known_unit`), draws the join from `join_stream(unit_id, N)`, dry-applies, journals ONE `"join"` row
  through `Ledger.record_event` (with the retired feed column and the staged params fingerprint), applies it, and
  hands the feed over (the unit's column leaves, every other column gains a zero row for N).
- `rebuild_joined_pool(pool, w_feed, units, ledger)`: replays every `"join"` row in lake order through the same
  `KernelLsmPool.apply_join`, refusing a row that diverges.
- `KernelLsmPool.draw_join / apply_join` (reservoir/recurrent_pool.py:734, :770): no cap on N, Dale-signed joined units,
  A4's sign-matched retarget coin, carriers grown bytewise.
- `w_in(recording_seed, n)` is prefix-stable (recurrent_pool.py:141): row j of an n-row draw is a joined unit's row.

Missing (T117a, specs/022 tasks.md:258; dormancy_gate EXEMPT["feed_readout"] expires on it):

1. No live path calls `join_fed_unit` (tasks.md:258 names GrowthLoop "or the ONE Grower once T111a lands").
2. No restart calls `rebuild_joined_pool` on THE reservoir.

## 1. Facts that shape the caller (checked)

- **F1. The live fed units are not on THE reservoir yet.** The only Brain-bound admission of grown-code units is
  `CanonicalGrowthAdapter.admit` -> `brain._g9_apply_source` (growth_loop.py:1181). Its `w_feed` (256 rows, checked
  against `PD_H` at readout/posed_problem.py:336) drives the posed door's own pool (`OwnedPartDReader`), not
  `Brain.reservoir`. The 2026-12-05 ruling (docs/handoff/RULING-THE-RESERVOIR-1205.md, PR 21) retires that pool; the
  retirement is section 4 item 4 of ENGINE-BATTERY-OWED.md, owned by the steps 6-8 thread.
- **F2. GrowthLoop is about to be folded.** One-grower T6 (docs/handoff/ONE-GROWER-DESIGN-1016.md section 4) folds
  GrowthLoop into the Grower as `TaughtProblem` and deletes GrowthLoop. A call added to `GrowthLoop._grow` today is
  thrown away at T6. T6 is PR 23's thread.
- **F3. A restart today would drop every join silently.** `brain.restore_reservoir` (brain.py:195) builds a fresh
  `make_reservoir(seed)` and compares `params_crc` and `input_crc` to the record. A joined pool's params differ from a
  fresh pool's, so its record is refused as "bound to another [params_crc, input_crc]" and the brain boots on a fresh
  256-unit pool (the refused record is kept, not lost, but the joins stop acting). That is a P4b failure the caller
  must not ship without.
- **F4. Units can leave after admission.** GrowthLoop cannot un-admit (growth_loop.py:640), but G6's sleep mask
  retires taught units after admission (PR 24/26; Luan 2026-12-05 08:30Z: legacy circuits masked as whole units by a
  reversible overlay). A join has no inverse: N grows, the row is immortal.
- **F5. Fixed-N readers of the pool.** `PD_H = 256` (instruments/g5_part_d_cells.py:77, a pre-registered G5 control),
  `G9_POOL256_WIDTH` (growth_loop.py:868), posed_problem.py:336, `grown_feed.declare_ports` (shape from `N`),
  `restore_reservoir`'s `len(fired) == pool.n` against a fresh pool, and PR 17's `riw-brain-shape` switch (pool size as
  a parameter).
- **F6. Cost at scale.** Per join: `draw_join` scans every N x k entry for the retarget coin and `apply_join`
  recompiles the whole table (O(N k)). Growing to N joins costs O(N^2 k); so does a rebuild at boot (one recompile per
  replayed row). `Ledger.known_unit` scans every birth row per call (its own "ponytail" note). At 10^6 units this is
  out of reach.

## 2. Open clauses, options, recommendation

### C1. When does a fed unit join?

- (a) At admission, inside the same call that admits (tasks.md:258 as written).
- (b) At the unit's first survival: the first sleep after admission whose G6 judgment keeps the unit (the join is
  the step that makes it permanent).
- (c) At admission, and G6 masks a joined unit by a reversible overlay on its pool row and its outgoing entries
  (the unit stays in N).

Research: adult-born neurons integrate in stages and many die before functional integration; survival is decided by
activity in a critical window, and only survivors wire into the existing circuit (Jahn and Bergami 2018; PMC3637756,
PMC6672251). Growing ESNs add whole sub-reservoirs only after the candidate is accepted on an error criterion and leave
earlier weights untouched (Qiao et al., growing ESN with multiple subreservoirs, IEEE TNNLS 2017; arXiv 2411.11303).

Recommendation: **(b)**. Permanent structure should follow survival, not birth, because the join can never be undone
(F4, P4b). (a) leaves masked units inside THE reservoir forever. (c) keeps them in N as dead weight, which grows with
every pruned unit and works against the millions-of-units goal. Cost of (b): one sleep of delay before a fed unit
recurs; until then it drives the pool through its feed column, which is the fed arm as G3 already measures it.
This changes tasks.md:258's "on admission"; it needs a dated amendment line on T117a.

### C2. G9's pool-256 width (G3-FEED-DESIGN-OPTIONS-1204.md, round 2)

- (a) A `pool_n` field on the factory / projection, checked against the bound pool.
- (b) Derive the width as 256 + the lake's join-row count.
- (c) Keep 256 until G9 binds a grown pool; refuse a join while a G9 binding is live.

Recommendation: **(a)**, with the value read from the bound pool (`pool.n`) at bind time and journaled in the
factory. (b) couples G9 to a lake count that a partial restart can disagree with; (c) blocks growth during G9, the run
that must show growth matters. `PD_H` stays 256 for G5's frozen control (changing it is G5's own amendment, per the
reservoir ruling).

### C3. Restart order (F3)

- (a) Boot: `make_reservoir(seed)` -> `rebuild_joined_pool` from the Brain-owned ledger's `"join"` rows -> then
  `restore_reservoir`'s binding check against that rebuilt pool -> then the carrier restore and fingerprint check.
- (b) Store the joined structure inside `reservoir_pool.json` itself and skip the ledger replay.

Recommendation: **(a)**. The ledger rows are the immortal record (P4b); the JSON carrier stays the continuation only.
(b) gives the pool a second writer of its structure (P2). `restore_reservoir` gains one argument (the rebuilt pool,
or the ledger); the change sits in brain.py, so it is built where brain.py's other restart work lives (C6).

### C4. Encoder row

- (a) `w_in(recording_seed, N + 1)[N]`, the prefix-stable law already documented at recurrent_pool.py:141.
- (b) A zero row (the unit has no direct percept drive; it is driven through the recurrence only).
- (c) A copy of the unit's own 52-code input row projected to 64.

Recommendation: **(a)**: no new stream, deterministic from the recording seed, the law the code already declares.
Caveat for the debate: if PR 14's CI-IN encoder replaces `Brain.reservoir`'s `w_in`, row N must come from that
encoder's law instead, or the join refuses; this note does not resolve it (PR 14 not read here).

### C5. Scale (F6)

Recommendation, owed before a live caller runs beyond fixture sizes, not before the first build:

- batch rebuild: replay every join row's structure, compile the table once (one recompile per boot, not per row);
- retarget coin per join over the sign-matched entries kept as an index, not a full N x k scan;
- `Ledger.known_unit` over a cached id set.

Each keeps the per-row result bit-identical, so the existing determinism reds still decide.

### C6. Where the code lives (collision split)

- The call at survival (C1 b) belongs in the Grower's taught-problem path after T6 (PR 23's write set: grower.py).
- The restart hook (C3) belongs in brain.py's `_restore_reservoir`.
- Both wait on F1 (the posed-door retirement), because before it no fed unit has a column on THE reservoir.

Recommendation: this thread builds a small module that the Grower and the restart call, so the edits inside PR 23's
and brain.py's files stay one line each:

- `growth/reservoir_join.py::join_survivors(pool, w_feed, units, survivors, ledger, recording_seed)`: joins each
  surviving fed unit in unit_id order with the C4 encoder row; refuses a survivor that already joined.
- `rebuild_brain_reservoir(seed, ledger, w_feed, units)`: C3's boot step.
- red tests first, on fixture seeds only (9000-9099), with no run of any registered family.

The one-line calls are handed to the G3 thread (grower.py) and whichever thread owns brain.py's reservoir restart.

## 3. What this note does not settle

- Whether a G6 judgment that keeps a unit is the survival signal for every taught problem, or only for solved ones.
- PD_H's G5 amendment.
- PR 14's encoder question in C4.

Sources: Jahn and Bergami 2018 (kups.ub.uni-koeln.de/9473); PMC3637756; PMC6672251; Qiao et al. 2017 growing ESN via
arXiv 2411.11303 (related work section); arXiv 2006.02957 (sparsity in reservoirs).
