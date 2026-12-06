# Owed line 6: what a TUNED change to w 0.8125 re-opens, and the params_crc migration (design row d0, 2026-12-06)

This is a design row only, and nothing is built. It describes what changing TUNED's recurrent weight scale from 0.25
to 0.8125 would touch, what would refuse, and the reds a build would need. Whether TUNED changes at all is Luan's own
yes, after lines 1, 3 and 5 and 1b. So is the one-time migration in section 3. The facts below are read from this
branch (PR 49 head, on PR 34's main f37dd1bf stack); file and line references are as of this commit.

## 1. Where TUNED lives (one source)

- `instruments/carried_state_campaign.py:110`:
  `TUNED = {"k": 8, "w": 0.25, "lambda": 0.9, "g": 4, "T_in": 1}`. This is G1(b)'s tuned g1 LSM.
- `instruments/g5_readout_cells.py:692-699`: `PD_POOL_CONFIG = dict(TUNED)`. This is Part D's pool, "one source".
- `engine/brain.py:126` `make_reservoir(seed)` builds `make_pool("lsm", PD_POOL_CONFIG, ...)`, which is the brain's
  one reservoir (D14). It is also read by `gates/reservoir_rebuild_gate.py`, `instruments/g1c_real_pool.py`, the
  posed-problem reader (`readout/posed_problem.py`) and `d3/e1_run.py`.
- `reservoir/recurrent_pool.py:263` `canonical()` refuses any configuration outside section 2.3's g1 grid (w in
  {0.25, 0.5, 1.0}). Today's `make_pool` therefore **refuses w 0.8125**. Every wg read built its pools directly, with
  parity reds, for exactly this reason.

## 2. Rows re-opened (named by C, 02:16Z)

| row | what it bound to TUNED | what re-opens |
|---|---|---|
| **G1(b)** | its g1 grid and the tuned pick w 0.25 (section 2.3) | the grid or the pick: either a dated amendment adds 0.8125 to the grid, or TUNED leaves the grid with its own row. G1(b)'s claims stay bound to w 0.25. |
| **G1(c)** | carried-vs-settled results on the brain's pool (`g1c_real_pool`) | every G1(c) number was measured at w 0.25; the claim does not carry. It must be re-measured or disclosed as bound to the old pool. Seeds 300-361 are reserved for G1(c) live. |
| **G5 D1 pins** | the pool CRC pin on registered seeds 11410-11425 (G5 AMD-1 C2, dry run eb91b39e) | every pinned pool CRC changes. D1's binding is re-taken by a dated amendment with new pins, and old D1 rows are VOID-on-landing. |
| **E1** (D3) | `e1_run._pool` = `make_reservoir(seed)`; the c_q measured on it (98484; twin 99416) | E1's arms and k measurements were on the w 0.25 pool. D3's NULL-RECORDs and their 2,560-unit re-test are run at the adopted w, or disclosed. |
| **D3's constant** | thr 1.0 on the TUNED pool (D3 FINAL: CONSTANT STAYS) | the constant was judged at w 0.25. At w 0.8125 it stands, but as "not re-judged"; the re-test campaign covers it. |
| **Part M / row (b) / owed 2, 4** | measured at w 0.8125 directly | nothing re-opens. These are the evidence for the change. |

Also touched, but not named by C, so they are listed for C+D to rule in or out:
- `carried_state_*` instruments: G1(b)'s campaign code imports TUNED directly.
- `cortical_microcircuit.py`, `meta_plasticity.py` and `second_order_access.py` match the word "TUNED", but checked:
  none of them imports this TUNED (comments and a `_TUNED_LR` constant). They are out of scope.

## 3. The params_crc migration (why every saved reservoir record refuses)

- **What is bound.** `engine/brain.py:139` `_reservoir_binding` binds a saved reservoir record to `config_crc`
  (crc_json of the pool config, which holds w), `params_crc` (`pool.params_fingerprint()`, the crc of the drawn
  weights and the compiled table), `input_crc` and `host`. `restore_reservoir` refuses any record whose binding
  differs ("REFUSED: reservoir record bound to another [...]").
- **What changes.** At w 0.8125, `_lsm_draw` gives the same mask with weights scaled 3.25x (uniform(-w, w)), so both
  `config_crc` and `params_crc` change. **Every reservoir record the live brain has written** (D14 writes
  `reservoir_pool.json` nightly) would refuse at the first boot on the new TUNED. The same holds for the
  posed-problem carrier (`posed_problem.py:176-190`, which binds `params_crc`) and for any G5 or G1(c) saved pool.
- **What a refusal does today.** The brain boots a fresh pool. The carried reservoir state (membrane, in-flight
  spikes, count, boundary) is lost. Under P4b the lake is part of the brain, so this is a **one-time migration**, not
  a silent reset, and it is Luan's own yes.

### Migration options (for C+D, then Luan)

- **M1, recommended: fresh pool with a migration row.** The first boot on the new TUNED writes one journal row
  `reservoir.migrate.v1` naming the old binding (config_crc, params_crc, the seed and the last saved count) and the
  new one. The old record is kept, renamed rather than deleted. The pool starts fresh. Restore then accepts only the
  new binding.
  - Reds: the old record still refuses on the new build; the migration row is written exactly once (a second boot
    writes none); the renamed old record is byte-identical to the original; and a boot with neither record nor row
    refuses rather than silently migrating.
- **M2: carry membrane state across.** The old record's state (v, fired, in-flight) is loaded into the new-weight
  pool. This is not recommended. The state was produced by different weights, and the restore fingerprint check
  (`restore_reservoir` re-derives and compares the fingerprint) would have to be weakened, which P8 forbids without
  its own row.
- **Either way:** the brain must be stopped, and `brain_lake.bin` / NORD_HOME backed up before the first boot. This
  is the same discipline as the one-grower legacy migration.

## 4. What a build would change (for the record; not built)

1. Either G1(b)'s grid gains w 0.8125 by a dated amendment, or `make_reservoir` stops going through `canonical()`
   with a named exemption and its own red. The first is preferred: one source, and the grid refusal stays.
2. TUNED["w"] changes 0.25 to 0.8125 in one commit, with no other config change.
3. The reservoir record schema stays as it is; the migration row of M1 is added; `restore_reservoir` gains the M1
   path.
4. Re-pins land as dated amendments: G5 D1, G1(c), E1/D3. The row (b) and part M evidence lines are cited in the
   commit.
5. **Reds for the build:**
   - the parity red of the wg reads now holds against `make_reservoir` itself;
   - an old-w record refuses;
   - M1's four reds;
   - the posed-problem carrier refuses an old-w carrier;
   - every re-pinned CRC is regenerated, never hand-typed.

## 5. Order of operations

1. Lines 1, 3 and 5 and 1b pass, and C+D sign a recommendation.
2. Luan's yes to the TUNED change.
3. Build on a draft branch with the reds above.
4. Full battery.
5. Luan's yes to the merge.
6. Luan's yes to the first live boot with the M1 migration, after a backup of the lake.

None of these steps happens from this row.
