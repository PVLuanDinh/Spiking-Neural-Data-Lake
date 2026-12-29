# Owed line 6: what a TUNED change to w 0.8125 re-opens, and the params_crc migration (design row r2, 2026-12-06)
**CLOSED 2026-12-29, never run.** The change it prepares (w 0.8125) was found harmful (`WG-LINE1-HARM-RESULT-1229.md`, signed by A and B). TUNED stays at w 0.25, so nothing is re-opened or migrated. Kept as a record.

r2 (log-only) folds C+D round 2 (03:36Z): zero margin on held items (C); census items with no teach rows go on the
loss list by default (D); refused states renamed and kept byte-identical for rollback (D). Confirmed by both as a
design row, no build.

r1 folds C+D round 1 (03:33Z):
- M1, not M2;
- the grid point is added by a dated amendment, with no exemption path;
- a never-forget gap is closed by a new M1 part 5 (a census of every learned state, then re-teach plus a no-loss
  read, or a named loss list in front of Luan);
- a joins red and refusal are added;
- the re-opened list is completed.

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

**Added in r1 (C+D), checked by name.** Each row is marked as either a decision that re-opens, or a measured result
that needs a re-read or a binding note.

| row | checked | kind | what happens |
|---|---|---|---|
| posed-problem rows (solved set, carriers, return ports) | `posed_problem.py` binds params_crc | decision + measured | covered by M1 parts 2-4; solved set re-read at the new w |
| recurrence-reach census labels, answers re-read, read-length rows | census reads the pool's reach | measured | census re-run at the new w; REACHES ANSWERS labels re-derived before line 1 runs |
| PR 31 join contrast NO-HARM at m=320, feed-column law | `growth/feed_readout.py` on PR 31 calls the factory | measured + decision | contrast re-run at the new w; the feed-column law re-confirmed |
| T131 contest, ladder, any adoption | `instruments/readout_contest.py` on PR 46 calls the factory | measured | re-confirmed at the adopted w before adoption binds; the ladder running now is bound to w 0.25 |
| widening (PR 17) cells | `riw.py` on PR 17 builds at TUNED | measured | cells built at w 0.25; binding note, re-run at the adopted w and N (line 5) |
| D2 criticality-mask NULL record | measured at TUNED weights | measured | binding note; its 2,560-unit re-test runs at the adopted w |
| G9 freeze / R1.22 crediting arm | PR 29 is docs only and names THE reservoir | decision | G9 binds the brain's pool, so its freeze takes the adopted w; re-cut note |
| G10 generation driver (PR 40) | no direct factory call; runs a carried-lake brain | measured | binds the pool through the brain; binding note on any generation result |
| CI-IN "reservoir adds 0.008" | measured on the old pool | measured | disclosed as bound to w 0.25 |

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

### Migration: M1 (C+D chose M1; M2 is rejected)

M2 (carrying membrane state into new weights) is rejected by both reviewers: it would need the restore fingerprint
check weakened. **M1** has five parts.

1. **Fresh pool with a migration row.** The first boot on the new TUNED writes one journal row
   `reservoir.migrate.v1`, naming the old binding (config_crc, params_crc, seed, last saved count) and the new one.
   The old record is renamed, never deleted. Restore then accepts only the new binding.
   - Reds: the old record still refuses on the new build; the row is written exactly once (a second boot writes
     none); the renamed record is byte-identical to the original; a boot with neither record nor row refuses rather
     than migrating silently.
2. **Census of every learned state bound to the pool (never-forget gap, both reviewers).** The pool holds no learned
   weights, but every learner trained on its features does. Each item below is enumerated from code and from the
   lake copy, with its binding:
   - posed-problem learners and their carriers, which refuse on params_crc (`posed_problem.py:176-190`); a refused
     actor is "named, counted unsolved", so without this part every solved posed problem becomes unsolved at the
     migration;
   - return ports;
   - G9 actors;
   - any adopted T131 reader;
   - anything fed by `_drive_reservoir`.
3. **Re-teach on a copy at the new w.** For each census item, re-teach from the lake's own teach rows, on a copy of
   the lake, at w 0.8125. A census item with no teach rows in the lake cannot be re-taught: it goes on the loss list
   by default and is never skipped silently (D, r2). Every refused carrier or learner state is renamed and kept
   byte-identical, never overwritten by the re-taught one, so a rollback to w 0.25 loses nothing (D, r2); red: after
   re-teach, each renamed state's sha equals its pre-migration sha.
4. **No-loss read.** Solved stays solved. Held items are compared on the old pool against the new pool for every
   pool-fed learner (C). Under never-forget the margin on held items is zero: any held item lost is a loss and goes
   on the loss list (C, r2). A margin belongs only to a noisy aggregate read, and each such read and its margin is
   named before the read. Any loss is refused, or re-taught with a retention proof, or put on a **named, dated loss
   list**.
5. **Luan's yes comes with the loss list.** Luan's yes to the TUNED change is asked with that loss list, or "none",
   in front of Luan. Parts 2-4 sit between step 1 (lines pass) and step 2 (Luan's yes) in section 5.

**Either way:** the brain is stopped, and `brain_lake.bin` / NORD_HOME is backed up before the first boot, as in the
one-grower legacy migration.

### Joins (C+D r1)

- **Today.** On this branch's stack (main f37dd1bf plus PR 34), `engine/brain.py` has no join code: there is no
  `apply_join`, `replay_structure` or `replay_joins` call. The live pool therefore holds no joined or grown units
  unless the live brain runs another branch.
- **Red.** At migration, the live reservoir record's n is 256 and the lake holds no `join.*` or `leave.*` rows for
  the pool.
- **Refusal.** Migration refuses while any join or leave rows exist. Replaying old-scale journaled weights onto the
  new pool would mix scales. The exception is a join law that re-draws at the new w, with its own red. PR 31/38's
  `replay_structure` lands with the T117a caller; this refusal goes in beside it.

## 4. What a build would change (for the record; not built)

1. **Grid (C+D r1).** A dated amendment adds w 0.8125 as one named point in `canonical()`'s allowed set, citing part
   M, row (b) and owed reads 2 and 4. It is not worded as a change to G1(b)'s search, and there is no exemption path.
2. TUNED["w"] changes 0.25 to 0.8125 in one commit, with no other config change.
3. The reservoir record schema stays as it is; the migration row of M1 is added; `restore_reservoir` gains the M1
   path.
4. Re-pins land as dated amendments: G5 D1, G1(c), E1/D3. The row (b) and part M evidence lines are cited in the
   commit.
5. **Reds for the build:**
   - the parity red of the wg reads now holds against `make_reservoir` itself;
   - an old-w record refuses;
   - M1's reds (part 1's four, and part 3's rename sha red);
   - the posed-problem carrier refuses an old-w carrier;
   - every re-pinned CRC is regenerated, never hand-typed.

## 5. Order of operations

1. Lines 1, 3 and 5 and 1b pass, and C+D sign a recommendation.
1a. M1 parts 2-4 run on a copy: the census, the re-teach and the no-loss read. They produce the loss list or "none".
2. Luan's yes to the TUNED change, with the loss list in front of Luan.
3. Build on a draft branch with the reds above.
4. Full battery.
5. Luan's yes to the merge.
6. Luan's yes to the first live boot with the M1 migration, after a backup of the lake.

None of these steps happens from this row.
