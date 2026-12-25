# G3 feed design: how a fed unit joins the reservoir (options A to E), copied for cloud readers

Verbatim copy, 2026-12-04, of two sections of lanes\engine-1024\g3-grow-row\REPORT.md (local, outside the repo):
lines 34-51 (round 1 OWED: options A-E and the lane's recommendation) and lines 136-150 (round 2 OWED: open clauses
the ruling did not make). Nothing here is ruled. Status at 2026-12-04: the join is NOT BUILT on main or on the landing
branch; recurrent_pool.py still holds N = 256 and _encoder_shaped. The two-pool ruling (which pool is THE reservoir)
comes first; see docs/handoff/G356-STATUS-1204.md. Line cites below are as of the lane's base and may have moved.

Draft branch, uncertified, not for main.

## OWED: STOPPED on the design clause (brief: "STOP on that clause and write the options")

The arm "a fed unit BECOMES a reservoir unit" is NOT built. What exists now: the fed arm reads a hosted pool of any N. What does not: turning an admitted fed unit into pool unit N. The evidence (g3-growth-loop.md 2.10 :513-520, the 2026-10-29 addendum, PLAN-FINAL :1861) fixes no rule for it. The choices:

A. **Its outgoing synapses (into the recurrent matrix).**
   - A1: its feed column `w_feed[:, j]` becomes its recurrent output edges (pre = new index, post = i, delay 1), Dale-clipped by `clip_feed`'s rule; it leaves the external feed. Keeps "declared input synapses" as the same synapses. Needs `KernelLsmPool._edges` to carry edges outside the fixed-k `pre` table (the table is per-POST, k entries per row).
   - A2: it keeps feeding by the external port and also gets k drawn output edges under `_lsm_draw`'s rule. Two paths for one unit's influence (P2 risk).
   - A3: zero output edges at birth (growable.py's function-preserving rule), grown later by plasticity. The pool is byte-identical at birth; nothing tests the join.
B. **Its incoming row (fixed fan-in k).**
   - B1: k entries drawn by `_lsm_draw`'s rule at the new N (uniform pre in [0, N), weight uniform(-w, w)), from a declared seed stream.
   - B2: k zero-weight entries (function-preserving); its drive is its grown latency only.
   - B3: no recurrent input; it stays driven by its own 52-code `w_in` (then it is a reservoir unit by output only).
C. **Its encoder row (W_in is N x 64).** `_encoder_shaped` (`recurrent_pool.py:185-189`) and `replace_encoder` refuse any shape but 256 x 64, and `w_in()` / `make_pool` draw N = 256 rows: a second hard N at the pool level. Options: zero row; a row drawn from `w_in`'s rule extended; or `transported_encoder`'s copy form. The cap itself (C) must also go, which needs recurrent_pool.py, a file this brief does not name.
D. **Normalisation as N grows.** `_lsm_draw` has no spectral normalisation: weights uniform(-w, w), fan-in fixed at k, so mean input per unit is N-independent. Options: D1 none (fixed-k keeps the per-unit input scale); D2 rescale to a target spectral radius at every growth (changes every old weight, not function-preserving); D3 per-row norm match (`rescale_rows` / `mean_row_norm`) for the new row only.
E. **Persistence.** The grown pool's edges must be journaled (P4b, unit rows of growth_loop's journal carry weights) so a restart rebuilds N > 256; not built.

Recommendation for the integrator/owner (not acted on): A1 + B1 + C (encoder row drawn by the extended rule) + D1, sized through `growable.py` and triggered by GrowthLoop's admission. It keeps one grower, one synapse identity, and the determinism red as the test of each join.


## OWED (STOPPED on a design clause the ruling does not make; claims taken, files NOT edited, claims released)

- **G9's pool-256 width.** `growth_loop.py:746-748` (`len(entry["feed"]) == 256`, G9_POOL256_WIDTH) and
  `readout/posed_problem.py:324-331` (`len(f["w_feed"]) == PD_H`) validate a bound factory that carries no pool size. Options:
  (a) add a `pool_n` field to the factory / projection and check against it; (b) derive it as 256 + the lake's join-row count;
  (c) keep 256 until G9 binds a grown pool and refuse a join while a G9 binding is live. Ruling picks none.
- **PD_H = 256** (`instruments/g5_part_d_cells.py:77`): G5 Part D's expansion control "set to the reservoir's unit count" is a
  campaign design constant; following a grown N changes a pre-registered control. Owner/integrator decision.
- **replay_hydration.py:1090**: a 256-row `w_feed` factory fixture for the G9 bind above; follows whichever option G9 takes.
- **GrowthLoop call site.** Nothing in `GrowthLoop._grow` calls `join_fed_unit` yet (no live pool or recording seed reaches the loop;
  the learner adapter itself is absent in src). The seam is the function; wiring it into the loop needs the pool + encoder seed owner.
- **COL batch size in the tests.** The E/I mix uses COL batches of 8 E + 1 I (grown_code.column_latencies: k E then one I) with
  k = 8 taken from TUNED's k; the live batch size is the admission's. Re-run D-89's measurement at the live batch size when it is fixed.
- **graphify update .** after the src edits: skipped (walks /mnt/d during the campaign; rule 6). Owed after the campaign.

