# Design row r1.1: a percept-grower refit that does not forget (2026-12-11)

Draft, UNCERTIFIED, PR 25. r0 was 9825cbb0. r1 (942e48eb) folds reviewers A+B's read of r0 and was CONFIRMED by A+B for
build. r1.1 adds A's four text-only conditions (marked "r1.1"); no new review round.

Owner ruling, 2026-12-11 02:15 CST, verbatim: "Readout that forgets by design is not acceptable". Reviewers A+B
ruled that the incumbent DELTA refit's buffer_cap window forgets by design, approved under the owner's standing rule
(plan row G5 and the G5 note, 6f13d815). Red: `tests/test_delta_refit_no_forget.py` (35d8a7a3), a strict xfail.
Teach classes 0 and 1, then 80 pairs of classes 2 and 3 with buffer_cap 60. Old classes then score (0.0, 0.0). The
same stream with no cap scores (1.0, 0.8).

## 0. Target tree (A, HIGH)

The build targets the composed grower on the G3 landing tree: PR 23, `claude/project-thread-sc86l2` at f9492207. It
does not target main's 59fdf84d. Citations below are to that tree (`growth/neurogenesis_engine.py` = NE,
`growth/ng_snn.py` = NG). The build goes on a new draft branch cut from that head, and the G3 thread merges it (A's condition). The build does
not touch `claude/land-g3-main-1210` while the CI1 composed-engine amendment pins it as BUILD. The fix lands on PR 23
after the G3 landing, or by its own dated line in the CI1 amendment. The
reds of section 6 run there. The red at 35d8a7a3 is re-run on that tree before the build; it was measured on main.

Facts the design rests on, read at f9492207:

- **The readout is signed (T4).** `self._signed = True` (NE:582). Each refit ends in `model.sign_resolve(x_tr, y_tr,
  signs)` (NE:960, NG:471). That re-solves beta with `_solve_beta(S, Y, signs)`, which calls `_bounded_solve` (NG:267):
  BVLS per output column on the augmented system `[S; sqrt(diag gamma)] beta_c = [Y_c; 0]`, run in float64 (S, gamma
  and Y cast with `.double()`, NG:274-278). The result is projected onto the Dale signs and checked by
  `check_signed_rows`.
- **The unsigned path is float32.** `torch.linalg.solve(SᵀS + diag(gamma), SᵀY)` runs on float32 rates (NG:468-469).
  It is not the live path, since the live grower is signed.
- **The refit seed (c2418a74).** Each refit's NGSNN is seeded `zlib.crc32(f"ngsnn-refit:{seed}:{batch}")` with the
  admission's batch id (NE:880-890). The batch id is durable in the growth blob (NE:1161). Pinned: this row changes
  neither the seed nor the batch-id cursor, and the reds assert the seed sequence is unchanged with the flag on.
- **W and b are frozen after birth.** `fit(init_W=...)` copies inherited rows unchanged as the leading rows
  (NG:640-645). New units are only appended (`torch.cat`, NG:729-730, :898-899). Prune only selects rows
  (`self.W = self.W[keep]`, NG:555). Only beta is re-solved. The statistics depend on exactly that.

## 1. What forgets today

| # | Part | Window-bound how | Effect on an old class |
|---|---|---|---|
| F1 | beta solve (`sign_resolve`, NG:471) | Solved on the window's training rows only | Its column is re-solved with no rows of the class: the red's (0.0, 0.0) |
| F2 | prune (`prune_unearned`, NG:490) | A unit is judged on the window's held-out rows | A unit only an old class needs is dropped (the red drops 3 -> 2 units) |
| F3 | growth (matching pursuit in `fit`) | Candidates are scored on the window's residual | New units serve recent classes. Not forgetting by itself |
| F4 | measurement (`marginal_holdout`, recency-mixed) | The held-out slice is the window's | Accuracy says nothing about old classes; see section 5 |

The buffer is the last `buffer_cap` pairs (default 1000); the oldest pair is dropped on overflow. The online delta
step between refits uses no window, but the refit overwrites what it learned.

## 2. A1: accumulated sufficient statistics (the default)

Per grower, keep in float64 the statistics of every pair that has LEFT the buffer: `G = Σ sᵀs` (L x L), `H = Σ sᵀy`
(L x m), `u = Σ s` (L) and `n`. Here s is the pair's rate row under the frozen `W, b`, cast from float32 to float64
as `_bounded_solve` casts it. A pair enters the statistics once, at eviction, and its x then leaves memory as today
(it stays in the lake).

At a refit, with the window's training rows `S_tr, Y_tr`:

- `G_tot = G + S_trᵀS_tr`, `H_tot = H + S_trᵀY_tr`, `mu = (u + ΣS_tr) / (n + n_tr)`, and `gamma(mu)` as NG:461-462.
- **Signed solve on the statistics (A, HIGH).** Per output column c, `_bounded_solve` minimises
  `||S beta_c − Y_c||² + beta_cᵀ Γ beta_c` under the per-row Dale bounds. Up to a constant, that is the box-constrained
  QP `min ½ beta_cᵀ (G_tot + Γ) beta_c − h_cᵀ beta_c`, with `lb ≤ beta_c ≤ ub` from the signs (NG:276-277).
  - It is solved without rows: take the Cholesky factor `R` of `G_tot + Γ` (float64; positive definite since gamma > 0),
    then run BVLS on `R beta_c = R⁻ᵀ h_c` with the same bounds. That is the same objective, so the same optimiser up
    to solver tolerance.
  - Then `project_to_signs` and `check_signed_rows`, unchanged.
- **The window's held-out rows are never in the archive.** A pair enters only on eviction, when it is out of every
  held-out slice. So the solve equals `sign_resolve` over (every evicted pair + the window's training rows).
- **Y widening (A).** A class first seen after some pairs were evicted adds a column to `H` and `H_tot`. Evicted
  pairs contribute exact zeros to it, as they do to the one-hot Y of a direct solve. `H` is padded with float64 zeros.
  R-GROW covers this.
- Memory is O(L² + L·m), independent of lifetime. G is 8 MB at L = 1,000 and 800 MB at L = 10,000. NGSNN derives
  `l_max <= n_tr` (the window's training rows), which keeps L under about 1,000 per grower; this row keeps that. Growing
  L toward the owner's millions needs a block or low-rank G, the next scale row, not built here.
- **Scope (r1.1).** The flag on with a CI0 task scope (`task_scope` not None, or `scoped_refit=True`) is REFUSED at
  construction (ValueError). A per-scope archive is not built. CI1 arms keep the window either way.

**Immutability (A and B, HIGH).** The statistics are valid only while every archived unit's W and b are unchanged.

- Every refit hashes W and b of the units that existed before it (CRC32 over the float32 bytes) and compares them to
  the hash recorded with the archive.
- Any difference marks the archive STALE. A stale archive is never solved on: the refit re-reads (section 3) or
  refuses (recorded refusal, beta kept as is), and never solves on a stale G.
- Prune changes the unit set, not any unit's W or b. It deletes row and column j of G, row j of H and entry j of u
  exactly, and re-hashes the survivors.

## 3. Growth and prune need archived x: the lake re-read

New units' cross-terms with archived pairs need `s_new` on evicted x.

- **Where x comes from (A).** The stored encoded bytes, never a re-encoded raw percept. The grower's write-ahead
  record is a `percept` event whose slot `x` holds the transition's percept as `pack_percept(features)`: base64 of
  little-endian float64 (NE:195-198). The re-read decodes it with `unpack_percept` through the existing hydration path
  (`hydrate_transitions`, `_PERCEPT_SLOTS`). The buffered x is the same float64 list, so the re-read x must be
  byte-equal to the evicted x.
- **A1-reread (default).** At each refit that admits units, scan the evicted pairs from the lake once, compute `s_new`
  under the new units' W and b, and fill the new rows and columns of G, H and u exactly.
  - Cost per growth event: one journal scan plus `N_hist x L_new x T` LIF steps (T = 15, d = 64).
  - **Scale line, written before measuring:** measure wall time on the cloud box at 10³ and 10⁴ archived pairs and
    extrapolate linearly to 10⁶ pairs at L_new = 10. A1-reread passes if that is at most 60 s per refit, growth plus
    prune together (r1.1). If it fails, the row returns to A and B.
  - **Scale line r1.2 (rewritten 2026-12-11 before re-measuring, A+B's ruling on the PR 67 build).** Measured on an
    idle cloud box at 10⁴ and 10⁵ archived pairs and extrapolated linearly to 10⁶ at L = 10, with 10 output classes:
    - Per refit, the answer check plus the solve (the re-read, decode and rates the check needs, and the statistics
      solve) take at most 60 s.
    - Per sleep stage, if a birth re-rate stage exists, it must fit its stated budget in pairs per second.
    - Order of remedies: (1) batched re-rate, one shared re-read per refit, and only new units' columns re-rated;
      (2) stored uint8 spike counts per (pair, committed unit), only if (1) is still over and only because `_rates` is
      exactly `count / T` (a red pins stored = recomputed byte for byte); (3) a chunked, resumable sleep stage for
      the birth re-rate, scheduling only, with "filling" units excluded from every solve and from prune until their
      columns are filled. The statistics-only bound (b) is rejected as a fix.
- **A1-block (scale fallback only).** No re-read: new units' statistics start at their birth. It is admissible only
  past the named bound (10⁶ archived pairs), and only if its measured gap against A1-reread is 0 on every red of
  section 6. It is otherwise not used.
- **Prune (decision 2, B's form).** A unit may be pruned only if the window's held-out rule would drop it AND no
  archived pair's predicted class changes without it. The second check uses the same lake re-read and cost line:
  decide every archived pair with and without the unit. A's ε-tolerance on training loss is not adopted (A withdrew
  it), because a tolerance is forgetting by tolerance. A's red stays: a unit an evicted class relies on survives. The
  prune check carries the same scale line as A1-reread, and the 60 s bound covers both (r1.1).
- **Growth selection (F3) stays on the window.** New units are proposed from recent error; beta and prune read the
  full history. This is disclosed, not changed.

## 4. Comparator: CI0's scoped refit (B)

B is a comparator only, not a candidate. `scoped_refit=True` with a `task_scope` token freezes past classes' beta
columns on existing units (`_freeze_past_columns`). It does nothing on the unscoped live stream, does not fix F2, and
gives new units 0 in old columns. It is measured beside A1 on the same reds for the record.

## 5. Taken together in this row

- **marginal_holdout's recency rule (F4).** The held-out slice stays the window's, recency-mixed, for the
  growth/stop decisions it serves. Retention of old classes is read by the reds and by G-R9 (v), not by the refit's
  own slice.
- **The degenerate held-out finding (disclosed, open; a later row fixes it).** B's R2 P3 ruling: addendum A12.6
  (0ae657f0e) defines HOLDOUT_DEGENERATE, and A12.7 counts it. The R2 P3 verdict at R2 tree 4596e66da
  (lanes/r2-machine-counted-1208/P3-A127), field `sequential.degeneracy_running`, reads "5 of 34": K1g_PERM was
  degenerate on 5 of 34 real-tier buffers after block 15130-15137, and on 5 of 26 before it.
  - Checked against that record (copy at /mnt/project-files/verdict.json): "about 19%" is the earlier 5 of 26 (19.2%).
    The current figure is 5 of 34 (14.7%).
  - Since a single-class slice cannot show an old class lost, the refit's own accuracy is not evidence of retention.
- **R2-c7** (`evidence/r2-typed-replay-hydration.md` 2.10; hydrated buffer and next refit equal the uninterrupted
  twin's, no tolerance).
  - G, H, u, n, the eviction cursor and the W/b hash become grower state in `growth_state_bytes` and the lake (P4b),
    restored byte-exact.
  - All R2-c7 reds are re-run after the change (owed; the dev run is a heavy run).

## 6. Reds (written before the build; each must fire on a planted fault)

- **R-F1.** The existing red flips: the capped refit matches the uncapped refit on the same stream, within 0.1 per old
  class.
- **R-EXACT (bar, r1.1).** With prune off, the statistics solve is compared with `sign_resolve` over all evicted plus
  window training rows in float64, per output column, and all three are reported:
  - an identical active set (the same rows at their Dale bound);
  - the objective equal to rel 1e-9;
  - beta within `1e-12 x cond(G_tot + Γ)` relative (max over entries).
  - The unsigned float32 path is compared to a float64 reference, and its float32 gap is reported separately.
  - Plant: drop one evicted pair from the archive, and the equality fails.
- **R-IMMUT (A and B).** With growth on, every pre-existing unit's W and b are byte-equal after a refit.
  - Plant 1: write one existing W entry, and the next refit marks the archive stale and re-reads or refuses. It never
    solves on the stale G.
  - Plant 2, spot check: recompute one archived column of G from the lake re-read; it is byte-equal to the stored
    column.
- **R-REREAD.** The re-read x (`unpack_percept` of slot `x`) is byte-equal to the evicted x for every archived pair.
  Plant: a re-encoded raw percept fails it.
- **R-MONO.** As pairs past the cap arrive in 5 chunks, old-class accuracy after each refit does not fall by more than
  0.1. The 0.1 is a capacity allowance (a fixed-width readout shared with new classes), not tolerated forgetting
  (r1.1). The actual drop per chunk is reported, and any drop on the exact full-history solve is reported as a finding.
- **R-GROW.** A planted growth event mid-stream (units admitted after 2 x buffer_cap evictions), including a class
  first seen after evictions (Y widening, zero column). A1-reread still meets R-EXACT. A1-block's gap is recorded.
- **R-PRUNE.** A unit only an evicted class relies on is not pruned. Plant: the old prune rule drops it.
- **R-SEED.** With the flag on, the refit seed sequence (c2418a74, NE:890) and the batch-id cursor equal the flag-off
  run's.
- **R-RESTART.** The statistics, cursor and hash round-trip through `growth_state_bytes` byte-exact, and R2-c7's restart
  bar holds with them.
- **R-OFF.** With the flag off (default), the grower is byte-identical to today (the existing grower pins).

## 7. Live

The grower runs live. The build lands DORMANT behind one constructor flag (default off, byte-identical).

**Backfill everything at switch-on (decision 3).** At switch-on, one bounded scan of the lake fills the archive from
every evicted pair, in pair order.

- It is run first on a copy of the lake, checked with R-EXACT against a direct solve, and its time is recorded.
- It switches on at the next live-brain restart, which the restart record names. Under the owner's standing rule as
  the coordinator relayed it (09:31Z), the restart does not wait for a separate yes. It takes a verified backup of the
  lake first, and it is reported to the owner after.
- Until then the window stays, as a disclosed P4b finding.

## 8. Rulings folded from r0's open items

1. Decider: A1-reread is the default. B is a comparator only. A1-block is a scale fallback past 10⁶ archived pairs, and
   only with a measured gap of 0 on every red. If A1-reread fails its 60 s scale line, the row returns to A and B.
2. Prune: B's form (no archived pair's predicted class may change). There is no ε.
3. Backfill everything at switch-on (section 7).
4. The degenerate held-out finding: sourced and checked (section 5). It stays a disclosed F4 open item.
