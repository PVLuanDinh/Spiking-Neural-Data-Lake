# D9 PREREG: copy-and-rescale initialization for grown units (D-352 row D9, g5-builder-2)

Status: PHASE 1, pre-registration only. No src edit, no python run. Base: worktree `D:\AI-project\lanes\b2-d9-1106`
(branch `claude/b2-d9-1106`, off int3 2f5a9c22). Rulings bound here: D-351 (idea 9 permitted under (a)-(d)),
D-352 (build all 10 rows), D-353 (every row is ENGINE work under P4d). sha256 of this file: owed (computed by the
row's reviewer at freeze; this file is not edited after GO except by a dated amendment block at the bottom).

## 0. Engine part and engine-level outcome (D-353)

1. **Engine part served: GROWTH** (P4d "grow -> attempt -> protect"): the ONE grower's candidate generation, i.e.
   where a new neuron's input weights come from before the earn-your-place selection admits it.
2. **How the engine's own outcome changes if D9 succeeds.** The grower admits a unit when it reduces the residual
   on the problem the engine has not solved. If a copy of a unit that already fires where the error lives, with its
   threshold moved by a derived gain, is a better candidate than a random draw, the engine reaches its stop
   (held-out-best width) with **fewer grown units** and/or a **higher held-out score**. Engine-level quantities,
   both read off the engine's own record, never a side harness:
   - E1 = held-out next-category accuracy at the final refit (`NeurogenesisSelfImprove.trajectory[-1][2]`,
     neurogenesis_engine.py:752), scored on the engine's marginal-covering held-out slice the fit never saw;
   - E2 = units grown before the problem is solved = `n_units` at the FIRST refit whose held-out accuracy beats both
     of the engine's own floors (majority and persistence, `_heldout_baselines`, neurogenesis_engine.py:608/655).
     A run that never beats both floors records E2 = units at the last refit and is flagged UNSOLVED.

## 1. What is replaced, exact path, and the P2 plan

**Existence search (known positive first).** Grep `class GrownUnit` hits `growth/grown_code.py:56` (detector fires).
`graph-exists.js "duplicate a hidden unit Net2Net split function preserving"` hits
`growth/function_preserving_growth.py` (known positive for the graph tool). Queries "copy a unit's weights to
initialize a grown unit" and "rescale copied weights of a new neuron" return only non-copy sites (online_readout,
brain._flush_growth, silence_units, sleep_replay._normalize, homeostatic_scaling) plus `_clone_neuron`.

**The two growth paths, and which one has a random init.**
- **Live path (the one D9 replaces).** `Brain.grower.tick()` (engine/brain.py:3372) -> `Grower.tick`
  (growth/grower.py:48) -> `NeurogenesisSelfImprove._refit` (neurogenesis_engine.py:632, grow-on-top at :712-715)
  -> `NGSNN.fit` (ng_snn.py:392, loop :527-557) -> **`candidate_lifecycle.draw_and_score`
  (growth/candidate_lifecycle.py:42-76); the random column init is lines 50-51**
  (`Wp = (rand(P,d)*2-1)*Lam`, `bp = (rand(P)*2-1)*Lam`). `draw_and_score` has exactly one src caller
  (ng_snn.py:545). After admission a unit's row of `W`/`b` is never updated (only `beta` is re-solved, ng_snn.py:556;
  prune drops whole rows, :340), so **D-351's frozen-w_in caveat applies here unchanged**.
- **Latency/GrownUnit path (NOT replaced; no incumbent init exists).** GrownUnit `w_in` is frozen after admission
  (grown_code.py:58). In src, units reach it only from a caller-supplied `source` (`GrowthLoop._grow`,
  growth_loop.py:504) or posed `units` rows (brain.py:5640). `trace_train` (growth_loop.py:367) has NO src caller
  (tests only), `CanonicalGrowthAdapter._MISSING` (growth_loop.py:636-641) still lists "actual grown-source/admission
  binding", and `GrowthLoop(` is constructed only in its own self-check (growth_loop.py:1082). Building a copy init
  there would be a method with no live caller (P3). **Not built by D9; open question Q1 to the orchestrator.**

**Tree check (P2, every branch that can land):** `git.exe grep "class GrownUnit"` hits 1 file on origin/main
(847706a7) and on int3 2f5a9c22 (known positive). `git.exe grep "def duplicate_unit|def draw_and_score|rescaled_copy|
def _clone_neuron"` gives the same three hits on both refs (candidate_lifecycle.py:42, function_preserving_growth.py:120,
:129) and no `rescaled_copy` anywhere: no copy init exists on any landed branch.

**P2 family (every mechanism that initializes a new unit from an existing one).**
| Mechanism | Job | Live? | Disposition under D9 |
|---|---|---|---|
| `candidate_lifecycle.draw_and_score` random draw :50-51 | candidate init in the ONE grower | live | **the incumbent; D9 changes it in place** |
| `function_preserving_growth.SpikingGrowthLayer.duplicate_unit` (:129) | Net2Net widening: exact in-weight copy, out-weights x0.5 | not imported by brain/engine (grep of engine/*.py, neurogenesis_engine, ng_snn: 0 hits) | P2 merge of the shared primitive (below) |
| `readout/growable_readout.py` (1,0)-split helper | function-preserving readout widening | dormancy_gate EXEMPT "permanent" (gates/dormancy_gate.py:346-352) | same primitive, same merge |
| `function_preserving_growth._eligibility_seed` / `growth_loop.trace_train` | residual/energy-directed seed | not live | untouched (growth_loop.py:359 already holds that P2 question open) |

**P2 plan: MERGE, one candidate generator, one copy primitive.**
- The live grower keeps ONE candidate generator, `draw_and_score`. D9 does not add a second pool or a flag: the random
  draw runs exactly as today (same RNG consumption, so the stream position is unchanged), then the first `K` pool
  slots of the first scale are OVERWRITTEN by copy candidates (K defined in 2). With zero admitted units, K = 0 and the
  function is byte-identical to today: the random draw survives only as the bootstrap and the pool remainder. This is
  disclosed as the one point a reviewer may call additive; the argument it is not: one function, one pool, one
  selection, one admission, and the evaluation budget (pool size P_total) is unchanged. Open question Q2.
- One copy primitive, `rescaled_copy(w_row, b, c)` in `growth/candidate_lifecycle.py`, returning a NEW tensor
  (`(w_row * c).clone()`, `b * c`), refusing `c <= 0` or non-finite `c`. `duplicate_unit`'s in-weight copy line
  (function_preserving_growth.py:139) and the growable_readout split's in-weight copy call it with `c = 1`.
  Their UNIQUE capabilities are ported by keeping them where they are, not by moving them into D9: the out-weight
  x0.5 split with its bit-exact proof (function_preserving_growth.py:11-25) and the membrane-state copy
  (`_clone_neuron`, :120). Neither is needed on the live path: NGSNN re-solves `beta` analytically after every block
  (ng_snn.py:556), so output preservation by fan-out splitting is moot, and `_rates` resets V per stimulus
  (ng_snn.py:312), so there is no carried membrane state to copy. Survivor count after the merge: one candidate
  generator in the grower, one copy primitive in src.

## 2. Mechanism

Notation: admitted units p = 1..L with rows `W[p]`, `b[p]`; scoring rows i with drive `A[i,p] = X[i] @ W[p] + b[p]`
(the constant LIF current, ng_snn.py:309); current residual `E` (ng_snn.py:452/557); per-row residual energy
`r_i = ||E[i]||^2`; `v_th` the pool threshold (ng_snn.py:236).

1. **Why a plain copy is a guaranteed null (stated before data).** `_solve_beta` (ng_snn.py:328) solves
   `beta = (S^T S + Gamma)^-1 S^T Y`, so exactly `S^T E = Gamma beta` (Gamma = the activity-dependent diagonal
   `c1*exp(-k*mu)+c0`). A `c = 1` copy of unit p therefore has the closed-form projection `<e_q, s_p> = gamma_p *
   beta_pq` and Eq. 6 score `sum_q (gamma_p beta_pq)^2 / ||s_p||^2` (`eq6`, candidate_lifecycle.py:30) when the scoring
   rows are the fitted rows (no `score_subsample`). That bound is small whenever the ridge term is small, so a copy is
   only useful if its gain differs. This is reachable red R1 (section 5).
2. **Source selection (derived).** Rank admitted units by residual-weighted activity
   `a_p = sum_i r_i * s[i,p] / sum_i r_i` on the scoring rows (the unit that fires most where the error still is).
   Justification: such a unit's hyperplane already cuts through the error region; a gain change moves its crossing
   inside that region, which is where a new feature can reduce the residual. Ties break by lower row index
   (deterministic). Sources are the top-K by `a_p`, each used at most once per block.
3. **K (derived, no constant).** `K = min(L, t_cand)`: at most one copy per admitted unit, at most one scale's worth
   of slots (`t_cand`, ng_snn.py:240). The K overwritten slots are spread round-robin across the scales (slot j of
   scale `j mod len(lambdas)`), so no single Lam loses its random candidates and the remainder still spans every scale.
4. **Rescale c (derived, threshold-placing).** Error rows = scoring rows with `r_i >= median(r)`. Let
   `A_q = median over error rows of A[i,p]` restricted to rows with `A[i,p] > 0`. Then `c_p = v_th / A_q`, and the copy
   is `W' = c_p * W[p]`, `b' = c_p * b[p]`: the same hyperplane, its firing threshold moved to the median drive of the
   error region. If no error row has `A > 0`, the source yields NO copy (refused, the slot stays random). `c_p > 0`
   always, so every weight keeps its source's sign. Basis of the two medians: the median is the scale-free split
   (no tuned quantile) and puts the copy's crossing at the centre of the error region; disclosed as a convention, and
   the attribution arm C3-ii (c = 1) is what tests that the gain matters at all. The reviewer note D-351(c) says "e.g. output-preserving": the strict
   output-preserving gain is `c = 1`, which item 1 shows is a structural null, so the derived gain here is
   threshold-placing instead (open question Q3).
5. **Dale sign (d).** In the percept path a unit's Dale sign is its placement triple `(depth, layer, sign)` assigned at
   birth (neurogenesis_engine.py:725-734, growth/placement.py:191). A copy's placement is the SOURCE's triple, copied,
   never drawn; a random-born unit keeps today's `place(...)` draw. Disclosed: in NGSNN the sign is a lake label, not a
   compute constraint on `W` (W is mixed-sign); D9 neither adds nor removes that gap.
6. **One-time guarantee (a), and how it is enforced.** The copy is materialized once, inside `draw_and_score`, as a
   new tensor from a snapshot of the source row. After admission nothing maps a copy back to its source except the
   provenance record, which only persistence, restore and the report read. Enforced by tests T4-T6 (section 7):
   behavioural (perturbing or pruning the source after admission leaves the copy's row byte-identical through the next
   fit, beta solve and prune), static (an AST census: `rescaled_copy` called only from `draw_and_score` and the two
   Net2Net sites; the provenance fields read by no learning-verb function), and a planted "tied" variant that recomputes
   the copy from its source each fit, which must fail the behavioural test. A `GRADIENT_CLAIM` entry declares
   `rescaled_copy` as `NOT_A_RULE` (structural init, the `add_unit_gradmax` precedent, function_preserving_growth.py:51).

## 3. Provenance (b): lake record and fields

The percept grower's lake record is the `_T_GROWTH` blob written by `Brain._flush_growth` (brain.py:5160) through
`substrate.home.save_growth(neuro.growth_state_bytes())` (neurogenesis_engine.py:849-918, an npz). Fields are added as
OPTIONAL arrays under the file's own additive contract (no `GROWTH_FORMAT` bump, the placement precedent at :863-867):
- `unit_uid` (int64, per unit): a stable id minted monotonically by the engine at admission, with `next_uid` (int64).
  Needed because a unit's row index changes under prune (`last_keep`, ng_snn.py:364; neurogenesis_engine.py:744-746),
  so "source column id" must not be an index. Old blobs restore with `unit_uid = arange(n_units)`.
- `copy_src_uid` (int64, per unit): the source's `unit_uid`; `-1` = random-born.
- `copy_scale` (float64, per unit): `c_p`; `0.0` = random-born (a copy always has `c > 0`).
All three follow the survivors through prune exactly as placement does (:744-746) and round-trip through
`restore_growth_state` (:937). A missing or length-mismatched array on a NEW blob is refused, never defaulted.
A `copy_src_uid` may name a source that a later prune removed: the uid is never reused, so the reference stays
unambiguous, and the source's own record survives in earlier `_T_GROWTH` blobs (P4d: a prune removes a unit from the
active network, never its lake record). A dangling uid is legal and is not resolved by any live code.

## 4. P3 runtime-use check (D-351 method)

Throwaway brain only: a scratch `NORD_HOME` under the row folder, `require_isolated_home` / `assert_not_live_home`
asserted before construction (the `SHOWCASE-EXP\brain\brain_run.py` pattern), `.venv-lake` 3.14t, CPU,
`make_brain(seed=0)`, 800 `tick()` calls with nights (the D-351 window). A `sys.setprofile` counter (per-thread via
`threading.setprofile`) counts calls into `candidate_lifecycle.draw_and_score`, `candidate_lifecycle.rescaled_copy`
and `reservoir/criticality_regulator.py`.
- **Known positive:** `criticality_regulator` calls > 0 AND `draw_and_score` calls > 0 (the incumbent fires in the
  window). If `draw_and_score` is 0, the window is doubled (1600, 3200, cap 6400 ticks) before any reading; a cap with
  0 incumbent calls means the grower does not run in this window and the P3 check is reported BLOCKED, not passed.
- **What must be observed for "wired + charged":** `rescaled_copy` calls > 0; at least one unit with
  `copy_src_uid >= 0` in the `_T_GROWTH` record read back from the throwaway home by a second process; and the neuter
  A/B: the same seed with copies disabled (K forced 0) must produce a different `growth_fingerprint`
  (neurogenesis_engine.py:1135). Zero copies ADMITTED (only drawn) is reported as "reachable, not charged".

## 5. P8: reds, controls, attribution, divergence, null scale

**Reachable reds (each a test that must fail on the planted input, recorded before the build):**
- R1 copy-without-rescale (`c = 1`): the copy's Eq. 6 projection equals the closed form `gamma_p * beta_pq` of 2.1
  (asserted to float tolerance on `ng_snn._make_task`, ng_snn.py:661), and its score equals the closed-form bound. The
  admission count under c = 1 is NOT the red (a near-zero copy can still win a block where nothing passes); it is
  reported in the C3-ii arm.
- R2 source read after admission (the "tied" variant): T4 fails.
- R3 constant rescale (`c = 0.5`, the Net2Net constant): the P1 test fails (c must change when the error rows'
  drive changes, two constructed residuals giving two different c).
- R4 sign flip / non-finite: `rescaled_copy(.., c <= 0 | nan)` must raise; a copy with a placement sign different from
  its source's must be refused at restore.
- R5 provenance missing: a new blob without `copy_src_uid` must be refused at restore.

**Controls that are not the method (same seed, same stream, same ticks):**
- C1 random-init twin = today's grower (K = 0), the incumbent.
- C2 growth-OFF twin, presized at the same neuron budget (P4d): a fixed random pool of size = the copy arm's final
  `n_units`, drawn once at the first refit, `beta`-only thereafter.
- C3 attribution neuters: (i) random source (copy a uniformly drawn admitted unit, same derived c), isolates source
  selection; (ii) `c = 1` (R1 as an arm), isolates the rescale.

**Divergence test (D-351 caveat), held-out rows only, fixed now.** For each ADMITTED copy at the final refit, on the
engine's held-out slice (never fit): `D = 1 - R^2` of regressing the copy's rate column on `[1, source rate column]`;
also reported, not decisive: the fraction of held-out rows whose first-spike step differs (closed form for the
constant-current LIF, `V_t = A(1-(1-lam)^t)`). **Bar, derived in the same run:** the 5th percentile of the same `D`
between each random-born admitted unit in C1 and its most similar other admitted unit (the distinctness random units
have from their nearest neighbour). **Divergence fails** if, on a majority of the seeds run, the median copy `D` is
below that bar. Basis: the 5th percentile is a conventional lower quantile, disclosed (it asks only that a copy be as
distinct from its source as all but the 5% least distinct random neighbours); the `1e-6` duplicate floor is float32
rate-column noise headroom (rates are counts/T, exact multiples of 1/15, so an exact copy gives `D = 0` up to the
regression's rounding). Disclosed: rate columns are quantized to T + 1 = 16 levels (ng_snn.py:320), which bounds how far
any rescaled copy can move `R^2`.
Instrument positive controls before the verdict counts (both must hold, else the instrument is reported BROKEN and no
divergence verdict is taken, so the delete rule cannot fire on the instrument): a planted exact copy (c = 1) reads
`D < 1e-6` (reachable FAIL); a constructed maximal-shift copy, c placing its threshold at the source's held-out drive
extreme (the 90th percentile of `A` over held-out rows), reads above the bar (reachable PASS). A random pair reads
above the bar.
**"No divergence -> delete" (written before data):** if divergence fails, D9 leaves the live path at once (K = 0),
and its code is deleted. If the failure is structural (median copy `D < 1e-6`, exact duplicates) the deletion is
immediate (P8 amendment item 4). Otherwise the deletion waits for the ONE 10x re-test the P8 null-scale amendment
requires, on the axis named below, with a `dormancy_gate.EXEMPT` `scale-retest` entry in between.

**Success (engine-level, section 0):** E1 copy minus C1 > 0 OR E2 copy minus C1 < 0 at the sequential boundary
(Holm over the two endpoints), AND the other endpoint not worse past its non-inferiority margin (E1: -0.01 abs; E2:
+10% units), AND divergence passes, AND copy beats C2. A copy arm that does not beat C2 (growth-OFF at matched budget)
is a null for the grower itself and is reported as such.

**Null scale (P8 amendment item 1):** axis = **units** (a capacity-init mechanism). `NULL-RECORD:` line = units the
method acted on (copies admitted, total units), ticks per run, seeds, mde (one-sided .05, power .8), re-test state.
10x re-test = 10x the median final `n_units`, obtained by a 10x larger stream buffer (`buffer_cap`) on the same task.
**Measured harm** (E1 below C1 past -0.01 abs, or E2 above C1 past +10%, at a crossing boundary) deletes without a
re-test.

## 6. Sample size (P1)

- **Measured SD:** none exists for E1/E2 under paired copy-vs-random seeds. **Pilot (pre-registered, phase 2 step 1):**
  10 paired seeds (engine seeds 0-9, stream `SyntheticPerceptStream(seed=7+s)`, neurogenesis_engine.py:126), all four
  arms (D9, C1, C2, C3-i), CPU. 10 is the pilot count because a paired SD from n = 10 has a 95% CI of about
  [0.69, 1.83] x SD, i.e. the target is not overstated by more than ~1.8x; the pilot seeds are NOT reused in the
  campaign. Ticks per run: until the engine's growth gate closes, cap 8000 ticks (the run length is the engine's own
  stop, recorded per seed).
- **Effect the claim needs:** E1 +0.02 absolute held-out accuracy, E2 -15% units. Basis: ng_snn.py:499-506, where the
  project already judged "a 3-5x smaller model for 1-2 points" a meaningful growth trade; a second init path must at
  least buy one such point or a comparable unit saving.
- **Target:** paired one-sided t at alpha .025 per endpoint (Holm over E1, E2 from one-sided .05), power .8, from the
  pilot SD: `n = ((z_.975 + z_.8) * SD / effect)^2`, rounded up.
- **Sequential design:** looks at 1/3, 2/3, 3/3 of the target (seed blocks), Lan-DeMets O'Brien-Fleming spending,
  non-binding futility only at the 3/3 look (where the mde is at or below the claimed effect, P1 amendment item 2),
  hard cap = target x the design's inflation factor (taken from the simulation, not assumed). Simulation guard before
  the campaign: planted null keeps the one-sided FPR <= .05; planted effect of the claimed size crosses with power
  >= .8. A cap reached without a crossing reports the mde and is INCONCLUSIVE unless mde <= the claimed effect.
- **Divergence verdict** is per run on the same seeds (majority rule above), not a separate campaign.

## 7. TDD tests (written first; the red each proves)

File `tests/test_copy_rescale_init.py` (new), plus edits to `tests/test_candidate_lifecycle.py` if its pin moves.
- T1 `rescaled_copy` returns a new tensor equal to `c*w`, `c*b`; refuses `c <= 0`, nan, inf (R4).
- T2 derived c: two constructed residuals with different error-row drives give different c; a module whose c is the
  constant 0.5 fails (R3); no error row with A > 0 -> no copy, slot stays random.
- T3 byte-identity at K = 0: with zero admitted units `draw_and_score` returns the same pool, and the generator ends at
  the same position, as the incumbent (RNG stream unchanged).
- T4 one-time, behavioural: admit a copy, then perturb the source row / prune the source, run the next grow-on-top
  fit, beta solve and prune -> copy row byte-identical. The planted tied variant fails it (R2).
- T5 one-time, static: AST census over src -> `rescaled_copy` callers == {draw_and_score, the two Net2Net sites};
  `copy_src_uid`/`copy_scale` readers contain no learning-verb function; a planted reader in a temp module reds it.
- T6 R1: on `_make_task`, a `c = 1` copy's projection `S^T E` equals `gamma_p * beta_p` and its Eq. 6 score equals
  the closed-form bound (2.1); a planted `beta` solve without the ridge term must change the asserted value.
- T7 provenance: `growth_state_bytes` -> `restore_growth_state` round-trips `unit_uid`, `copy_src_uid`, `copy_scale`
  through a prune; an old blob restores with uids `arange(n)` and no copies; a new blob missing the arrays is refused
  (R5).
- T8 Dale: a copy's placement triple equals its source's; a mismatched restore is refused.
- T9 divergence instrument positive controls: exact copy `D < 1e-6` (reachable FAIL); maximal-shift copy above the
  bar (reachable PASS); random pair above the bar. If the PASS control cannot clear the bar, the instrument is broken.
- T10 GRADIENT_CLAIM: `gates/gradient_claim_gate.py` classifies `rescaled_copy` as NOT_A_RULE (no red from the census).

## 8. Raising-ambition record

- **Axis:** where a grown unit's input weights come from.
- **Rungs:** (1) random draw (today); (2) copy one live unit with a derived gain (this row); (3) a residual-directed
  synthesized direction (input-residual correlation, the GradMax/eligibility family).
- **Pick: rung 2.** **Rung above excluded by:** P2, the rung-3 family already exists twice off the live path
  (`_eligibility_seed`, `trace_train`) with its P2 question open (growth_loop.py:359), and D-351 ruled only on
  copy-and-rescale; building rung 3 here would add an unruled third seed mechanism.
- **Outside judge:** g5-reviewer (GO) and the policy-enforcer lane (AGREE), per D-352.

## 9. Expected files, runs, blockers, pre-mortem

**Files (phase 2):** `src/snn_data_lake/growth/candidate_lifecycle.py` (`rescaled_copy`, `draw_and_score` copy slots,
GRADIENT_CLAIM; the `draw_and_score` signature gains the admitted `W, b` and the per-row residual, which `fit` holds as
locals); `growth/ng_snn.py` (the call at :545 passes `W, b, E`; `fit` exposes `last_prov` for the admitted block);
`growth/neurogenesis_engine.py` (`_refit` placement inheritance, `unit_uid`/`next_uid`, the three provenance arrays in
`growth_state_bytes`/`restore_growth_state`); `growth/function_preserving_growth.py:139` and the growable_readout split
(call the primitive, c = 1); `tests/test_copy_rescale_init.py`; the experiment harness and evidence in
`lanes\tickets\DESIGN-ROWS-1106\D9\` only.
**Runs:** all CPU. P3 check ~2-8 min (118 s per 800 ticks measured by D-351). Pilot 10 seeds x 4 arms, per-run time
unmeasured (estimate 1-5 min, engine only); campaign size from the pilot. Peak RAM: the engine's buffer (`buffer_cap`
1000 x 64 floats) is small; the throwaway brain is the peak (to be measured, reported). No GPU job.
**Blockers / collisions:** (i) D7 edits `candidate_lifecycle.py` too (`prune_unearned`/`heldout_prune` scoring): serial
merge by the integrator, D9 touches only `draw_and_score` (body and signature) and adds `rescaled_copy` in that file,
plus the one `draw_and_score` call in ng_snn.py:545; (ii) `tests/test_candidate_lifecycle.py`
pins a fingerprint at seed 9000 (candidate_lifecycle.py:267): if K > 0 changes it, the re-pin is its own record with the
before/after values; (iii) the latency path has no grown-source binding (Q1); (iv) D-20b lock re-checked before every
python call.
**Pre-mortem:** (1) copies are drawn but never admitted (random beats them on Eq. 6) -> P3 "reachable, not charged",
delete per 5; (2) copies admitted but near-duplicates -> divergence fails, delete per 5; (3) the 800-tick window never
refits -> P3 BLOCKED, window doubled to its cap; (4) the pilot SD makes the target exceed the cap budget -> one-shot
INCONCLUSIVE reported, no claim; (5) a reviewer rules the mixed pool additive under P2 -> fallback is the pure-replace
arm (all pool slots copies once L >= t_cand*len(lambdas)), pre-registered here as the only allowed change.

## Open questions for orchestrator / reviewer

- Q1: the GrownUnit/latency path (D-351's cited caveat) has no live source and no random init in src. Confirm D9 is
  scoped to the live percept grower, and the latency-path copy is not built until a grown-source binding exists (P3).
- Q2: is "random draw kept as bootstrap and pool remainder inside the one `draw_and_score`" an acceptable P2 merge, or
  must D9 be pure-replace?
- Q3: D-351(c) suggests an output-preserving gain; that gain is c = 1, a structural null here (section 2.1). Accept the
  threshold-placing derived gain?
- Q4: `unit_uid` is new state in the `_T_GROWTH` record (needed for a stable source id); confirm it belongs to D9 and not
  to a separate provenance row.

## Amendment A1 (2026-11-06, g5-builder-2 D9 agent; reviewer-4 #8610 + D-362; before any code or data)

Append-only. The 25,911 bytes above (sha256 prefix 2fcf2f11d528) are unchanged. Where this block and the text above
disagree, this block governs. No code has been written and no data taken.

### A1.B1 The e-prop transport gate (blocking)

- Gate: `src/snn_data_lake/gates/eprop_transport_gate.py`. Its adopted width is W4 ("a transposed WEIGHT whose value
  reaches a WEIGHT UPDATE, within one function", :24-27), applying POLICIES' test "THE DISTINGUISHING TEST IS WHAT THE
  TRANSPOSE FEEDS" (:18-23). T10 (GRADIENT_CLAIM) is a different gate and stays as well.
- **Ruling, written before data:** the D9 copy is NOT a learning-signal route. `rescaled_copy` reads one forward row
  `W[p]`, `b[p]` once, scales it by a positive scalar, and the result becomes a NEW candidate row that feeds only an
  activation (`A = X @ W'^T + b'`, ng_snn.py:309) and Eq. 6 selection. No error is carried through any weight into any
  weight update: the residual `E` enters only as per-row weights `r_i` that choose WHICH source and WHICH rows set `c`.
  It never multiplies a transposed weight. After admission, the only learner is the analytical `beta` solve
  (ng_snn.py:556), which reads activities `S`, not `W`. D-351's own wording applies: "A one-time copy at construction
  is not a learning-signal path." Disclosed blind spot (the gate's own, :44-56): W4 cannot see transposition by
  indexing, so this ruling rests on the code review and on T4/T5 (one-time tests), not on the gate alone.
- **Before/after count commitment:** phase 2 runs `python -m snn_data_lake.gates.eprop_transport_gate` (report) and
  `--assert` on the base 2f5a9c22 worktree state BEFORE the first src edit, and again on the D9 head. The W4 governed
  findings must be equal (expected 0 -> 0), and the W1/W2 allowlist counts are recorded both times. Any delta is
  listed per site. A W4 increase is a red that stops the row; it is not fixed by an allowlist entry.

### A1.B2 D-351 (a)-(d) verbatim, the D-362 amendment verbatim, and the withdrawal (blocking)

Source: `D:\AI-project\lanes\DELEGATED-DECISIONS-1028.md`, section "## D-351 (2026-11-06, orchestrator) Design study:
runtime-use check of 3 modules; ruling on idea 9", verbatim:

    - Conditions:
      (a) the copy is one-time at growth; no later learning step reads the source column's weights, else it becomes transport in the e-prop sense;
      (b) the lake record carries provenance (source column id + rescale factor), per P4d provenance;
      (c) the rescale factor is derived (output preserved), not a constant (P1);
      (d) Dale sign comes from the source.

Source: same file, section "## D-362 (2026-11-06, orchestrator) Rulings on g5-reviewer-4's first ARC7 round
(#8608-#8614)", verbatim:

    - D9 Q3: AMEND D-351(c). The binding part is "the rescale is DERIVED, not a constant (P1)". "Output-preserving" came from the source idea (SpikingBrain) and cannot hold in a latency code anyway. New (c): the gain is derived from the source unit and the threshold it is placed against, with its derivation disclosed. Output preservation is NOT required, and the row must not claim it. The held-out divergence test and "no divergence -> delete" stay.

**Withdrawn:** the paraphrase "e.g. output-preserving" (section 2.4 and Q3 above) and the phrase "the same hyperplane,
its firing threshold moved" (section 2.4). Correct statement: the copy has the same ZERO set `{A = 0}` as its source but a
DIFFERENT firing set `{A >= v_th / c}`. It is NOT output-preserving, and D9 claims no output preservation anywhere.

**The gain's derivation (D-362 (c)), disclosed:** `c_p = v_th / A_q`. The source unit `p` supplies `A[i,p]`, its own
constant drive on the scoring rows. The threshold it is placed against is the pool's `v_th` (ng_snn.py:236), the
same value at which `_rates` fires (:317). `A_q` = the median of `A[i,p]` over the error rows (`r_i >= median(r)`) with
`A[i,p] > 0`. The copy's firing boundary therefore lands at the error region's median source drive. There is no tuned
constant: the two medians are the scale-free split, disclosed as a convention in section 2.4. `c_p` is refused (slot
stays random) when no error row has `A > 0`. The section 2.1 argument (a `c = 1` copy is a structural null, by
`S^T E = Gamma beta`, ng_snn.py:328-334) stands and is why `c != 1` is required.

### A1.B3 Marker that makes a blob "new" so R5/T7 can red (blocking)

`GROWTH_FORMAT` is NOT bumped: `restore_growth_state` refuses on any tag mismatch (neurogenesis_engine.py:952), so a bump
would make every existing `_T_GROWTH` record unrestorable (the :863-867 rationale), which is restart amnesia (P4b).
Instead every blob that D9's writer emits carries a scalar array **`prov_fmt = "ngsnn.prov.v1"`**. Rules:
- `prov_fmt` absent -> a pre-D9 blob: restore with `unit_uid = arange(n_units)`, `next_uid = n_units`,
  `copy_src_uid = -1`, `copy_scale = 0.0` (all random-born).
- `prov_fmt == "ngsnn.prov.v1"` -> `unit_uid`, `next_uid`, `copy_src_uid`, `copy_scale` must all be present with
  length `n_units` (`next_uid` scalar). Any missing or length-mismatched array is refused: the engine is left exactly as
  it was, the :940-945 contract.
- `prov_fmt` present with any other value -> refused.
R5 / T7 now red reachably: a blob written by `growth_state_bytes` and then stripped of `copy_src_uid` keeps `prov_fmt`
and must be refused. T7 also asserts that `growth_state_bytes` always writes `prov_fmt` together with all four arrays.

### A1.N Non-blocking notes, each answered

1. **duplicate_unit reachability, corrected.** It IS reached at every brain birth: brain.py:582-586 (`census(seed=...)`,
   inside `try`) -> `faculties/self_improvement_suite.py::_rung_growth` (:178, call at :187 `duplicate_unit(0,
   factor=0.5)`). That is a reduced-scale liveness diagnostic, so this is reachability, not charge. "Not imported by
   brain/engine" in the section 1 table is withdrawn.
2. **growable_readout split, restated.** It picks the parent by fan-out L2 norm (readout/growable_readout.py:296) and
   seeds `W1[p] + N(0, std1)` noise (:320-326) with a (1, 0) out-split, then trains with Adam. It is not a `c = 1` copy.
3. **P2 merge, restated, and D9's deletion isolated.** The "one shared primitive" merge in section 1 is withdrawn.
   The three sites do different jobs: D9 seeds a new candidate feature by a derived gain; `duplicate_unit` widens
   function-preservingly by its proven `c = 1` copy and x0.5 split; growable_readout widens a trained readout with a
   noisy (1, 0) split. They share no more than one clone expression. So D9 adds `rescaled_copy` in
   `candidate_lifecycle.py` used only by `draw_and_score`, and `function_preserving_growth.py` and `growable_readout.py`
   are NOT edited. Each site gets a `# distinct-from:` line naming the other two and the job difference. Deleting D9
   removes only `rescaled_copy`, the copy slots in `draw_and_score`, the provenance threading and its tests. It
   removes nothing another site calls. T5's allowed-caller set becomes `{draw_and_score}`.
4. **Divergence is distinctness at birth only.** `w_in`/`W` is frozen after admission and `c` is one scalar, so a
   copy is a fixed monotone function of its source's projection for its whole life. No learning can make it diverge
   later. The section 5 test therefore measures distinctness at birth, read on held-out rows at the final refit. It is
   not divergence through learning, and no claim of later divergence is made.
5. **Absolute divergence floor added.** The bar becomes `max(C1's nearest-neighbour 5th percentile, 0.05)`. Basis:
   0.05 = at least 5% of the copy's held-out rate variance unexplained by an affine function of its source. It is a
   disclosed convention, the same 5% level as the quantile, so the bar cannot collapse toward 0 when C1's random units
   happen to be near-collinear. The instrument controls of section 5 (exact copy FAIL, maximal-shift PASS) are judged
   against this combined bar.
6. **10x re-test must reach 10x units.** A re-test counts only if its median final `n_units` is at least 10x the
   original run's median. Growth self-limits, so `buffer_cap` is raised in steps of 10x until that is reached, up to
   100x. If 10x units is still not reached, the re-test is recorded `SCALE-NOT-REACHED`, item 2's deletion is NOT
   licensed by it, and the disposition goes to the reviewer and owner with the record (D9 stays off the live path
   meanwhile, under the `scale-retest` entry).
7. **Provenance index -> uid mapping, and the best_L cut.** Inside `fit`, provenance is kept per admitted row as
   `(src_row, c)` with `src_row` an index into that fit's current `W`. That index is stable within the fit, because
   `fit` only appends (ng_snn.py:553) until the rollback. Same-fit sources have no uid yet. After `fit` returns, the
   engine (1) cuts provenance to the rows that survived the `best_L` rollback (ng_snn.py:585-586; a copy's source
   always has a smaller row index, so a cut never orphans a surviving copy's in-fit source), (2) mints uids for the new
   tail rows in row order (`next_uid` monotone, the same point where placement is extended, neurogenesis_engine.py:
   724-734), (3) resolves each `src_row` to the uid at that post-fit row, and (4) slices
   `unit_uid`/`copy_src_uid`/`copy_scale` through `prune_unearned`'s `last_keep` exactly as placement is sliced (:744-746).
   T7 covers a copy whose source was admitted in the same fit and a copy whose source is pruned later.
8. **persist=True for the P3 read-back.** The P3 brain is `make_brain(seed=0, persist=True)` with `NORD_PERSIST` unset
   (not `0`) and `NORD_HOME` set to the throwaway dir, asserted before construction. `_flush_growth` writes only under
   `self._persist` (brain.py:5184). The read-back is by a second process from that throwaway home.
9. **Grower exceptions are swallowed** (`try: self.grower.tick() except Exception: pass`, brain.py:3370-3373). Call
   counts alone could therefore pass while every refit raises. Decisive P3 evidence stays (i) at least one
   `copy_src_uid >= 0` in the read-back `_T_GROWTH` record and (ii) the K=0 neuter changing `growth_fingerprint`. In
   addition, the harness (row folder only, no src edit) wraps `Grower.tick` in the throwaway process to count raised
   exceptions. Any count > 0 is reported, and a run with exceptions on every refit is P3 BLOCKED.
10. **Constants declared.**
    - Effect sizes. The section 6 basis (ng_snn.py:499-506) is withdrawn as a derivation: it describes a different
      trade-off. E1 +0.02 absolute and E2 -15% units are now declared as decision thresholds, a disclosed session call:
      the smallest gain that would justify a second candidate source inside the one grower. They are not measured
      quantities. If the reviewer or enforcer rejects them, the pilot reports the mde at its SD and the owner sets the
      effect.
    - Non-inferiority margins. They are half the claimed effects (a disclosed convention): E1 -0.01 absolute (=
      0.02/2), and E2 +7.5% units (= 15%/2). The +7.5% replaces the +10% in section 5 and is also the harm bar.
    - Tick cap. 8000 ticks = 10x the D-351 800-tick window. At `refit_every = 20` (neurogenesis_engine.py:386) that is
      up to 400 refit opportunities. A seed that hits the cap with the growth gate still open is recorded `CAP` and
      scored at its last refit.
    - Maximal-shift control. Its "90th percentile" (section 5) is a disclosed convention: an extreme that still lies
      inside the held-out drive range.
11. **Forward commitment for the latency path.** If a GrownUnit grown-source binding is ever wired (the
    `CanonicalGrowthAdapter._MISSING` item "actual grown-source/admission binding"), its unit init uses the SAME
    copy-and-rescale. The gain is derived against the source's own threshold: `c = threshold / median drive at the
    window end over the unsolved items`, the latency analogue of A1.B2. The Dale `sign` field is copied from the
    source, and the provenance fields are added to the birth row with `origin` kept `"born"`, so the `GrownReturnPort`
    and `_g9_apply_source` equality checks are not broken by a new origin value. It owes its own amendment with its own
    divergence test on first-spike latency before it is built. Until that binding exists nothing is built there (P3).
12. **Line cite, checked, not changed.** `git.exe show 2f5a9c22:src/snn_data_lake/growth/candidate_lifecycle.py`
    puts `Wp = ...torch.rand(P, d...` at line 50 and `bp = ...torch.rand(P...` at line 51. The worktree file read the
    same. The section 1 cite `:50-51` is therefore correct at the base. The reviewer's `:48-49` does not match this
    ref, and is flagged back for the reviewer to re-check.

## Amendment A2 (2026-11-06, D9 agent; reviewer-4 #8659; before any code or data)

Append-only. The 38,748 bytes above (sha256 prefix ab04a9254c84) are unchanged. Where this block and the text above
disagree, this block governs. No code has been written and no data taken.

### A2.C1 The transport-gate commitment, restated against what the gate prints (blocking)

**Withdrawn from A1.B1:** "the W1/W2 allowlist counts are recorded both times". W1 = 82 and W2 = 36 are docstring
constants (eprop_transport_gate.py:31-32), and `main()` does not print them. Also withdrawn: "W4 cannot see
transposition by indexing". `index_swaps_in` (the INDEX-SWAP rule, :338) now covers the reversed-index-pair spelling.
The gate's own printed blind spot (single-row indexing, `w2i = W2[a]`, :1244-1249) still stands, and so T4/T5 stay.

**Commitment.** Phase 2 runs `python -m snn_data_lake.gates.eprop_transport_gate --assert` at two points: once on the
worktree at base 2f5a9c22 before the first src edit, and once on the D9 head. Both full outputs are saved verbatim to
the row folder. Equality is required on these printed counts:
- the summary line `GOVERNED: n   UNGOVERNED: n   EXEMPT: n   SWAP gov/ung: n/n` (:1236-1239);
- `RUST findings: n` (:1272) and the RUST status line;
- the STALE EXEMPT section (empty before, empty after);
- `W6 governed/ungoverned/root: a/b/c` (:1207-1212). W6 is report-only in the gate, but it is BINDING for D9: W6 keys
  on an error times a forward weight, which is exactly the residual-selection risk in `draw_and_score`.
**Any rise** in GOVERNED, SWAP gov, RUST findings, STALE EXEMPT or any W6 count, or a new line in any section that
names `candidate_lifecycle`, `ng_snn` or `neurogenesis_engine`, stops the row. It is not fixed by an exemption or an
allowlist entry. A fall is listed per site and explained. The exit code must be 0 at both points; "gate OK" is
necessary, and the count equality is what this row commits to.

### A2.C2 Effect sizes: the fallback is deleted, and the owner rules before the pilot (blocking)

**Deleted from A1.N10:** "If the reviewer or enforcer rejects them, the pilot reports the mde at its SD and the owner
sets the effect." No effect size is set, changed or proposed after any pilot or campaign data exist.

E1 +0.02 absolute held-out accuracy and E2 -15% units stay the pre-registered effects. They are a session decision
threshold: the smallest gain that justifies a second candidate source inside the one grower. They are not derived
from an engine measurement, because none exists for this contrast. The question therefore goes to the owner, through
the orchestrator, **BEFORE the pilot runs**: "Accept E1 +0.02 / E2 -15% as D9's claimed effects?" The owner's yes, or
the owner's own numbers, is recorded here as a dated amendment. Until that ruling exists, no pilot seed is run. Only
the instrument and unit tests of section 7 and the P3 runtime check, which estimate no effect, may proceed. The
non-inferiority margins stay at half the ruled effects (A1.N10) and move with the ruling, which is fixed before data.

### A2.N Non-blocking notes

1. **c is unbounded as A_q -> 0 (saturation).** No numeric cap is added, because no measured basis exists and a cap
   would be an untested constant (P1). Instead, three existing or registered refusals bound it:
   - `A_q > 0` strictly, and `c` must be finite (T1, R4), so `c` is never infinite or negative.
   - A copy whose rate column saturates to a constant on the scoring rows is excluded by the incumbent L3 exact-equality
     rule in `draw_and_score` (candidate_lifecycle.py:58-64: `zero_var` once any unit exists, `dead` always). It cannot
     be admitted.
   - A partially saturated copy is an ordinary candidate that Eq. 6 scores like any other.
   The P3 and pilot outputs report the distribution of admitted `c` (min, median, max) so that a saturation pattern is
   visible. T2 gains one case: as `A_q -> 0+`, `c` stays finite and the saturated copy is excluded by L3.
2. **T7 through the lake's delta chain.** T7's provenance round-trip runs through `substrate.home.save_growth`
   (home.py:1426) and `load_growth` (:1685) in a throwaway home, not only through the raw blob. That path covers the
   per-member delta packing (`_growth_members`/`_growth_pack`/`_growth_apply`, :265-359). The test writes two
   successive blobs, where the second changes only `copy_src_uid`/`unit_uid` after a prune, and asserts the loaded
   state equals the second blob, member by member. The R5 refusal (a stripped `copy_src_uid` with `prov_fmt` present)
   is also asserted after a `save_growth`/`load_growth` cycle.
3. **0.05 divergence floor:** accepted as written in A1.N5. No change.

## Amendment A3 (2026-11-06, g5-builder-2; orchestrator D-368; before any data; prefix 43,451 B = 18bdca6acd6a unchanged)
- Effect sizes FIXED, recorded as "orchestrator call D-368, under delegation" (NOT owner words): E1 smallest effect of
  interest +0.02 held-out accuracy; E2 smallest effect of interest -15 % units-to-floors. They are never revised after
  pilot data. A2's "put to the OWNER before the pilot / no pilot seed until the owner rules" is SUPERSEDED: D-368
  settles them; the pilot measures only the SD, and the seed counts come from that measured SD for these fixed effects.

## Amendment A4 (2026-11-06, D9 agent; #8730; before any code or data)

Written 2026-11-06 18:14 -0600. Append-only: the 44,046 B prefix (sha256 13c10625544a, which contains A3 = D-368) is
unchanged. Where this block and the text above disagree, this block governs. No code has been written and no data
taken; the worktree diff against 2f5a9c22 is empty.

### A4.C1 Residual-dependent gain: needs an orchestrator D-row before data

`A_q` is a median over the error rows (`r_i >= median(r)`), so the copy's gain depends on the residual. A1.B1's
ruling that this is not a learning-signal route is the builder's own ruling. D-351 ruled on a one-time copy, and D-362
on a gain "derived from the source unit and the threshold it is placed against". Neither names a residual-dependent
gain. So:
- The question goes to the orchestrator for a D-row before ANY data: "Does a one-time gain computed from the source's
  drive on residual-selected rows stay inside D-351/D-362, and is it not e-prop transport?"
- **Fallback, fixed now:** without that D-row by the first data run, `A_q` = the median of `A[i,p]` over ALL scoring
  rows with `A[i,p] > 0`. The residual then enters D9 only through source SELECTION (`a_p`, section 2.2). Under the
  fallback, that selection is put to the same D-row; if the D-row says no to residual use at all, the source is
  instead the admitted unit with the largest mean rate over all scoring rows. Whichever form governs is recorded in
  the result. The tests are unchanged in kind (T2's planted constant still reds).

### A4.C2 Transport-gate equality is regression-only, plus a planted red (blocking before build)

- **Citation fix.** The transport-gate commitment answers reviewer-4 #8659 (A2.C1). #8672 is the effect-size request
  (answered by A3 / D-368).
- **Stated plainly.** The A2.C1 count equality is REGRESSION PROTECTION ONLY. D9 reads its source as a single row
  `W[p]`, which is the gate's own printed blind spot (eprop_transport_gate.py:1244-1249, "SINGLE-ROW INDEXING ...
  neither rule here catches that spelling"). So 0 -> 0 there is not evidence about D9. D-351(a) and the not-transport
  ruling rest on T4 (behavioural, with the planted "tied" fail) and T5 (AST census, allowed callers
  `{draw_and_score}`), and on the C1 D-row.
- **Reachable red for the binding W6 count, added.** In phase 2, before the build, a planted fixture module is
  written to a TEMP directory, never under src. The fixture contains a function that multiplies an error-named value
  by a forward-weight-named single row (`err * W[p]`, the spelling W6 keys on). The gate's W6 scan is run with that
  directory as an extra root (`scan_signals(extra_roots=[tmp])`, the same mechanism `main()` uses for `training/`,
  eprop_transport_gate.py:1200-1201). The W6 count must rise by at least 1 against the same run without the fixture.
  If it does not rise, the W6 equality is recorded as having NO reachable red, and it is dropped as evidence for D9
  (it stays as regression output only). The fixture and both outputs are saved in the row folder.

### A4.C3 P2: copy is the ONLY init whenever a source exists (blocking before build)

Q2 has no recorded ruling, so the enforcer's bound governs from now on. It replaces the "random remainder" design in
section 1, section 2.3 and pre-mortem item 5:
- **Random init survives only where no source exists:** when the engine has zero admitted units, i.e. a cold start
  (first growth, or a width-mismatch cold start, ng_snn.py:470-479). That is `draw_and_score` exactly as today.
- **Whenever L >= 1, the pool is copies only.** Each admitted unit with a valid gain gives one candidate, in source
  order (by `a_p`, or by the A4.C1 fallback). The pool is capped at `len(lambdas) * t_cand`, the incumbent's pool size,
  so the evaluation budget is never larger than C1's. No random draw is taken (the generator is not consumed). If no
  source yields a valid copy, the pool is empty and the block saturates (ng_snn.py:548, `if not keep: break`).
- **Search spend is disclosed per arm:** candidate evaluations per refit for D9 vs C1, so a budget difference is
  visible rather than hidden.
- **Both init branches are counted in the result:** units born from the random branch (cold start only) and units
  born from the copy branch, per seed and per refit.
- If an orchestrator D-row later permits a random remainder, it is a dated amendment before data, never after.

**Consequence, stated before data.** The engine calls `fit` with the default `delta = 1` (neurogenesis_engine.py:715;
ng_snn.py:392). A copy keeps its source's zero set `{A = 0}` (A1.B2). Under copy-only init after a cold start, every
later unit is therefore a gain variant of the hyperplane(s) admitted in the first block: at most `delta` distinct
directions (one, at the engine default) for the life of the substrate, until a prune empties it. A grower restricted
to threshold variants of one direction is expected to underfit against C1's fresh random directions. The builder's
pre-data prediction is therefore E1 HARM, or no effect, against C1. A harm past the pre-registered bar deletes D9
without a re-test (P8 amendment item 4). This prediction is written down so that a harm reading cannot be explained
after the fact. The orchestrator is told the same, in case it wants to rule on Q2 before the build.

### A4.C4 "Copy beats C2": test, alpha, margin (P1/P8)

Fixed-sequence gatekeeping (a hierarchical test, so it adds no family-wise error):
- It is tested only at the look where a primary endpoint (E1 or E2, Holm) crosses its boundary, on the same seeds
  reached at that look.
- Test: paired one-sided t on E1 (held-out accuracy), D9 minus C2 (the growth-OFF twin presized to D9's final
  `n_units`), alpha .05, superiority margin 0 (any positive difference).
- If it fails, D9 is reported as "not better than a fixed random pool of the same size". That is a null for the
  grower and blocks the success claim, even with the primary crossed.
- E2 is not tested against C2, because C2 does not grow (its unit count is set equal to D9's by construction).

### A4.C5 The scale-retest entry still expires (P8 amendment item 3)

A1.N6's `SCALE-NOT-REACHED` does not park the row. The `dormancy_gate.EXEMPT` `scale-retest` entry written for any D9
null carries `since=<the arc's base on origin/main>` and expires before the next pushed arc, exactly as P8 amendment
item 3 states. From then on every battery is red until either a RETEST-RECORD exists or a checked STRUCTURAL argument
is recorded. So the reviewer/owner disposition of a `SCALE-NOT-REACHED` re-test must land within that arc: deletion,
a structural record, or the owner's decision recorded as a D-row. No open-ended routing.

### A4.m Tidies (superseded text, consolidated)

1. **Section 9 file list.** `growth/function_preserving_growth.py:139` and the growable_readout split are removed
   (withdrawn by A1.N3). The phase-2 src files are `growth/candidate_lifecycle.py`, `growth/ng_snn.py`,
   `growth/neurogenesis_engine.py`, and `tests/test_copy_rescale_init.py`. Distinct-from comment lines are allowed in
   the two Net2Net files only if the write hook demands them; they are listed in the report.
2. **Section 2.6 / T5 allowed callers.** `rescaled_copy` is called only by `{draw_and_score}` (A1.N3), and this
   supersedes section 2.6.
3. **Section 5 non-inferiority / harm margin for E2.** +7.5% units (A1.N10), superseding +10%. E1's margin stays
   -0.01, which is half of D-368's +0.02.
4. **Pilot arms.** The pilot runs FIVE arms: D9, C1 random-init, C2 growth-OFF, C3-i random source, C3-ii `c = 1`.
   That is 10 paired seeds each, as in section 6.
5. **Clock times.** This block carries its writing time. The earlier blocks were written on 2026-11-06 before
   18:14 -0600; their exact times are not recoverable from this file and are not invented here.

## Amendment A5 (2026-11-06 ~19:5x CT, g5-builder-2; orchestrator D-379; BEFORE any code or data; prefix 51915 B = e546c7f9b284)
- C1 (D-379): NO residual-selected gain. A_q is taken over ALL rows (A4's stated fallback). Fitting the gain to
  residual-selected rows moves toward output preservation, which D-362(c) excludes.
- Q2 (D-379): build COPY-ONLY as GO'd. No random candidates in the pool beside copies (that would be a new, un-GO'd
  arm). Random init survives only at a cold start (A4 C3), unchanged.
- PRE-DATA PREDICTION (D-239; written before any D9 code or data, by the D9 agent, recorded here verbatim in substance):
  under the copy-only rule at the engine default of ONE new unit per block, every unit after the first block is a
  rescale of the first unit's input direction (each copy inherits its source's frozen w_in direction; only the scalar
  gain c differs). The grown set therefore spans ~one direction, and D9 is PREDICTED to HURT or do NOTHING on E1/E2
  relative to the random-init twin C1. The campaign tests this prediction; it does not get revised after data.
- NEW REPORTED DIAGNOSTIC (descriptive, decides nothing by itself): at every refit and at the final refit, the PAIRWISE
  COSINE of the admitted grown units' input directions (rows of W, the frozen w_in), reported as median |cos|, max
  |cos| and the count of pairs with |cos| >= 0.99, for the copy arm AND the random-init twin C1 on the same seeds.
  COLLAPSE is CONFIRMED (fixed now) iff, at the final refit, the copy arm's median pairwise |cos| >= 0.90 on a majority
  of the seeds run AND exceeds C1's median on those seeds.
- Disposition (D-379): on a HARM or a NULL, D9 is DELETED (P8; a harm without re-test; a null after the P8-amendment
  route already registered). A MIXED pool (copies + random candidates) may become a LATER, separately registered row
  ONLY IF the cosine diagnostic confirms the collapse; otherwise no mixed-pool row follows from D9.
- This text needs reviewer-4's and the enforcer's acknowledgement before the build.

## Amendment A6 (2026-11-06 20:56 CT, D9 agent; D-389; before any code or data)

Written 2026-11-06 20:56:42 CST (-0600). Append-only: the 53,954 B prefix (sha256 4917900cdc58) is unchanged. Where
this block and the text above disagree, this block governs. No D9 src code exists. The only run is the structural
probe below. It used no seeds, no campaign and no engine ticks, and it wrote nothing outside the row folder.

### A6.1 The structural argument (D-389; enforcer #8930 B1(a))

Orchestrator D-389, verbatim: "My D-379 all-rows gain is idempotent (A_q(c*u) = v_th, so c = 1): every copy is an
exact duplicate, a STRUCTURAL null. That's my error."

The argument:
- The copy rule (A5 / D-379) is `c(u) = v_th / A_q(u)`, with `A_q(u)` the median of the drive
  `A(x; u) = x @ w + b` over ALL scoring rows where `A > 0`. The copy is `u' = c(u) * u`.
- The drive is linear in `(w, b)`: `A(x; c u) = c A(x; u)`. Multiplying by `c > 0` keeps the set of rows with `A > 0`
  and scales its median by `c`. So `A_q(u') = c(u) A_q(u) = v_th`, which gives `c(u') = 1`.
- Hence:
  1. a copy of a copy is an EXACT duplicate of that copy;
  2. re-copying the original source returns the same copy again (the gain is a deterministic function of the source
     on fixed rows);
  3. under copy-only init (A4.C3 / D-379), after one random unit and its one copy, every later candidate duplicates
     an admitted unit on fixed scoring rows.
- New refit data perturbs `c` only through the rows. Every unit still keeps the first unit's zero set `{A = 0}`, the
  A4.C3 direction collapse.

### A6.2 The argument's check: the structural probe (P8 amendment item 4, "the argument owes its own check")

- Files: `lanes\tickets\DESIGN-ROWS-1106\D9\idem_probe.py` (sha256 9a456fdcb7e4), driver `run_idem_probe.sh`, output
  `idem_probe.log` (sha256 4d0b6c1c23ff).
- Run as a LIGHTRUN: lock check clear, `lightrun_guard.sh` printed "GUARD: clear", board #8939 start and #8940 end
  (thread LIGHTRUN, as g5-builder-2), **rc = 0**, seconds on CPU.
- Imported tree: `D:\AI-project\lanes\b2-d9-1106\src\snn_data_lake\__init__.py` (worktree at 2f5a9c22, clean).
- Math used: the engine's own `NGSNN._rates` (LIF), `_solve_beta`, `candidate_lifecycle.eq6` / `select_block` /
  `Pool`, and the rows of `ng_snn._make_task` (360 rows x 10).
- The source is a unit drawn exactly as `draw_and_score` draws one (uniform(-1, 1), Lam = 1.0, CPU generator 9000).

Results (verbatim from the log):
- **P1 float64:** `c0=3.067494651  c1=1.0  c1==1.0:True  c1-1 in eps: 0  copy-of-copy row byte-identical: True`.
  This is the exact algebra.
- **P1 float32 (engine dtype):** `c1=1.000000238418579`, i.e. 2 eps from 1 (float32 rounding of the median).
  `max|u2-u1|=7.153e-07`, so the row is not byte-identical, BUT the engine's rate column is:
  `copy-of-copy rate column == copy1: True`. To the engine, the copy of a copy is a duplicate.
- **P2:** re-copying the source returns u1 bytewise (True in both dtypes).
- **KP (known positive):** a planted non-idempotent gain (constant 1.5) on u1 gives a DISTINCT row and a DISTINCT
  rate column, so `fired: True`. The probe is valid.
- **P3 (mini pursuit, copy-only after one random unit, real eq6/select_block):**
  - births = `['random', 'copy', 'copy-dup', 'copy-dup', 'copy-dup', 'copy-dup']`;
  - from step 2 on, every pool candidate has `c = 1.000000` and duplicates an admitted rate column (2/2, 3/3, 4/4, 5/5);
  - final: 6 units, **2 distinct rate columns**.

**Correction to the enforcer's predicted mechanism (#8930 B1).** The grower does NOT saturate at ng_snn.py:548. The
duplicates keep a small POSITIVE Eq. 6 score: the ridge term `S^T E = Gamma beta` of section 2.1, which shrinks
4.97e-02 -> 1.34e-02 -> 6.12e-03 -> 3.49e-03 in the log. `select_block` keeps any candidate with `score > 0.0`
(candidate_lifecycle.py:91), so duplicates are ADMITTED, one per block, until the held-out patience stop ends the fit.
The proposer is not empty. It is a DUPLICATE-ONLY proposer: after the second unit, every proposed and admitted unit is
a duplicate. That is a stronger P2 failure (admitted bloat), and it is structural all the same.

**Verdict: the structural argument is CONFIRMED.** Under D-379's all-rows gain with copy-only init, D9 cannot produce
a third distinct unit on fixed rows. Its null is STRUCTURAL (P8 amendment item 4).

### A6.3 Alternative gain (D-389 task 3): NONE proposed

I looked for a gain derived from the new block's own afferent statistics that is not residual-fitted, not idempotent,
derived rather than typed, and never output-preserving. I found no honest one:
- **Any gain that PLACES the copy against the threshold is idempotent.** D-362(c) asks for a gain "derived from the
  source unit and the threshold it is placed against". Placement means mapping a statistic of the unit's drive onto
  `v_th`. Any such statistic `T` (median, mean, quantile, over any fixed rows) is positively homogeneous of degree 1 in
  `(w, b)`, so `c = v_th / T(u)` gives `T(c u) = v_th`, and a recopy yields `c = 1`. A placement is a projection, and
  projections are idempotent.
- **A non-idempotent gain must be scale-invariant, and then it is no longer a placement.** For example
  `c = q90(A)/q50(A)`, a ratio of two quantiles of the source's own drive. Such a gain gives a geometric chain
  `c, c^2, c^3, ...` of thresholds along ONE direction. It does not answer D-362(c)'s "threshold it is placed against",
  and it escapes idempotence without escaping the A4.C3 direction collapse: every unit still shares the first unit's
  zero set.
- **It would be forced.** Its only motivation would be to dodge this null. Per D-389 ("Don't force one"), none is
  proposed and no probe case is added for one.

### A6.4 Disposition: D9 is DELETED as a STRUCTURAL null (P8 amendment item 4; enforcer #8930 B1(c))

- No campaign, no pilot, no 10x re-test. Item 4 exempts a structural null whose record states the argument and whose
  argument has been checked. A6.1 is the argument and A6.2 is the check.
- No src code exists, so "deleted" means:
  - the row is closed;
  - nothing is built on `claude/b2-d9-1106`, and the worktree's diff against 2f5a9c22 stays empty;
  - the planned `rescaled_copy`, the `draw_and_score` copy slots, the provenance arrays and `tests/test_copy_rescale_init.py`
    are not written.
- The `dormancy_gate.EXEMPT` scale-retest entry of A4.C5 is NOT created: a structural null needs none.
- A mixed pool (copies + random candidates) is NOT part of D9. Per D-379 and #8930 B1(c), it could only be a new,
  separately registered row.
- `NULL-RECORD:` units the method acted on = 6 in the probe (2 distinct); ticks per run = 0 (constructed rows, no engine
  ticks); seeds = 1 constructed unit (generator 9000; no seed count, because the claim is algebraic); mde = not
  applicable (structural); re-test state = STRUCTURAL, argument A6.1 checked by `idem_probe.py` rc 0 (board
  #8939/#8940). If this line is copied into an evidence file under the null-scale gate's EVIDENCE_GLOB, it must be
  reformatted to that gate's grammar there. This file is not under that glob.
- Open for the orchestrator: whether the copy-and-rescale IDEA (design-study idea 9) returns in any form. That is a new
  row with its own PREREG, not a revision of D9.

### A6.5 A4 fixes (D-389 task 4), recorded for the record even though D9 does not build

1. **W6 citation, corrected (#8930 C2).** A4.C2's claim that D9's single-row read `W[p]` is "the gate's own printed
   blind spot (eprop_transport_gate.py:1244-1249)" is withdrawn. That printed text is about mlp_q's ALIASED spelling
   (`w2i = W2[a]`, then `err * w2i[j]`). A DIRECT single-row product IS caught: W6 looks through Subscript, and the
   gate's self-test reds `self.Wout[j] * err[t]` (:1480-1485). So the planted `err * W[p]` fixture of A4.C2 would fire.
   That makes it a valid regression red, but it shows nothing new about D9. The real reason the 0 -> 0 equality says
   nothing about D9: D9's only product is `c_p * W[p]`, and `c_p` is not error-named, so W6 never matches it. The
   not-transport ruling rests on T4/T5 and D-351/D-362/D-379.
2. **Alpha spending for the C4 secondary (#8930 C4).** "Copy beats C2" gets its own Lan-DeMets O'Brien-Fleming
   spending:
   - total one-sided alpha .05, at the same seed-block looks as the primaries, on the information fraction of each
     look;
   - it is tested only at looks where a primary has crossed (fixed-sequence gatekeeping);
   - its effect is E1 +0.02 (D-368), with power stated at the cap;
   - a non-crossing result whose mde is above +0.02 is INCONCLUSIVE, not "not better" (P8 amendment item 4).
   Moot for D9 under A6.4, recorded so the text is complete.
3. **A5's cosine diagnostic (#8930 m).** It is degenerate on 2 units, and the per-refit copy count would have been
   reported beside it. Moot under A6.4.
