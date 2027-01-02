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

## Round 4 (2026-12-15): the answer ladder (decision 2 judged on the final model)

**Defect.** `test_r_mono_old_classes_hold_as_pairs_past_the_cap_arrive` failed on 30725d8af. `_answer_protect`
judged a removal under the OLD beta (`prev.beta`), but the answers come from the beta that `_full_history_solve`
re-solves after the prune. Engine seed 3: the tick-6 refit pruned units 4, 5 and 8, the re-solve followed, and all
21 archived class-0 pairs flipped.

**Invariant (A code-as-built + B never-forget; owner's standing rule of Dec 11).** For every archived pair, the
`decide` answer of the refit's FINAL model must equal the answer of the model in service before the refit
(`prev`). The final model is: W/b after the prune, beta after the full-history solve, same signs. The check runs
before `admission("post")` and before any durable write. A refit that cannot meet it adopts nothing.

**What changed (`growth/neurogenesis_engine.py`).** Everything is under `full_history and prev is not None and
prev.beta is not None and _n_evicted`. The flag-off path is unchanged.

- `_archive_stats(model, inherited)`: the archive's G/H/u/n under every fitted row, indexed by row. It costs no
  pass when the fit added no row and the folded archive is clean and current. Otherwise it costs one pass, the
  rebuild `_full_history_solve` already paid when units changed. Stale is counted only on adoption.
- `_final_signs`: the signs the rows will carry once admitted. Inherited rows keep their placement sign. New rows
  get `place(n_new, seed=seed*1_000_003+n_before)`, which is exactly `label_percept`'s draw. It is pure: no batch
  cursor, no unit id, no RNG.
- `_solve_from_stats(stats, keep, model, x_tr, y_tr, signs)`: the full-history solve, pure (no `_arch` write).
  `_full_history_solve` now uses it too.
- `_answer_flips(prev, cand, beta)`: one streamed pass that compares `decide` answers (silent and tied rows
  included, each with its own prior). It stops at the first flip and leaves the abstention counters as they were.
- `_answer_ladder`:
  - rung a: prune a copy of the model, protecting pending rows (as today);
  - rung b: prune a fresh copy with every inherited row protected;
  - each rung's beta comes from the same statistics, then the flip check runs;
  - rung c: the refit is refused, measurement only (`_refit_record("answer_flip", replaced=False)` and
    `_row_for_kept_model`, the same exit the refused post slot takes).
  Copies are `copy.copy` with their own `signs` list and `gram_counts`. No RNG is drawn or copied. The ladder runs
  while the yield check is armed and writes nothing, so a `RefitAbandoned` there leaves nothing written. The
  counters `answer_rungs` {a, b, c} are new, declared "process".
- `_full_history_solve(..., ladder=)` installs the checked beta and the statistics restricted to the survivors
  under the new ids. There is no second pass and no second solve. A sign mismatch with the admitted placement
  raises.
- The refit no longer calls `_answer_protect`. It stays in place for `commit_percept`.

**`grower.commit_percept` (~397): changed, flagged for G3.** Its old-beta, per-unit check was the larger forgetting
path once the refit was fixed. On the sweep stream, 8 of 20 seeds flipped archived pairs inside the commit (14
class-0 pairs on seeds 1, 2 and 17). Without a fix, r_mono still fails: the commit drops class 0 to 0.52. Added
`_commit_flips(m, drop)`: a joint check of the rows the commit drops together, under the beta it installs (the kept
rows of `m.beta`; the commit does not re-solve). If any pair flips, every judged candidate is rescued. The existing
retention re-probe of the rescued set still applies. This is 5 lines in grower.py.

**Reds (`tests/test_full_history_answer_ladder.py`, 11).** All were written before the build. On the base source,
5 fail and the 6 pins pass.

- `test_r_no_archived_answer_changes_seed_sweep`: engine seeds 1 to 20 on the R-MONO stream. It compares `decide`
  over the archived pairs from the model in service at the refit's start (after the commit) with the model after
  it. Base: 12 seeds flipped (seed 7: 42 pairs). Build: 0 flips, and 0 commit flips.
- Planted mutants, both by monkeypatch: `_answer_flips` returning False, and judging under the old beta (prev's
  rows, new rows zero). Each makes the sweep find flips.
- `test_rung_c_refuses_and_writes_nothing`: a natural fixture, engine seed 16, second refit. Rungs a and b both flip.
  The test asserts the refusal row, and that the ids, placement, pending, ledger rows, batch cursor, model bytes and
  archive G are unchanged.
- `test_yield_inside_the_ladder_leaves_nothing_written`: an E-STOP raised inside the ladder rolls back, with the
  model, ids, archive and cursor unchanged.
- Flag-off byte identity: sha256(`growth_state_bytes` + trajectory) after 5 refits, seeds 1 to 3, signed and
  unsigned. Pinned on 30725d8af before any source change; still equal.
- r_mono now passes.

**Growth cost (sweep stream, 100 refits checked).**

- Rung a: 59. Rung b: 31. Rung c: 10.
- 3 of 20 seeds end in a rung-c refusal (5, 8 and 16). Once a seed refuses, every later refit refuses as well.
- Seed 16's first fit answers the archived class-0 pairs wrong, so it never grows again: the invariant keeps wrong
  answers too.
- Time: refit time over the 20 seeds is 3.64 s against 3.30 s on base (+10%). Completed archive passes: 249 against
  234. Early-exit flip passes are not counted in that figure.

**FINDING for A+B (the build is red on 7 existing reds).** These tests fail under the invariant as written:
`test_r_exact`, `test_r_grow`, `test_r_seed`, both hook tests and both rescue tests in
`tests/test_full_history_refit.py`. Their fixtures (`_two_phase`, `_three_sleeps`) evict 19 class-2/3 pairs before
any refit has seen those classes. `prev` answers those pairs 0 or 1, which is wrong. Every candidate that learns
classes 2 and 3 answers them correctly, and the invariant counts wrong-to-right as a change. Measured on
`_two_phase`: 19 flips, 0 of them on pairs `prev` answered correctly. So the refit that learns classes 2 and 3 is
refused, and so is every later one. R-SEED fails because a refusal admits nothing.

The narrower reading, "no CORRECT archived answer may change", is a one-line filter in `_answer_flips`
(`a == label`). Measured with it, all 18 reds in the existing file pass. The sweep then shows 5 rung-c refusals in 100
refits (10 under the strict reading), and only seed 16 changes answers: 3 wrong answers corrected. That reading was not adopted here, because it is not the
invariant as given. The choice is A+B's.

**Amendment 2026-12-15 (A+B, decision 2 narrowed).** Agreed wording: "decision 2 applies to archived answers that
match their label under prev: such an answer must not change under the refit's final model, and a change to an
abstention counts as a change; a wrong or abstaining answer may change." B's note: narrowed because the literal
reading stops growth on pairs evicted before their class was seen (the 19 class-2/3 pairs of `_two_phase` above).
Built in `_answer_flips`: the mask is `prev answer == label` (the label `_reread_chunks` yields); an abstaining row
(silent or all-tied, which `decide` answers from the prior) reads as the marker -1, never a label, so prev's
abstentions are unmasked and a correct answer that becomes an abstention is a change. `_commit_flips` goes through
it, so the T5 commit's joint check narrows the same way (its per-unit `_answer_protect` rescue is unchanged). Sweep
(seeds 1 to 20, 100 refits): rungs a/b/c 61/34/5; rung-c refusals seed 5: 3, seed 8: 2 (was 5: 3, 8: 2, 16: 5);
0 correct answers changed at refits and at commits; 39 answers corrected, all from abstention (seeds 2: 15, 5: 15,
13: 6, 16: 3); wrong-to-other-wrong 0; abstain-to-wrong 0. `_two_phase`: the refit is adopted and the 19
class-2/3 pairs become correct. Rung-c fixture moved from seed 16 (now only corrects) to seed 5, fourth refit. The 7
reds in `tests/test_full_history_refit.py` pass.

**Dated line 2027-01-02 (reviewers A and B, both yes; owner: the G3 growth row). DO NOT SWITCH `full_history` ON YET.**
The answer ladder keeps every old correct answer, but for some brains at the price of learning nothing new. On today's
readout (without the T4 signs), 20 engine seeds, 100 refits, first chunk of 80 pairs: 22 refits are refused
(`answer_flip`), on 8 of 20 seeds (3, 6, 7, 8, 12, 15, 16, 19). Seeds 3 and 8 refuse all five, seed 12 four of five,
so classes 2 and 3 are never learned there. No correct answer changed. Removing the sign draw doesn't cause this: the
signs were off since 2026-12-12, so the code before the removal does the same once the row is on. The refusal counts
above this line (5 on linux, none on win32) were measured with the signs and on another stream; they no longer hold and
can't be compared. The row isn't woken until a repair shows, on the same 20 seeds, that the new classes are learned
while no correct answer changes.
