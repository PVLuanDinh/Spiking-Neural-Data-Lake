# Build record: full-history percept-grower refit (2026-12-11)

Draft, UNCERTIFIED, NOT TO MERGE until the G3 thread merges it (one merge commit, no rebase). Design row r1.1:
`docs/handoff/DELTA-REFIT-NO-FORGET-ROW-1211.md` on PR 25 (ef78a809), confirmed by reviewers A+B for build. Owner ruling,
2026-12-11 02:15 CST, verbatim: "Readout that forgets by design is not acceptable".

Branch `claude/refit-no-forget-1211`, cut from PR 23 `claude/project-thread-sc86l2` f9492207. It does not touch
`claude/land-g3-main-1210`.

## What was built (flag `full_history=False` by default)

- `growth/ng_snn.py`: `bounded_solve_gram(G, H, gamma, signs)`. This is `_bounded_solve`'s objective from statistics:
  Cholesky of G + diag(gamma), then BVLS on L' b = L^-1 h. Unsigned, it is `solve(A, H)`. float64.
- `growth/neurogenesis_engine.py`:
  - `NeurogenesisSelfImprove(full_history=...)` and `archive_reader` (callable(n) -> the first n evicted pairs as
    `(pack_percept(x), category)` from the lake).
  - `_archive_evicted` folds each evicted pair into float64 G, H, u, n under the current units, or marks the archive
    dirty.
  - `_full_history_solve` replaces the refit's beta with the solve over (all evicted pairs + the window's training
    rows). It rebuilds the archive from the lake when the unit set changed, when the archive is dirty, or when an
    archived unit's W/b CRC moved (counted in `arch_stale`; never solved on).
  - `_answer_protect`: units whose removal changes any archived pair's predicted class. It is side-effect free and
    feeds `prune_unearned`'s `protect`.
  - `backfill_archive(n)` covers switch-on.
  - Archive members in `growth_state_bytes` (only with the flag on). A flag-off restore refuses a blob carrying an
    archive.
  - A refit with evicted pairs and no reader is refused (cause `archive_reader`).
- `growth/grower.py` `commit_percept`: with the flag on, a T5 candidate an archived answer needs is committed, not
  pruned. This is the second prune path on this tree (decision 2).

## Reds (`tests/test_full_history_refit.py`, 11 pass)

- R-F1: capped flag-on old classes match the uncapped refit within 0.1. The window refit on the same stream gives
  (0.0, 0.0), so the red is reachable.
- R-EXACT, measured: identical active set; objective relative gap 3.1e-16; beta max abs gap 8.9e-16 with cond(G+Γ) 64.2.
  The float32 stored-beta gap is 2.5e-8, reported separately. Plant (one evicted pair dropped) fails it.
- R-IMMUT: every pre-existing unit's W/b CRC is unchanged after a growth refit. The spot check of one G column
  against the lake re-read holds to rel 1e-12. That is not byte-equal, because the incremental fold and the batch
  matmul sum in different orders, so A's "byte-equal" is met to float order only.
  - Plant (one W entry written): the grower's own guard 2 already refuses the next refit (growth closes, nothing
    solved). The archive's check is hit directly as the second line: stale counted, re-read, G rebuilt.
- R-REREAD: the re-read x is byte-equal to the evicted x for every archived pair (39 of 39).
- R-MONO: old classes (1.0, 1.0) after each of 5 chunks (drop 0 every chunk).
- R-GROW: growth mid-stream with a class first seen after evictions. Evicted-pair H columns for unseen classes are
  exact zeros, and R-EXACT holds after the re-read.
- R-PRUNE: three sleeps. The sleep-3 T5 commit judges the sleep-1 units on rows of classes 2 and 3 only. Flag on: every
  unit an archived answer needs survives, old classes (0.95, 1.0). Flag off: they are pruned, old classes (0.0, 0.0).
- R-SEED: the refit batch-cursor sequence (c2418a74's seed) is equal with the flag on and off.
- R-RESTART: G, H, u, n, ids, CRCs and the eviction count round-trip byte-exact. A flag-off restore refuses the blob.
- R-OFF: flag off writes no archive member and holds the buffer as today. The flag-off code path is unchanged apart
  from naming the popped pair. The G3 thread's byte-identity pins stand in for R-OFF: see the test run below.
- Refusal without a reader.

## Findings

1. **The 35d8a7a3 red fixture on this tree.** That red was measured on main, at eps_tol 0.28, with two classes per
   phase. On PR 23 it is capacity-bound: the signed readout has 3 units for 4 classes, and even the uncapped flag-off
   run loses an old class ((0.0, 1.0)). The reds here use eps_tol 0.05, which grows 4 to 8 units. Over a 3 x 3
   seed grid, flag-on capped matched flag-off uncapped on 8 of 9 cells. On seed 2 / engine seed 5, both lost a class
   with 3 units: capacity, not the window.
2. **On this tree the T5 commit is a forgetting path even without the cap.** It judges pending units on post-birth
   rows only, so units for classes that stopped arriving are pruned (R-PRUNE's flag-off plant). With the flag on, the
   decision-2 hook in `commit_percept` closes it.

## Scale line: FAILED as measured. Per the row (section 3 / 8), the row returns to A and B

These are cloud-box measurements of one refit's archive work: lake decode, LIF rates over every archived pair for the
current units, and the answer check, which re-reads and re-rates.

| L units | archived pairs | decode s | rates s | answer check s |
|---|---|---|---|---|
| 10 | 1,000 | 0.008 | 0.007 | 0.017 |
| 10 | 10,000 | 0.08 | 2.1 | 2.5 |
| 10 | 30,000 | 0.27 | 7.2 | 7.7 |
| 50 | 10,000 | (3.4 decode+rates) | | 5.0 |

Linear extrapolation to 10⁶ archived pairs at L = 10 gives about 500 s per refit that re-reads, against the 60 s line.
The LIF rates over every archived pair dominate. As built, the answer check re-reads a second time and rebuilds all
columns, not only the new units'.

Ways forward for A+B, not chosen:

- (a) Re-rate only new units' columns, and share one re-read between the rebuild and the answer check. This is about
  2x, and the per-unit cost is still linear in lifetime.
- (b) A cheaper sufficient condition for the answer check from statistics: skip a unit whose largest possible score
  change cannot flip any margin.
- (c) Keep per-pair rates of committed units on disk (N x L bytes in the lake; read, never recomputed).
- (d) Accept a schedule bound: the re-read runs in a dedicated sleep stage.

The flag stays off, so nothing live changes.

## Owed (not done here)

- Live wiring: `archive_reader` bound to the journal's `percept` events (slot `x`). The eviction count at boot comes
  from hydration (pairs older than the buffer), then `backfill_archive`. Switch-on follows section 7 of the row: run on
  a lake copy first, R-EXACT against a direct solve, time recorded, verified backup, named in the restart record.
- R2-c7 reds re-run with the flag on (a dev run; heavy).
- Chunked re-read: the archive rebuild holds all evicted x and S in memory at once. That is fine at the test sizes, not
  at 10⁶. It goes with the scale-line answer.
- CI0 scope refusal: this tree has no `task_scope`, so there is nothing to refuse yet. The refusal lands when CI0's
  scoped refit merges.
- `gradient_claim_gate --assert` fails identically before and after this change (MISSING_DECLARATION=1,
  UNDETERMINABLE=7; pre-existing on f9492207).

## Checks run (cloud, the G3 thread's list)

- `python -m snn_data_lake.instruments.memory_diagnostic`: "memory_diagnostic self-check OK".
- `tests/test_memory_diagnostic.py`: all pass except rb6 (`test_rb6_through_replay_reads_both_learners_as_the_design_probes_did`).
  That is the known cloud failure; it also fails on f9492207.
- The 31 test files that name the grower, plus the new reds: 1145 passed, 12 failed. 10 of the 12 fail identically on
  base f9492207, re-run in a clean worktree: rb6, `test_g3_t0_baseline[H0d]`, five in `test_grower.py` (including
  `test_brain_five_arm_matches_t0`), `test_growth_stop_copy_read` balanced 5-class, `test_import_direction`
  allowlist, and `test_ng_snn_decide` prior round trip.
- The other 2, `test_sleep_pruner_census` x2, were caused by this build: the census's prune vocabulary matched the
  hook's first name (`evict*`). Fixed by naming the hook `archive_reader` (it reads, it does not evict). Both pass now.
- ruff check and format: clean. Dormancy gate: OK. `gradient_claim_gate --assert`: the same pre-existing failure as
  base.

## Round 2 (A+B on c3725af3), 2026-12-11

**Hook (A, MEDIUM).** The decision-2 hook in `commit_percept` is now skipped when the retention probe failed. That
prune is the probe's own authority over every solved problem, so the hook does not override it. New reds:

- `test_hook_commits_a_candidate_an_archived_answer_needs`: flag on, the needed candidates are committed.
- `test_hook_is_skipped_when_the_retention_probe_failed`: the probe returns False, 0 kept, and the needed units are
  pruned.
- `test_hook_never_runs_with_the_flag_off`: `_answer_protect` is replaced by a raiser and the flag-off run never calls
  it, so commit_percept's flag-off path is untouched.

The G3 thread reviews these 8 lines before it merges.

**Disclosures.**

- R-IMMUT: the rel 1e-12 on the G spot check is a summation-order effect (incremental per-pair folds vs one batch
  matmul). R-EXACT stays the bar. The W/b immutability check is byte-exact: `zlib.crc32` over the float32 bytes of
  the unit's W row and b entry, compared as integers.
- eps_tol 0.05: chosen after the 3 x 3 exploration grid showed the 35d8a7a3 fixture capacity-bound on this tree at
  0.28 (flag-off uncapped lost a class). It was set before the reds file was written or any of its reds was read,
  and flag-on and flag-off arms use the same value. Owed: a fixture with capacity headroom (more units than classes
  at the tree's default eps_tol 0.28).

**Scale line r1.2 (design row PR 25 cb67be3b), as measured at 10⁶ pairs through the real journal reader (round 3,
idle box): a refit that changes units takes about 88 s: NOT MET. A refit that keeps units takes about 44 s: MET.**
The in-memory table below is kept as the round-2 record only; it used an in-memory reader and is not the line's
reading.

- Correction: the first measurement (about 500 s extrapolated) ran while a 4-worker pytest run held all 4 cores, so
  it was contended and is withdrawn.
- Re-measured on an idle box (no pytest running), L = 10 signed units, 10 classes, 600 window training rows. The
  archive is rebuilt from the lake (dirty) and the answer check shares the same read (`_reread_memo`, one lake read
  per refit, released after the refit).

| archived pairs | rebuild + solve s (read, decode, rates, stats, BVLS) | answer check s | read + decode alone s | rates alone s |
|---|---|---|---|---|
| 10⁴ | 0.36 | 0.01 | 0.08 | 0.01 |
| 10⁵ | 0.96 | 0.06 | 0.73 | 0.04 |
| 3 x 10⁵ | 2.68 | 0.17 | 2.08 | 0.11 |

In-memory reader only (superseded by round 3): linear to 10⁶ this was about 10 s per refit.

- Decode (base64 + struct, in Python) is 78% of the cost. LIF rates are already batched array operations (`_rates`
  runs 4096-row blocks), and are about 4%.
- The reader here is an in-memory list. A real journal scan adds its own read time, which is not measured; that goes
  with the live wiring.
- Remedies not built, because the line is met at (1):
  - "Only new units' columns": exact cross-terms G[old, new] need the old units' archived rates. Without (c) they are
    recomputed, and that costs only about 4%.
  - (c) stored counts: admissible, since `_rates` returns `count / T` from an integer-valued count, so a uint8 count
    reproduces the float32 rate exactly. Not needed.
  - (d) the filling-unit sleep stage: not needed, because the birth re-rate fits inside the per-refit line.
  - (b): rejected, as ruled.
- Memory: the rebuild holds X (10⁶ x 64 float32 = 256 MB) plus the decoded lists at once. A chunked read stays owed.

## Round 3 (2026-12-11): A+B's scale items before switch-on, and G3's LOW

**G3 LOW (3a847ea2).** `retention_probe` judged `kept` before the decision-2 rescue, so the final set was never
probed. `commit_percept` now probes `kept + rescued` again when a rescue happens; a breach refuses the whole rescue
(the probe's authority stands) and counts `engine.rescue_refused`. Reds: rescue refused when the final set
breaches; rescue stands when it passes.

**Item 1, attribution (A).** Same idle box, same round-1 harness (L = 10, decode / rates / answer check timed
apart):

| tree | pairs | decode s | rates s | check s |
|---|---|---|---|---|
| c3725af3 | 10³ / 10⁴ / 3x10⁴ | 0.008 / 0.077 / 0.315 | 0.002 / 0.006 / 0.017 | 0.010 / 0.083 / 0.226 |
| 034d3473 | 10³ / 10⁴ / 3x10⁴ | 0.007 / 0.079 / 0.272 | 0.003 / 0.006 / 0.015 | 0.002 / 0.009 / 0.019 |
| c3725af3, 4 busy torch processes | 3x10⁴ | 1.31 | 24.06 | 25.53 |

The 500 s was CPU oversubscription, not code: torch's intra-op threads in 4 busy processes on 4 cores slow `_rates`
about 1,400x (with `OMP_NUM_THREADS=1` under the same load, 0.074 s). The "LIF hot spot" was that contention; idle,
rates are about 4%, so decode is the hot spot. Round 2's answer check is cheaper only because it shared the memo read
(the check's own read was its cost on c3725af3).

**Item 2, coverage (A).** The 10 s covered: lake read + decode, rates for every unit (not only new ones), float64
statistics, the BVLS solve, and the answer check. Left out, now timed on the real engine (10 prototypes, width 64,
cap 1,000, eps 0.05; flag off vs on):

- Eviction fold per observe: 0.33 ms off vs 0.65 ms on at 2x10⁴ observations; 0.38 vs 0.79 ms at 10⁵ (one
  `_rates` row + an L x L outer product per evicted pair).
- The base grower refit itself, flag-independent: at 10⁵ observations (137 units, 112 added in one refit) it takes
  **417 s flag off** (380 s on). cProfile: 94% is the signed readout's BVLS (`ng_snn._bounded_solve` -> scipy
  `lsq_linear` on the 940-row design, 548 calls from `heldout_prune` and `fit`). This is PR 23's grower, not this
  build; routed to the G3 owner. A Gram-form solve (as `bounded_solve_gram` here) is the obvious lever.
- The commit path's answer check (`commit_percept`) is one archive pass, the same cost as the refit's.

**Item 3, real scale (B).** Built: `_reread_chunks` (65,536 rows per chunk; decode straight to float64 arrays, no
Python float per value; count checked at the end; no memo, so each caller streams its own pass) and
`stream_transition_pairs` + `journal_archive_reader` (two streamed passes over a home's BinLog with `dedup=False`:
pass 1 keeps per-session proof only, pass 2 keeps only the previous percept). Equal to `hydrate_transitions` on 200
fuzzed journals (every refusal kind) and on all 239 hydrate calls of tests/test_r2_p3_percept_transitions.py (spy
run, 0 mismatches; that file's one failure, the restart twin test, fails identically on c3725af3).

Throwaway home, 10⁶ percept events (1.0 GB lake, width 64), engine fitted to 56 units, fresh process, idle box:

| pairs | journal stream alone s | rebuild + solve s | answer check s | peak RSS MiB (fitted process before read: 620) |
|---|---|---|---|---|
| 10⁵ | 3.7 | 4.6 | 4.6 | 752 |
| 10⁶ | 42.6 | 44.4 | 43.5 | 935 |

- The real scan dominates: about 43 s per archive pass at 10⁶, almost all episode unpacking (`binlog.unpack_episode`)
  and the per-event refusal checks, which decode x as Python floats. Decode + rates + statistics are about 2 s.
- **Scale line r1.2 is NOT MET through the real journal for a refit that changes the unit set** (answer check +
  rebuild = two passes, about 88 s against 60 s). A refit that keeps the unit set folds evictions incrementally and
  pays only the answer check (about 44 s): met. The 10 s in round 2 used an in-memory reader.
- Memory: +315 MiB over the fitted process at 10⁶: the duplicate-id set (pass 1 and 2, O(events), the one remaining
  all-history term) and one chunk. Through the shared `_log(path)` (dedup=True) the whole lake is resident (2.3 GB
  peak at 10⁶); the reader avoids it. The brain's own boot pass (strict `load_episodes`) already holds every
  episode; that is the boot's design, not this build's.

**Item 4, cost per sleep (B).** Defaults (`day_period` 200, `refit_every` 20): the consolidation gate opens about 8
times per 200-tick day for about 12.5 ticks each, so about 0.6 refits per sleep run, 5 per day. Every refit with
archived pairs runs the answer check (one pass); a refit that changes units adds the rebuild (a second pass); a T5
commit adds one more. At 10⁶ pairs: 44 to 132 s per refit, about 3.5 to 11 min per day, inside the sleep tick
(which runs under the brain's lock). The base refit (item 2) can exceed that on its own.

**Item 5, next levers (not built).** In order of size at 10⁶: (a) store the percept as raw bytes (a binary slot or a
side record) so the scan skips base64 and the episode's text decode; (b) cache pass 1's per-session proof for
sessions whose proof can no longer change (closed sessions with a later boot), making the reader one pass; (c) run
the answer check only when the refit proposes pruning an inherited unit; (d) fuse the answer check and the rebuild
into one pass when both run.

**Owed, unchanged:** live `archive_reader` wiring (now `journal_archive_reader` exists; wiring at boot with the
home's width, n_units and session), backfill at boot, the R2-c7 dev run, the 0.28 headroom fixture.

## r2 build (2026-12-11): switch-on design, dormant

Design row r2 (PR 25 f37d3aeb section 9), confirmed by A and B with rulings (a) and (b) and folds 1-4 (relayed
11:28Z). Flag off by default; nothing switches on until A and B clear this build.

**What changed.**
- `CountStore` (ruling (b)): a derived sidecar under the home (`count_store_root`).
  - It holds one uint8 count column per filled unit and one uint32 key per pair (crc32 of the stored x text and
    the category).
  - `open` checks the version, T, row count, units and their W/b CRCs, plus every file's length and CRC. On any
    mismatch it returns None and a rebuild stage starts (one full pass); the old files are removed first. A
    mismatched store is never read and never patched.
  - A count past 255, or T past 255, refuses and never clips (fold 1).
- Refits read no journal.
  - Evictions fold into G, H, u and n over the filled units, and append their counts to the store.
  - A pruned unit's row and column are deleted (exact).
  - The answer check runs on every refit, from the store in 65,536-row chunks.
  - The solve covers filled units only; filling rows get 0.
- Births are FILLING (ruling (a)).
  - A filling unit is in no solve, cannot be pruned, and is never judged by the T5 commit.
  - A chunked, resumable sleep stage fills its column. Each chunk holds the lock up to `BIRTH_CHUNK_S` = 1.0 s plus
    one 1,024-pair batch.
  - The stage runs to the eviction frontier, checks every pair's key against the store, and commits atomically.
    Only then does the unit become T5 pending.
  - A stage restarts from pair 0 after a process restart, and when the journal ends short of the frontier.
  - Keys out of line trigger a rebuild.
- Reader (fold 3).
  - No id set: canonical ids make a repeat a `seq_regression` skip.
  - A non-canonical percept id raises `ArchiveReadRefused`, whose text names an older home as the likely cause.
    The refit or stage refuses with that cause and the refusal is recorded. Boot never reads through it, and a
    tick never raises.
  - Refusals are counted by reason (`read.tally`).
  - The proof fold is cached as a left fold over the append-only log, so pass 1 reads only the new suffix.
- Disk guard (owed scale row): a stage that would take the store past `STORE_MAX_FREE_SHARE` = 25% of the free
  disk refuses loudly (`archive_refused`; refits refuse). Nothing is evicted.

**Reds** (tests/test_full_history_refit.py, 32 pass). Each r2 red was run against a planted fault and fired:
- filling skipped: 15 reds fire;
- counts clipped: the saturation red fires;
- key check removed: the alignment red fires;
- a refit that reads the journal: the zero-pass red fires;
- store validation removed: the damaged-store red fires.

What the reds cover:
- zero journal passes on a refit with no new unit;
- byte reproduction, every pair and unit, against the full model's `_rates`;
- saturation;
- a stage killed at every chunk boundary, then restarted, equals the unkilled twin (bit for bit);
- filling then pending: never both, never skipped, never judged;
- a damaged store (CRC, missing, version) is rebuilt, and only the rebuilt store is read; boot is not stopped;
- a store out of line with the journal is rebuilt;
- a non-canonical id is refused, and the text names an older home;
- the failed-write retry pattern is not refused;
- reader memory flat from 2,000 to 20,000 events (tracemalloc, under 256 KiB difference);
- the disk guard.

Reader parity: equal to `hydrate_transitions` on 200 fuzzed journals (canonical ids) and on all 239 hydrate calls
of tests/test_r2_p3_percept_transitions.py (spy run, 0 mismatches). That file's one failure is the pre-existing
restart-twin test.

Grower suite (35 files, -n 4): 775 pass, 8 fail. The 8 fail the same way before this change (H0d, five in
test_grower.py, import_direction allowlist, ng_snn_decide prior round trip).

**Re-measure (9.6).**
- Setup: a 4-worker pytest loop ran throughout with `OMP_NUM_THREADS=1`; the load average was 2 to 4 on 4 cores.
  The measuring process had `torch.set_num_threads(1)`.
- The real journal reader read a throwaway home: 10⁶ percept events, 1.0 GB, width 64. The engine had 56 units.

| | 10⁵ pairs | 10⁶ pairs |
|---|---|---|
| rebuild (one full pass, all 56 units): s, pairs/s | 5.3, 18,779 | 53.3, 18,762 (second run 55.9) |
| rebuild chunk hold: max / p99 s | 1.012 / 1.012 | 1.441 / 1.233 (second run 1.062 / 1.061) |
| refit, unit set unchanged: answer check s + solve s | 0.37 + 0.022 | 1.15 + 0.025 |
| journal passes in that refit | 0 | 0 |
| prune only (2 units): s, passes | 0.001, 0 | 0.003, 0 |
| birth stage, 10 new units over 46 filled: s, pairs/s | 2.6, 38,217 | 28.2, 35,490 |
| birth chunk hold: max / p99 s | 1.018 / 1.018 | 1.029 / 1.028 |
| eviction fold + store append, per pair | 0.43 ms | 0.51 ms |
| store on disk | 6.0 MB | 58.2 MB |
| peak RSS after rebuild (fitted process 613-615 MiB) | 617 MiB | 621 MiB |
| peak RSS after the answer check | 653 MiB | 697 MiB |

Against line 9.5:
1. **Per refit: MET.** About 1.2 s at 10⁶ with the real reader (60 s line), and 0 journal passes with the unit set
   unchanged and with prune only. Per-refit read cost is N x L bytes (fold 4): 56 MB at 10⁶ x 56.
2. **Birth stage:** 35,490 pairs/s at 10⁶ (10 new units), and a rebuild runs at 18,762 pairs/s.
   - Birth chunks held at most 1.029 s, so the bound (1.0 s plus one batch) held.
   - Rebuild chunks: one run held one chunk for 1.441 s under the heavier load, which is **past the bound by about
     0.4 s**. The second run's maximum was 1.062 s. The cause was not isolated: the stage is one thread competing
     with 4 workers, and a hold is wall time.
3. **Peak RSS: the stage is flat** (617 to 621 MiB from 10⁵ to 10⁶, within 32 MiB). The answer check rose 653 to
   697 MiB (+44 MiB), **past the 32 MiB line**. Its chunk is fixed at 65,536 rows, so this is probably allocator
   growth across chunks, but it is not shown. It is owed: a 10⁷ run, or a red on the check's own peak.
4. **Named for the billions row:**
   - the store is N x L bytes: 58 MB here, 1 TB at 10⁹ x 10³;
   - the birth stage and the rebuild are linear in lifetime pairs.

**Restart and backup note (ruling (b)).** After a restart whose store does not validate (CRC, missing, version,
rows, or a backfill), the rebuild runs as a sleep stage, at about 53 to 56 s of chunked work per 10⁶ pairs at 56
units on this box. Growth on full history pauses until it lands (refits refuse with "count_store_rebuild"). Boot
itself is not delayed.

**The lock (9.6), by code reading.**
- The live daemon (`engine/learn_daemon.py`) runs every brain tick on one thread with no lock; that loop is the
  serialisation point.
- On that thread, between ticks, run: cockpit chat (`turns.pump`, one turn per tick), arm commands (`acts.pump`,
  one per tick) and the arm view render. Wake ticks are the same loop.
- So a stage chunk delays each of these by its hold, about 1 s at most.
- Posed problems taught through chat wait the same way. A posed path on another thread was not traced.
- No timed wait was run on a Brain. This is code reading plus the measured holds.
- The larger hazard is the base grower's own refit: 417 s at 137 units, flag-independent. G3 has a Gram-form design
  open for it (PR 23 5e4e9020).

**Owed scale row (A+B, carried, not a switch-on blocker).**
- Met at today's size; not scalable past N x L of about 10 GB (for example, 10⁸ pairs x 100 units). The row
  reopens at 10 GB of store, or at 25% of the home disk's free space, where births already refuse.
- Candidate directions, not measured: sparse zero counts, and per-unit summaries.
- The birth pass, linear in lifetime, is the second named term.
- No claim at the million-to-billion scale until this closes. Compression gets its own row.

**Still owed:** live wiring (`archive_reader` = `journal_archive_reader`, `count_store_root` under the home), backfill
at boot, the R2-c7 dev run, the 0.28 headroom fixture, and the answer check's RSS (above).

## r2 follow-ups (A+B, 2026-12-11 11:54Z): hold, RSS, E-STOP, disk guard, owed tests

### Hold (was 1.44 s): MET after one fix
- Chunks are time-based: `BIRTH_CHUNK_S = 0.8`, checked after every batch (`_STAGE_BATCH` rows)
  and on every reader tick. Every chunk records its hold split into read/decode, LIF, fold, store
  write, commit and GC (`engine.stage_splits`); `batch_max` = reading + processing of one batch.
- Red `test_r2_a_slow_batch_keeps_the_hold_within_budget_plus_one_batch`: a planted 30 ms sleep
  per batch; every hold <= budget + batch_max + commit + 10 ms, and the splits sum to the hold.
  It FAILS with the deadline check removed.
- CAUSE of the old miss, found from the splits: one rebuild chunk spent 1.715 s in `read` with no
  batch. `journal_archive_reader` opened the lake through `home._log(path, dedup=False)`. A
  non-writing instance goes stale on every append, and its construction is a full counting pass
  (O(lake)), which landed inside one chunk. FIX: the reader walks frames read-only through
  `BinLog.replay_located` on the path (same live-home refusal as `_log`, nothing written, binlog.py
  and home.py untouched).
- Busy box (pytest -n 4 load loop, load avg 3.3-5.1, OMP_NUM_THREADS=1), 1e6 pairs, 56 units,
  rebuild then a 10-unit birth. Run 0 is before the fix.

| run | rebuild chunks | rebuild max / p99 / p50 (s) | birth chunks | birth max / p99 / p50 (s) | max batch (s) |
|---|---|---|---|---|---|
| 0 (old reader) | 68 | 1.715 / 1.134 / 0.810 | 37 | 0.834 / 0.831 / 0.816 | 0.067 |
| 1 | 71 | 0.843 / 0.841 / 0.813 | 40 | 0.843 / 0.843 / 0.817 | 0.074 |
| 2 | 68 | 0.854 / 0.842 / 0.815 | 38 | 0.844 / 0.842 / 0.819 | 0.102 |
| 3 | 70 | 0.857 / 0.851 / 0.813 | 37 | 0.845 / 0.840 / 0.814 | 0.067 |
| 4 | 68 | 0.848 / 0.844 / 0.815 | 35 | 0.830 / 0.829 / 0.814 | 0.089 |
| 5 | 67 | 0.844 / 0.841 / 0.815 | 37 | 0.833 / 0.833 / 0.812 | 0.068 |

Every max hold in runs 1-5 is <= 0.857 s, inside 1 s + one batch (worst batch 0.102 s). Rebuild
wall time is unchanged (~55 s). No batch alone approaches the margin, so the batch is not shrunk.

### RSS of the answer check (was +44 MiB): PLATEAU, not a leak
- 20 consecutive answer checks at 1e6 under tracemalloc and VmRSS sampling (run 0 and run 1).
  Run 1 RSS (MiB): 656 656 656 640 631 624 658 627 627 635 637 681 631 631 631 627 635 655 635 635.
  It goes up and down and does not grow per check. Python heap peak per check: 7.2 MiB, every time.
- Memory form, O(chunk): per chunk of R = 65,536 rows and L filled units, uint8 counts R x L,
  float32 spikes R x L, scores R x m classes, plus temporaries of the same shape. The store is never
  held at once. The +44 MiB swing is allocator/torch arena reuse around those buffers.
- So the line is restated (dated line on PR 25): the check's memory is O(R x L) per chunk, held to
  a Python heap peak, not a fixed RSS delta.

### E-STOP never takes the daemon's lock (B): read-only cite, no brainstem change
- There is no lock to take. The daemon is one tick thread: `b.tick()` at
  src/snn_data_lake/engine/learn_daemon.py:393, chat `turns.pump` :417, arm `acts.pump` :421, all
  on the same thread. src/snn_data_lake/infra/cockpit.py:84-87: "THE TICK THREAD EXECUTES ... There
  is no lock anywhere in the brain stack". The cockpit's EMERGENCY_STOP is queued by `Acts.submit`
  (:108) and executed by `Acts.pump` (:130) through `arm.apply()`, the same gate as every command.
  None of the five brainstem files takes or imports a lock (grep `Lock|acquire`: no hit).
- The reflex E-STOP fires first inside LiveBrain's wake tick (brain.py:29-30, :662). Stages run in
  `_sleep_tick` (brain.py:3799-3800: "ASLEEP: arm idle (NO brain.tick)"), so the reflex is not
  running while a stage runs, and the arm is idle.
- FINDING for A+B to rule: a cockpit E-STOP pressed during sleep waits for the current tick to end.
  With this build that wait is one stage chunk (<= 0.86 s measured). The base refit
  (flag-independent, measured 417 s at 137 units on PR 23) is the longer wait today. It is
  not caused by this row, and the arm is idle while it runs.

### Disk guard (A): refused births are counted and loud
- Before a birth stage, `_disk_guard` runs for the waiting units. On refusal the units go to
  `engine.births_refused`, `engine.birth_refusal` holds why, and one line goes to stderr. Growth
  goes on; a refused unit stays FILLING (beta 0, in no solve, never judged, never pruned).
  `archive_refused` stays None. The rebuild keeps its own guard. Red: the rewritten disk-guard test.

### Battery-owed: grower tests that fail before and after (B)
Base: f9492207 (PR 23 at the r1 build) and PR 23 5e4e9020. The same 8 fail with and without this
build (35 grower files, -n 4: 775 pass, 8 fail):
1. tests/test_g3_t0_baseline.py [H0d]
2. tests/test_grower.py src_twin
3. tests/test_grower.py live_census
4. tests/test_grower.py coverage_drift
5. tests/test_grower.py registered_module
6. tests/test_grower.py five_arm
7. tests/test_import_direction.py allowlist
8. tests/test_ng_snn_decide.py prior round trip
CORRECTION (same day): an earlier line here said the R2-c7 red
test_r2_p3_percept_transitions.py::test_restart_hydrated_buffer_and_next_refit_equal_the_uninterrupted_twin
passes on this head. It was wrong: that red is marked `pool` and the -m "not pool" run deselected it.
Run alone, it FAILS on 7dba7ae2 with and without this build's changes (see the next section). Owed to the final battery.

### Not a blocker here
The 417 s base refit goes to Luan's catch-up list; its lever is the Gram refit row (PR 23 705dc644).

## Owed items before switch-on (A+B, 2026-12-11 12:13Z)

### 1. Live wiring (A): built, dormant
- `Brain._make_neuro` passes `full_history = persist and NORD_FULL_HISTORY == "1"` (default off, so
  the live brain is unchanged until the switch-on restart sets it).
- `Brain._attach_percept_transitions`, after hydration: `_wire_full_history(held)` sets
  `archive_reader = journal_archive_reader(knowledge_path(), width, n_units=held, current_session)`
  (the same pairs, order and checks as hydration), `count_store_root = <home>/full_history_counts`,
  and calls `engine.reconcile_archive(transition_origin["total"])`.
- `reconcile_archive(total)`: the journal decides how many pairs lie before the buffer
  (`total - len(buffer)`). When the blob counts otherwise (first switch-on, or pairs evicted after
  the last save) the archive is backfilled by a rebuild stage. The store is never patched.

### 2. Backfill at boot on a copy of a lake (A): dev run, cloud
Script /tmp/dr/bf (dev only, buffer_cap forced to 20 so evictions happen in minutes; seed 15001;
throwaway home; real Brain, persist on):
- s1, flag off (today's brain): 163 ticks, 80 pairs journaled, 4 refits.
- Home copied; source hashed before and after: UNTOUCHED.
- s2 on the copy, flag on: hydration total 80, buffer 20, so 60 pairs before the buffer; `reconcile`
  backfilled them (rebuilds ["backfill"]); the rebuild ran in sleep chunks (max hold 0.021 s at
  this size); refits after it had cause None; store files beside the lake; evicted 101 at close.
- s3, restart on the copy, flag on: the blob carried the archive (n 101 = the journal's count), the
  store vouched for itself (no rebuild), refits cause None; evicted 136 at close.
- FINDING: switching the flag OFF after it was on boots the engine UNGROWN. A flag-off restore
  refuses a blob that carries an archive, by design (the archive is never dropped), so no grown
  model loads; the lake keeps everything. A switch-off needs its own reviewed path before switch-on.

### 3. R2-c7 (A)
- Brain-level red (K1g, dev seed 15000) FAILS on the base, flag off and flag on alike: the restored
  arm's next refit holds 5 units where the twin holds 4. Pre-existing (also on c3725af3); not caused
  by this row; G3/PR 23 owns it. At this seed only 35 pairs are buffered, so no pair is evicted and
  full history adds nothing there (flag-on beta differs from flag-off by float32 ulps on the
  restored arm only: the full-history solve path).
- The engine-level cause, measured: growth_state_bytes does not carry 19 engine fields (_sleep_n,
  _pending, _appended, _unit_labels, live_* and others); with the flag OFF, a restored engine's next
  refit differs from the twin's. With those fields copied from the twin, flag ON is byte-equal.
- New reds (tests/test_full_history_refit.py), with evictions:
  `test_r2_c7_restart_hydrated_buffer_and_next_refit_equal_the_uninterrupted_twin`: killed at a
  save, the restart's hydrated buffer, archive (G, H, u bytes), store (no rebuild) and next refit
  (W, b, beta bytes) equal the twin's; the base's 19 unrestored fields are copied and named.
  `test_r2_c7_pairs_evicted_after_the_save_are_backfilled_never_skipped`: 30 pairs evicted after
  the save; reconcile backfills, no refit runs on the unvouched archive, and after the rebuild the
  statistics equal the twin's (rtol 1e-12; summation order differs). It FAILS with the backfill
  removed.

### 4. Stuck filling (A): every full-history refit record carries `filling`, `filling_max_age`
(sleeps) and `births_refused`. Report only, read by no rule. Age counts from boot for units
restored filling. Red: added to the disk-guard test.

### 5. Sleep issues no motion (B): read-only cite
`Brain.tick` (brain.py, `def tick`) runs `_sleep_tick` OR `_wake_tick`, never both. `_sleep_tick`'s
body calls grower.tick, drives.tick("rest"), the episode consolidator's replay, `_r2_sleep_learning`,
the attractor's downscale_prune, `buffer.replay(q, lr)` (value table only) and
`_observe_self_sleep`; none calls `arm.apply`/`apply_observed`. Every `arm.apply` call site in
src (outside brainstem): faculties ring_attractor, spiking_pid, cpg_oscillator; sensorimotor
live_arm, wavefront_planner; autonomous_loop :1851 (wake step) and :2870; live_brain :517 (the
reflex E-STOP). None is reached from `_sleep_tick`.

### 6. Is a queued E-STOP handled before any motion after sleep? (B): yes for the stop alone,
with TWO FINDINGS (both outside this row, both flag-independent)
- Daemon loop order, pinned by a red: `b.tick()` -> `turns.pump` -> `acts.pump`, one item each per
  tick. A stop pressed during a sleep tick runs right after that tick, before the next tick's
  motion.
- FINDING 1: `Acts` is one FIFO queue, one command per tick. A motion queued BEFORE the E-STOP runs
  first. Strict-xfail red `test_a_motion_queued_before_the_estop_does_not_run_first`.
- FINDING 2: the chat pump runs before the arm pump, and a human chat turn routes an arm command
  through the gated arm (`respond`). A chat motion queued with the stop runs first. Strict-xfail
  red `test_a_chat_motion_does_not_run_before_a_pending_estop`.
- Fix OWNED by the steps 6-8 thread, draft PR 70 (stop jumps the queue and flushes stale motion; stop checked before chat); the xfails stay until it lands. Was: the E-STOP jumps the queue (a priority
  slot in `Acts.submit`) and the daemon pumps a pending stop before the chat pump. Neither file is
  a brainstem file.

### 7. Red: E-STOP during a stage chunk (B)
tests/test_full_history_estop.py: the real Acts/Turns queues and a real rebuild chunk; the press is
planted inside the chunk's LIF step; the daemon order replayed as pinned. The first command the
gated arm receives is EMERGENCY_STOP and nothing moves after it. It FAILS with the arm pump
removed.

### Checks
35 + 5 reds pass (2 strict xfail = the findings). Grower files (-n 4): 282 pass, 6 fail = the same
pre-existing set (five test_grower, ng_snn_decide prior round trip).

## Fail closed on a flag-off boot (A+B, 2026-12-11 12:29Z)
- A flag-OFF engine handed a blob with full-history state raises `FullHistoryStatePresent`
  ("full-history state present; switch-off path not built ..."). `Brain._make_neuro` re-raises it
  past both of its broad excepts, so construction REFUSES; it never boots ungrown. Every other
  broken record still never blocks construction (unchanged).
- Reds: engine level (tests/test_full_history_refit.py, the round-trip red now expects the raise);
  real Brain children (tests/test_full_history_brain.py, `pool`): grow with the flag on (evicted
  >= 30), boot with it off -> refused with the message, boot with it on again -> same grown units
  and archive count (nothing dropped). 36 pass (4 min 20 s). The brain red was not run with the
  raise planted out; the engine red covers that.
- Dev check on the earlier backfill copy: flag-off boot -> REFUSED FullHistoryStatePresent.
- Switch-off path: design drafted on PR 25 (DELTA-REFIT-NO-FORGET-ROW-1211.md section 10), not built.

## E-STOP harness folded for PR 70 r1.1 (coordinator + A, 2026-12-11 12:37Z)
- `_daemon` calls `learn_daemon._pump_cockpit` when it exists (PR 70 stacked), else the base's two
  pumps. The `_Arm` stub carries `self.arm = self` (PR 70's Acts reads brain.brain.arm.arm.stopped).
- Order pin, intent kept: the reds must replay EXACTLY what the daemon does after a tick. The old
  pin (loop body: tick, then turns.pump, then acts.pump) is WRONG under PR 70 r1.1 by design: a
  queued stop is now pumped BEFORE chat, and both pumps moved into `_pump_cockpit`. The re-pin, used
  when `_pump_cockpit` exists: the loop calls it after `b.tick()`, and its body checks
  `acts.has_estop()` and pumps the stop before `turns.pump`. On the base the old pin stays.
- Checked on a scratch stack (this head + PR 70 a1d86a7f): the pin and the chunk red pass, and both
  strict xfails XPASS (they flip, as intended, once PR 70 lands under this branch).

## Switch-off path r0 BUILT: suspend + resume catch-up (A+B confirm of 12:36Z)
Design: PR 25 row section 10 (bc63f233) plus A+B's adds. Who may set suspend, resume or switch-on:
A+B's joint recommendation at a restart, with a verified lake backup first, and Luan told after
(Luan's 09:31Z rule). Suspend is the safe direction. No window revert is offered: only Luan could
rule it in.

**Modes** (`NORD_FULL_HISTORY`, read once at Brain construction): unset = off; `1` = on;
`suspend` = read-only. Any other value REFUSES construction (`FullHistoryRefused`: "only 1, suspend
or unset"). A plain flag-off boot on full-history state still refuses (`FullHistoryStatePresent`).

**Suspend.** Scope: it freezes ONLY the percept grower and its online readout. Chat and posed
learners keep running.
- Model and archive load exactly.
- Every refit is refused, recorded with cause "fh_suspended": no birth, prune, T5 commit or stage.
- The count store is never opened or written. `online_readout.learn` is not called.
- Evictions are not counted (`_n_evicted` frozen). The journal keeps every pair.
- Every save carries `arch_*` forward byte-for-byte, plus `arch_suspended_since` (the first
  suspended boot's time, persisted; dropped at resume).
- Visible: every suspended boot prints `[full_history] full-history suspended since <UTC>,
  readout frozen, not learning`, and `neuro.state()["full_history"]` shows the same line ("on"
  when on; absent when off, so flag-off status is unchanged).

**Resume** (`1` after `suspend`): `reconcile_archive` sees the journal count above the saved one
and starts a CATCH-UP. That is not a rebuild, as long as the store vouches for exactly the saved
rows; otherwise it falls back to a full backfill.
- The catch-up skips the archived pairs (read only), then folds each gap pair through
  `_archive_evicted`, pair by pair, so the result is EXACT against a twin that never suspended.
- Refits are refused ("archive_catchup") until it lands.
- A live eviction during the catch-up extends it and is folded in journal order.
- Cost line: LIF + fold + store writes are O(pairs evicted while suspended). The journal read to
  reach them is one sequential pass over the lake (frame walk; the proof fold is cached).
- Bounded chunks: `BIRTH_CHUNK_S` per sleep tick, holds recorded in `stage_holds`.

**Journal intact.** The lake's one compaction, `KnowledgeLog.consolidate` (sleep-time rewrite),
keeps every non-fact record byte for byte. Percept events are episodes, so pairs evicted while
suspended are never dropped. Pinned by a red.

**Two live-wiring defects found by the real-Brain chain red, both fixed:**
1. The live journal reader was built with the learner's unit count frozen at boot. Every pair of
   the running session was refused as "vocab" (0 pairs read live), so birth stages restarted
   forever (614 restarts in 1,200 ticks) and new units never filled until a restart. Fix:
   `journal_archive_reader` takes a callable count (the live wiring passes the learner's current
   count); a changed count re-folds the proofs. Red: the throwaway-home reader test, with a
   growing count.
2. A save did not flush the store's pending rows. A restart's store open failed ("rows", 171 rows
   behind at 1,460) and rebuilt every time. Fix: `growth_state_bytes` flushes first. Red:
   `test_a_save_flushes_the_store_so_it_vouches_for_the_saved_count`, which FAILS with the flush
   removed.

**Reds** (tests/test_full_history_suspend.py, engine level, 7):
- read-only + archive carried forward;
- suspend then resume with no evictions = never suspending (model + G/H/u bytes);
- resume after k = 1 and k = 30 evictions = the twin that stayed on (G/H/u and the next refit's
  W/b/beta, EXACT, no tolerance);
- live evictions during the catch-up, folded in order (keys and statistics exact);
- plain flag-off still refuses;
- compaction keeps every percept event.
Planted faults, each turning reds red: suspended refit allowed (2), catch-up skipped (2),
suspended eviction counted (3), live-eviction deferral removed (1).

Real Brain children (tests/test_full_history_brain.py, `pool`):
- the fail-closed red;
- the chain on -> suspend (runs, evicts) -> restart suspended -> resume:
  - suspended: model digest unchanged, causes only "fh_suspended", the boot line printed, status
    shown, the since-time persisted across the restart;
  - resume: a catch-up with NO rebuild and archive n = evicted;
  - grown units kept;
  - an unknown value refuses.
2 pass (64 s).

Checks: 46 + 2 xfail pass. Grower files: the same 6 pre-existing failures.

## Record items after the switch-off r0 confirm (A+B, 2026-12-11 13:08Z)
1. (A) Both live-wiring defects fixed at a408b185 were present in the earlier confirmed build
   (live wiring at b937d479, confirmed for items 1 and 4-7). They are (a) the live reader's unit
   count frozen at boot and (b) a save that did not flush the store. Neither confirm caught them;
   the real-Brain chain red did, before any switch-on. The flag was never on outside throwaway
   homes, so no live state was touched.
2. (A) The journal dependency is registered as a dated line in docs/POLICIES.md, right after the
   P4c retention rule (which governs compaction): any lake compaction or retention change must
   keep percept slot x of every pair, and the consolidate red must stay green.
3. (B) "8 failing grower tests went to 6": nothing changed. The later runs did not include two of
   the files, tests/test_g3_t0_baseline.py and tests/test_import_direction.py. Re-run on 777990fe,
   both still fail exactly as before: H0d `{0: True, 1: True, 2: False}`, and the allowlist pin.
   The pre-existing set is still 8.
4. Merge: PR 23 0392c72d (G3 refit E-STOP yield + restart-state docs) merged into PR 69 at
   777990fe. The one conflict was the engine `__init__` comments; both sides were kept. 300 pass,
   2 xfail, same pre-existing failures.
   G3's yield rollback (`_yield_state`) does not snapshot full-history state, which is safe because
   `_arch` re-syncs from the model and an abandon does not replace the model. Now pinned:
   `test_an_abandoned_refit_under_full_history_leaves_the_archive_as_the_twin`. After the abandon,
   the model and G/H/u bytes are unchanged, and the next refit equals a twin's that never abandoned.
