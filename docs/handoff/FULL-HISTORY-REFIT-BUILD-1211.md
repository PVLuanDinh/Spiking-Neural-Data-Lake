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

**Scale line r1.2 (rewritten first, design row PR 25 cb67be3b): MET.**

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

Linear to 10⁶: about 9 s rebuild + solve and 0.6 s answer check, so about 10 s per refit against 60 s. MET.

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
