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

## r2, 2026-12-05: answers to debate round 1 (reviewers C and D, read at 102d098a)

Round 1 outcome as relayed: both reviewers support C1 (b) (join at first survival, at sleep); losing position kept
on record: (a) join at admission (simplest, matches tasks.md:258's wording, the unit passes through the live
reservoir before its judgment). C confirmed C2 (a), C3 (a), C5, C6; both challenged C4. Nothing is built.

### R0. What does a joined unit inherit? (shared core question)

Checked at PR 23's head: as built, **the id and the Dale sign only**. `draw_join` draws row N fresh from
`join_stream(unit_id, N)`; about k existing entries of matching sign are re-pointed at N and their old sources are
not kept; the unit's feed column is retired (journaled, then dropped). And on the live tick the feed never reaches
`Brain.reservoir`: `Brain._drive_reservoir` (brain.py:2867) calls `percept`, never `percept_fed`; the only
`percept_fed` callers are `feed_readout.pool_first_spikes` and `instruments/g5_readout_cells.py:736`. So under C1 (b)
the unit is judged on the posed feed path and what joins is a new random pool unit with its id. The judged object is
not the saved object. That is not the engine the 2026-12-05 admission ruling describes ("grown = entered the active
network"), so r2 does not defend it.

Options:

- **J1, as built.** The join grows N by one fresh unit per surviving grown unit. Honest name: survival-paced pool
  growth. It carries nothing the unit learned.
- **J2, inheriting join.** Unit N keeps what was judged: its input is the grown unit's own learned drive (its 52-code
  latency drive, B3 / C4 (c)), its output is its feed column turned into recurrent out-edges (A1 in
  G3-FEED-DESIGN-OPTIONS-1204.md), and the join row stores the old source of every entry it re-points, so a leave
  can give them back. Cost: `KernelLsmPool` must carry out-edges beyond the fixed-k per-post table (A1's stated
  need; a recurrent_pool.py change, size M).
- **J3, no join.** Surviving fed units stay feed-only for good; the seam is deleted under its own EXEMPT retire
  clause ("otherwise the seam is DELETED"). This is what G3's fed arm measures today.

**Recommendation: no live join before a deciding A/B, J2 vs J3** (feed-only kept) at matched unit count, on build
or dev seeds only, under its own short pre-registration (answers C's point 5). J1 is not a candidate, because it
judges one object and saves another. If J2 does not beat J3, the seam is deleted (P8: no reachable red, no
criterion; P2: one mechanism survives). Either way the feed has to reach THE reservoir first: today no grown
unit drives `Brain.reservoir` at all. That wiring belongs to the posed-door retirement (steps 6-8 thread, F32).

### R1. Leaving after a join (C point 1, D point 1)

Accepted: (b) does not remove leaving, because P4d keeps every plastic circuit eligible at every sleep. Under J2,
a **leave** is one append-only row whose apply is a reversible overlay (the shape of Luan's G6 ruling of
2026-12-05 08:30Z): row N and N's out-edges are zeroed in the compiled table, and the re-pointed entries get their
stored old sources back. No lake row is deleted. Compacting N (dropping left units from the arrays) is a later scale
row. D's damage point holds for J1 as built (old sources not kept); J2 fixes it by storing them, about k ints per
join.

### R2. Transaction (C point 2)

Accepted. The join runs inside the sleep transaction, applied first on a copy of the pool, and commits only if the
problem's solved predicate and the retention bound on earlier problems (`retention_ok`, the rule T5's
`commit_percept` uses) still hold on that copy. Otherwise no join row is written and the unit stays feed-only.

### R3. Encoder row (C points 3, D point 4)

Accepted that C4 is not independent of C1. Under J2 the unit's input is its own learned drive, so its encoder row
is zero, and the default C4 (a) is withdrawn. D's blocker stands: PR 14's encoder swap and the `transported_encoder`
copy form replace `w_in` wholesale and would overwrite rows at and above 256. Before any build, `replace_encoder`
must either keep the joined rows or refuse a joined pool. That is PR 14's code; the build waits on its owner's
answer.

### R4. Crash order (C point 4)

Accepted: judgment row, then the join row written ahead, then the apply. At boot, a unit with a "kept" judgment and
no join row joins deterministically (the same draw, same seed). Feed columns of units still pending must be durable
across a restart; they live in the posed admission's journaled `w_feed` today, and the posed-door retirement must
keep them.

### R5. Deciding test and same-process re-read (C point 5)

R0's J2-vs-J3 A/B is the join's deciding test. Without it, G9's fresh-process re-solve would be the only red, and r2
does not accept that. Added: after every join, a same-process re-read of the solved problem on the joined pool
(inside R2's transaction copy).

### R6. Restart and scale (C point 6, D points 2-3)

The restart side is owned by the "Build the D3 to D2 part" thread (coordinator split, 08:51Z). Forwarded for it:

- Order: either replay join rows in lake order between replayed posed events, or have each posed event record the
  pool size it read and refuse a mismatch. This note recommends the stamp: it is simpler and fails closed.
- Ledger: the Brain's taught-problem store (`Brain._g9_store`, read by `_g9_birth_records`, brain.py:5773), not the
  percept ledger built at brain.py:813.
- The restore lands together with a live writer, or it is dormant.
- Replay is O(joins) per boot. Owed: a structure checkpoint as a derived cache with a ledger watermark; the ledger
  stays the source.

On this thread's side (D point 3):

- Store a digest of the retired feed column (crc32), not the column. Otherwise the immortal ledger grows with N
  squared. `rebuild_joined_pool`'s check compares the digest instead.
- Joining at sleep allows one table compile per sleep for the whole batch.
- `_drive_reservoir` computes a full-pool fingerprint every wake tick (brain.py:2887). That is an O(N) per-tick cost
  for brain.py's owner, flagged here and not changed.

### Owner level

None new. The change from "on admission" in tasks.md:258 goes through this debate record. The first restart of the
live brain on a join build stays Luan's.

## r3, 2026-12-05: DECIDED (reviewers C and D, two rounds, each argued the other's side)

Reviewer-level decision under Luan's standing debate rule of 2026-12-05 08:39Z (reported to Luan after). Joint text as
relayed by the coordinator at 08:57Z; it supersedes the recommendations above where they differ.

1. **Join point.** A fed unit joins at the first sleep review that keeps it. tasks.md:258 T117a's "on admission"
   gets a dated amendment citing this record.
2. **Leaving exists.** An append-only "leave" row applies a reversible mask. The join row journals the prior source
   of every re-pointed entry (about k values); a leave restores them, following the chain when later joins re-pointed
   the same entry. A red shows that join then leave restores the earlier pool fingerprint. N never shrinks until a
   separate compaction design. No ledger row is ever deleted. No join runs on a real brain before this exists.
3. **Transaction.** The join is applied first on a copy inside the sleep transaction and commits only if the solved
   predicate and the retention bound on earlier problems hold. Inside that transaction only, the readout is read with
   a zero weight for the new unit, by name; elsewhere the G9 re-cut's "refused until rebuilt" stands. At scale the copy
   shares weights and stages structure. The transaction copy is never flushed.
4. **Crash order.** Judgment row, then the join row written ahead, then the apply. Boot replays joins and leaves in
   lake order between posed events (F32 boot order: build, replay joins, restore, then fork).
5. **Encoder row.** The target is the unit's own trained input row (option c), on condition that the 52-to-64 map is
   a declared deterministic law and the row is journaled. If no such law exists at build time, the seed-law row is
   used and this note says plainly that a joined unit inherits only its id and sign.
6. **Build order.** First the missing wire: a persisted feed for `Brain.reservoir`, the live tick using it, with its
   restore. The join is staged behind a named, pre-registered dev-seed contrast (joined vs kept feed-only, plus a
   same-process re-read). If the join shows nothing, it is not built into the live path (P8).
7. **Scale.** A structure checkpoint as a derived cache with a ledger watermark; the join row stores a digest of the
   retired feed column; the per-tick full fingerprint is cached and recomputed only on a join or leave.
8. **Landing.** The live writer and the restart restore land together, so neither is dormant. The D3 thread
   (claude/project-thread-uuvpcs) owns the restore; sequencing goes through the coordinator.

Blockers named: the encoder question with PR 14; copy-form transport (`transported_encoder`) overwriting a joined row.

Losing positions, recorded: (a) join at admission; "a join can never be undone" (D, round 1); encoder option (c)
without the declared-law condition (C, round 1).

First run on the live brain stays Luan's own yes.

## r4, 2026-12-05 09:02Z: confirmations (reviewers C and D, relayed by the coordinator)

- Item 6's clause reads "posed reads using it": the actor-carried feed through `percept_fed` on F32's reset fork of
  THE reservoir. No wake-tick feed is invented. What is still missing is F32 landing and the posed-door pools
  retiring.
- Option (c) via the zero-pad law (`g5_readout_cells.pool_features` pads the 52-code to 64, "fixed, not tuned") is
  available, with three disclosures: the row's scale is matched to the pool's encoder rows by a fixed registered rule,
  never tuned; the unit computed latencies from ranks, and a padded weight row gives a linear drive, so the join carries
  an approximation of what it learned (the joined-vs-feed-only contrast decides whether that is enough); on the wake
  tick the row weights percept dimensions unrelated to the text code.
- Join-row format for PR 34's reader (C and D): a pool tag on every join and leave row; a digest covering the joined
  unit's sign and encoder row (`unit_crc`); leave rows refused by name by any reader that does not apply them; the
  optional "model" key stays reserved for Phase B (PR 33).

## r5, 2026-12-05 09:10Z: reviewer fixes on the leave infrastructure (C and D at 8df6b749, both CONFIRM the design)

Fixed, each with a red that fails on 8df6b749 and passes after:

1. The leave walk raised KeyError on a reachable history (C's and D's cases, a left unit that holds the entry
   through a later unit's DRAWN row, not its own join). The walk now stops at a left unit whose join map has no
   entry for the cell; the entry goes back to that silent unit.
2. A left unit could fire again through `percept_fed`'s external feed (the posed path). `KernelLsmPool.step` now masks
   the external drive of every left unit.
3. `rebuild_joined_pool` skipped untagged rows; an untagged join or leave row is now REFUSED by name.
4. "Restores the earlier pool" is defined by behaviour (N stays larger, so fingerprints cannot match): the born units'
   spike trains equal a never-joined twin's on the same input, and a left unit never fires.

Also folded (Phase B thread, PR 33): `unit_crc(sign, encoder_row, model=None)`. Absent and "lif" hash alike and as
before; another model name enters the digest. PR 31 writes no "model" key; it stays reserved.

Disclosed, not conditions:
- Each leave scans the whole ledger for its join row (a scale cost, like `known_unit`).
- A leave rests the membrane, the in-flight charge and the fired bit, not other kernel state fields (matters for
  Phase B's slow fields).
- A new joiner can still draw a left unit as a source; that entry delivers nothing, because the left unit never fires.
- "Reversible" means recoverable from the ledger: the join row keeps the unit's row and encoder row. No path reverses
  a leave yet.

Restack (coordinator, 09:08Z): the D3 thread moves its restore commits onto this branch's head and adds leave replay
in lake order, pool-tag filtering and reads by schema. The reservoir record field is `structure_watermark` (count of
this pool's join, leave and reservoir_encoder_swap rows applied at flush, in lake order).

## r6, 2026-12-05 09:12Z: option (c) row built; a named gap with P4d's wiring rules

- `feed_readout.inherited_encoder_row(unit, pool)` builds option (c): the unit's 52 input weights zero-padded to 64
  and scaled to the born encoder rows' mean L2 norm (`rescale_rows` to `mean_row_norm` over rows of units that did not
  join; fixed, never tuned). A unit with no input is REFUSED. Fixture red in tests/test_join_leave.py. It is a
  candidate value for the contrast's V-R, not wired into any live path.
  **2026-12-28 (A+B, JOIN-TEST-BRAIN-DESIGN-1228.md r2): the norm rule is deleted.** It changed the unit: 0 of 99 grown units
  fired on the same sentences. The row is now the unit's weights x THR / (threshold x g), exact for one tick from rest.
- **Named gap (reviewer C, read of the G5 Part C draft, relayed 09:11Z): P4d says wiring follows rules (layer target,
  distance, shared partners), but `KernelLsmPool.draw_join` draws a uniform random row with a sign and no layer.** The
  join design as built and decided does not meet that owner decision. The draw is not changed here: changing it needs
  its own debated design. The coordinator reports the gap to Luan.
- **Related, found while recording the gap:** docs/POLICIES.md:51 (P4d, owner decision C, 2026-09-25) says "growth INTO
  the reservoir awaits an owner-ratified target". A join is growth into the reservoir. No repo text found here records
  that ratification. If none exists, a live join also waits on it; the contrast (dev seeds, campaign homes, never the
  live lake) does not.

## r7, 2026-12-05 09:16Z: for the ask to Luan before any live join

Two owner-level items stand between the decided design and a live join. Neither blocks the dev-seed contrast.
1. docs/POLICIES.md:51 (P4d, owner decision C, 2026-09-25): "growth INTO the reservoir awaits an owner-ratified
   target". No ratification was found in the repo.
2. `draw_join` is layer-blind (a uniform random signed row: no layer target, distance or shared partners), against
   P4d's wiring rules.
Also fixed since r6: `_FloatTwin.step` (the R-b3 red's twin) now passes its drive through the same left-unit mask
(`KernelLsmPool._masked`), so a twin of a pool with leaves cannot diverge for that reason (reviewer D).
- dormancy_gate EXEMPT["feed_readout"] now names `leave_joined_unit` (the G3 thread declined the edit because the
  function exists only on this branch).
- Owed when a non-LIF model first exists on a pool (Phase B thread, PR 33): `apply_leave` rests every extra
  KernelState field of the leaving unit, "every state array except thr, sign and model is set to the field's rest
  value". No change now: a LIF pool has none.

## r8, 2026-12-05 09:30Z: CORRECTION to r6/r7 item 1

r6 and r7 said no ratification of "growth INTO the reservoir awaits an owner-ratified target" (POLICIES.md:51) was
found. That was wrong. specs/022-unified-brain-arc/evidence/g3-growth-loop.md, DATED ADDENDUM 2026-10-29 (owner growth
target for the N > 256 arm), records the owner's answer verbatim ("Grow steadily to build new neurons to eventually gain
cognition and consciousness", transcript e49a47ce) and the launcher's binding reading: steady growth, no ceiling on N;
tested N values are measurement points; the pool's determinism red re-runs at every tested N. It annotates the 2.10 arm
"a fed unit becomes a reservoir unit". So item 1 of r7 is not an open owner item. Still owed under that addendum: the N
values the arm measures at, named in a dated line before any seed runs, and the determinism red at each. POLICIES.md:51's
own text was not updated to point at the addendum. Item 2 (the layer-blind draw against P4d's wiring rules) stands.
