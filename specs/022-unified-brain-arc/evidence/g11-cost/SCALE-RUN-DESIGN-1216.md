# G11 scale run: a scratch brain whose reservoir is born at 1e4, 1e5 and 1e6 units -- DESIGN r1, 2026-12-16

> **Status: DESIGN, not a pre-registration, no seed claimed.** Base `main` 1791791e. Thread "Build the G11
> million-neuron scale run". Owner's ask (2026-12-16 04:14Z, "Yes start them", on the coordinator's list item
> "G11, scale and cost: the restart checkpoint and the million-neuron run"). The restart checkpoint is NOT built
> here (owned by thread "Finish the revised SNDL Engine in the cloud"; row `RESTART-CHECKPOINT-ROW-1214.md`).
>
> - **Plan row:** PLAN-FINAL "G11 / T142" with its 2026-12-11 folds (exponent with interval, residuals, machine
>   limit vs code limit, pinned cells with at least 3 repeats and the spread, 1e9 extrapolation report-only, PC
>   under the long-runs rule). The row binds.
> - **Ladder:** `engine-test-ladder-DESIGN-1215.md` (PR 106) level L12, "not pass/fail: slopes".
> - **Sibling:** `instruments/g11_cost.py` (T142, PR 79) measures PARTS constructed at each size (reader answer and
>   teach costs come only from there). This run measures a scratch brain carrying a reservoir of each size: its
>   ticks, joins, saves and restarts. It reuses `g11_cost.fit` and `g11_cost.findings`, unedited.
> - **r1** folds lens A (design) and lens B (code as built), both CONFIRM WITH CHANGES on r0 `2620b76db`, and adds
>   a measured split of one join's cost (section 5).

## 0. Is a million units reachable?

- **The row is reachable at 1e6 without a plan change.** The row asks for pools CONSTRUCTED at each size; the T142
  PC run built 1e6 parts, and today's probes show a born pool of any size restores and continues exactly.
- **The owner's goal, a brain that GROWS to millions, is not reachable on today's join CODE.** One join costs about
  3e-5 s per existing unit (PC: 29.5 s at 1e6). Growing one unit at a time from 256 to 1e6 sums to about 1.5e7 s,
  about 6 months, before the copy-trial the "saved answers protected" rule adds.
- **Most of that is implementation, not the join law** (section 5): at 1e5 the A4 coin draw is 0.2 s of a 1.9 s
  join; the rest is Python list copies, a full table recompile and two sorted fingerprints. Section 10 lists the
  options, ranked, with which ones are plan changes. They go to the owner now, not after the run.
- So the run goes ahead on born pools.

## 1. What changed since the T142 PC run (2026-12-14)

- **Resized restore accepted.** `make_reservoir(seed, n)` takes a born size and the record carries `"born"`
  (PR 79); a grown pool restores in one pass through `KernelLsmPool.install_grown` (PR 96, main 43bceb2b). Cloud
  probes on 1791791e: unjoined pools at 2,560 / 1e4 / 1e5 round-trip with the same fingerprint; pools with 1-2
  joins at 1e4, 1e5 and 3e5 continue bit-identically to a never-saved twin for 12 percepts.
- **No brain reaches a born-n reservoir on its own.** `Brain.__init__` always builds `make_reservoir(seed)` at 256
  (brain.py:894). The run PLANTS a born-n pool through the brain's own writer and restore path: the scratch lake is
  seeded with `save_state(RESERVOIR_STATE, reservoir_carrier(make_reservoir(seed, n), seed, 0))`, and
  `_restore_reservoir` replaces the 256 pool at construction (lens B: restore note `None`, `n` as seeded, every wake
  percept taken, 0 refusals; nothing else in `Brain` is sized from the reservoir; the input map is N_IN wide).
- **Only the reservoir is at n.** Nothing on main reads the reservoir (its output is "NOT consumed yet",
  brain.py:892); the posed reader reads its own 256-unit Part D pool. No answer or taught-item cost of the brain
  depends on n in this run.

## 2. What is measured, per size

Sizes fitted: 2,560, 1e4, 1e5, 3e5, 1e6 (five, as the 12-11 fold). Warm-up at 256, not fitted. Device pinned to
`cpu` (the brain's default is `cuda`, brain.py:447). BLAS threads limited to 1 (`recurrent_pool._blas_threads`).

Each size is a CHAIN of 4 fresh processes on one scratch home (`throwaway_home`, under a parent the operator names:
on the PC the data drive; `NORD_HOME` scratch and `SNDL_LIVE_HOME_GUARD=1`, both checked by the driver itself, and
`require_isolated_home()` before any lake import):

- **Process 0 (born):** seed the lake (born-n record), construct, T = 40 ticks, J = 4 joins, save, write the
  expected continuation (section 4).
- **Processes 1-3 (restarts):** construct on the same lake, read the continuation, then T = 40 more ticks and one
  more join, save, write the next expected continuation. Each restart reads a record that changed since the last;
  construct and save are timed 4 times per size (the fold's "at least 3 repeats and the spread").

| Group | Metric | How |
|---|---|---|
| construct | `seed_s`, `construct0_s` (step 0, unjoined record), `construct_s` (restarts), `restore_note`, `lake_bytes` | `make_brain(seed=SEED, persist=True, device="cpu")`; the lake is one append-only file (`brain_lake.bin`) replayed at each start, so its size is stated beside every construct |
| tick | `wake_tick_s` (median, p10, p90), `sleep_tick_s` (median, entry tick excluded), `enter_sleep_tick_s`, counts | `brain.tick()` x T; the actual wake/sleep counts and the index of each sleep entry are recorded (the split depends on the seed) |
| tick split | `percept_s`, `fingerprint_s`, `other_s` | the brain's own pool: the two calls `_drive_reservoir` makes per wake percept (brain.py:2924-2926) |
| night flush | `night_flush_s`, `night_flush_bytes` | `_flush_reservoir` on the JOINED pool, as each night's persist block runs it (brain.py:4111) |
| join | `join_s` (each), split into `draw_s`, `apply_s`; `join_fp_s` | `brain.reservoir.draw_join` then `apply_join` (what `join` does) at an empty delay-ring boundary, signs alternating; then `brain.reservoir.fingerprint()` (never the cached `state()` value, stale after a join). A LOWER BOUND on the brain's join: it skips `join_fed_unit`'s ledger row, feed retirement and the copy-trial of the "saved answers protected" rule (record OR ledger: no brain path on this base calls `join_fed_unit` or `rebuild_joined_pool`, a static test) |
| save | `save_s`, `save_bytes`, `save_written` | one more wake percept through `_drive_reservoir` after the night flush, so `brain.close()`'s flush is a real write (the lake skips an unchanged record); bytes = `len(json.dumps(rec, sort_keys=True))`; `reservoir_flush_failed == 0` and the saved fingerprint == the live one, else SAVE_FAILED |
| memory | `rss_peak_bytes` per process | the OS peak, read by the worker itself: `peak_wset` on Windows, `VmHWM` on Linux (ci1_driver.py:462-468 pattern); taken before the continuation twin is built (a deep copy doubles the pool), and again after |

Pins per cell: tree sha, host, CPU, RAM, OS, Python build, numpy, device, reps; each worker runs with
OPENBLAS/MKL/OMP_NUM_THREADS = 1 and reports what it actually ran with (threadpoolctl's libraries, torch threads).
A step whose restart missed (REFUSED, or SAVE_FAILED) is a finding and stays out of the fits; a REFUSED ends the
chain (the lake then holds a fresh 256 pool). The operator takes HEAVY-RUN.lock around the PC run. A size that fails is
MACHINE (MemoryError, the RSS cap, the 90 min per-process wall cap) or CODE (any other exception, with its text).
Only CODE is an engine finding. The parent enforces both caps over the whole process tree
(`psutil.Process(child).children(recursive=True)`) and kills the tree: on Windows the venv `python.exe` is a
launcher with the interpreter as its child.

## 3. Predicted cost (cloud probes, 4-core Xeon, 3.15.0b4t, main 1791791e, seed 0, development)

| n | built | wake tick | fingerprint | percept | one join | save (joins) | restore | peak RSS |
|---|---|---|---|---|---|---|---|---|
| 256 | brain | 0.016 s | 0.0006 s | 0.0002 s | -- | -- | 0.005 s | 1.41 GB |
| 1e4 | brain / bare pool, 2 joins | 0.047 s | 0.026 s | 0.004 s | 0.14 s | 0.11 s, 2.8 MB (2) | 0.29 s | 1.45 / 0.65 GB |
| 1e5 | brain / bare pool, 2 joins | 0.457 s | 0.33 s | 0.057 s | 1.9 s | 1.1 s, 29 MB (2) | 3.4 s | 1.65 / 1.45 GB |
| 3e5 | brain / bare pool, 1 join | 1.48 s | 1.19 s (params part) | -- | 6.5 s | 4.1 s, 89 MB (1) | 11.6 s | 2.18 / 3.15 GB |

Linear projection to 1e6 (every metric is about linear from 1e4 to 3e5; the PC run read exponents 0.9-1.28): wake
tick about 5 s (fingerprint about 3.5-4 s of it), one join 20-30 s, joined save about 14 s and about 300 MB, joined
restore about 40 s, peak RSS about 10 GB per process, up to about 15 GB while the continuation twin exists.

**PC budget for the counted run:** 5 sizes x 4 processes, J = 4 + 3. About 45-60 min wall, of which 1e6 is about
30-40 min (4 processes x (construct ~40 s + ~24 wake ticks ~2 min + joins ~25 s each + save ~15 s + continuation
~1.5 min)). **Peak memory about 15 GB** in one process at a time; the PC needs about 20 GB free (RSS cap 20 GB).
The scratch lake at 1e6 reaches about 1.5 GB over the chain (append-only), on the data drive. Holds
HEAVY-RUN.lock.

## 4. The never-forget read at scale, and what it is not

**NF_STRUCT (read):** nothing the brain's reservoir holds is lost across a restart, at each size, three times.
After its save, each process deep-copies the live pool and drives the copy with K = 12 fixed percepts, writing each
step's fired-mask crc (`zlib.crc32`) and fingerprint, plus n and len(joins). The next fresh process constructs the
brain, checks restore note `None`, the same n and the same len(joins) (by count: restored join rows carry only
seed, sign and encoder row), and drives a deep copy of its restored pool with the same K percepts. NF_STRUCT = all
equal. A miss is reported by kind: REFUSED (the restore refused and the brain fell back to a fresh 256 pool),
CONTINUATION_DIFFERS, SAVE_FAILED.

**Not read:** a LEARNED answer kept at scale. Nothing on main reads the brain's reservoir (section 1), so a learned
read at n would read a harness reader, not the brain. (DEV, one seed, 8 items: `SpikingInteractionLearner` over the
pool's fired mask at 2,560 reached 0.625 after 20 epochs.) The learned never-forget read at scale (ladder L12 over
L4/L5) is owed when a problem path reads the every-tick reservoir (owner ruling 2026-12-05, item 5).

## 5. Where it breaks (ranked, at 1e6 on today's path)

1. **Growth to 1e6 by joins: about 6 months** (section 0). One join, measured at 1e5 (cloud): `draw_join` 0.20 s
   (the A4 coin over every sign-matched entry, mostly building a Python list of all n*k/2 matched cells),
   `apply_join` 1.80 s: `tolist`/`grow_rows` copies of `pre`, `w`, `w_in` and every state array, a full
   `_compile` (1.4 s at 3e5), and two sorted `params_fingerprint`s (1.2 s each at 3e5). The coin itself, vectorized,
   costs 0.06 s at 1e6 (numpy, cloud), and numpy's `RandomState` reproduces `random.Random`'s `random()` stream
   bit for bit from its state (checked on a join stream), so today's draws can be kept exactly. Born pools only in
   this run; options in section 10.
2. **Every sorted fingerprint walks all n*k edges.** `_live_edges` lexsorts n*k triples: 3.65 s at 1e6 on its
   own (numpy, cloud). It runs on every wake percept (`_drive_reservoir`), twice per join, and at every save and
   restore. 72% of the wake tick at 1e5; about 3.5-4 s of about 5 s at 1e6. Reported (DENSE), not changed here.
3. **Every night's flush writes the whole grown structure.** After one join the record carries `pre` and `w` whole
   (n*k each) as JSON lists: about 300 MB and about 14 s per night at 1e6, appended to the lake, which every start
   replays. The binary checkpoint is the restart row's option 1/3 (finish thread).
4. **Readers stay dense** (T142, unchanged; not measured here).

## 6. Findings and fits

`g11_cost.fit` (slope, intercept, largest residual, whole-span and top-pair exponent) over the five sizes, using
per-process values (4 per size); the exponent's interval is a bootstrap over those process repeats; a quadratic
term is reported. `g11_cost.findings`: SUPERLINEAR above 1.5; DENSE above 0.5 for `wake_tick_s`, `fingerprint_s`,
`percept_s`, `join_s`, `night_flush_s`, `construct_s` at fixed J. Extrapolation to 1e7 and 1e9: report-only,
labelled EXTRAPOLATION, both the linear fit and the power law from the top size. `draw_med_s` and `apply_med_s`
split the join. The quadratic term is fitted on n/1e6. New findings: NF_STRUCT miss (by kind), MACHINE_LIMIT (cause), CODE_LIMIT (text).

## 7. Reds (each through the real path, each with a clean twin)

| Red | Planted defect | Must be | Twin | Must be |
|---|---|---|---|---|
| R1 | the saved record's `grown` key removed (through `load_state`/`save_state`) before the next process | NF_STRUCT miss REFUSED (the `params_crc` binding refuses; fresh 256 pool) | untouched | pass |
| R2 | one value in the saved `grown` structure changed: `grown.w[0]` where the record carries `w` (main), else `grown.joins[0].seed` | NF_STRUCT miss REFUSED (main: `install_grown`'s seed-draw check) | untouched | pass |
| R3 | the next process runs `brain.tick()` until one wake percept has driven the restored pool (the clock may open asleep), then its continuation read | CONTINUATION_DIFFERS | no extra tick | pass |
| R4 | a per-tick op that sums all n units (stub) through fit/findings | DENSE | sums the 64 active | not flagged |
| R5 | a size whose build raises MemoryError (stub) | MACHINE_LIMIT, run goes on | builds | no finding |
| R5b | the parent's RSS cap set to 1 byte | MACHINE, and no process of the worker's tree left | -- | -- |
| R6 | `NORD_HOME` unset, or `SNDL_LIVE_HOME_GUARD` unset: in `require_scratch`, and a worker started with both stripped | refused before any brain; the worker exits nonzero and writes nothing | scratch + guard | runs |

**Runs on main or on PR 115.** The coordinator relayed (04:29Z) that the restart checkpoint is draft PR 115
(on the held batch, PR 89's line; `rebuild_joins` replaces `install_grown`). The driver touches the record only in
R1/R2, keyed on what the record carries, and otherwise uses the brain's own construct/close path, so the same
driver measures restart cost on either base; the base sha is pinned per cell.

*Dated 2026-12-17:* main now carries the PR 89 batch, whose v3 record keeps the join rows at top level
(`joins`), not under `grown`. R1 drops and R2 edits those rows on that form (the driver picks by what the record
carries); the counted PC run (c73bf2029, seed 960001) was on the pre-batch form and is unaffected.

R1-R3 run at 2,560 as tests; the driver's bare invocation runs all of them as its self-check (12 lines, about
40 s). A lens B code read of the driver (CONFIRM WITH CHANGES) is folded: the save timing, the thread pins, psutil
races, the refused-step exclusion, R5b and the run-path R6.

## 8. What it decides

Nothing by itself (G11 is an instrument). Never writes the live lake; never touches the five brainstem files.

## 9. Runs and sample size

- **Cloud DEV (direction only):** 2,560, 1e4, 1e5 (3e5 if it fits), seed 0.
- **PC counted run:** all five sizes; one brain seed claimed through the coordinator first. Report-only like T142.
  *Dated 2026-12-16 05:01:29Z:* brain seed **960001** claimed by the PC keeper (SEEDS.md line 179, "G11 scale run
  (PR 118, c73bf2029)", board sha256 af8851760a40...d076). The run is armed at driver tree c73bf2029 (lane g11-1216),
  scratch NORD_HOME, guard on, `--parent` on D:. This line is doc-only; the driver measured is c73bf2029's.
- **Sample size (P1), inherited from PREREG-G11-DRAFT:** a cost measurement of a deterministic build at fixed
  sizes, not an effect between arms: no looks, spending, futility or cap. One seed, one platform; a claim owes more.

## 10. Options for "the brain grows to millions" (sent to the coordinator with this design)

Ranked by recommendation. Each estimate is a projection from the cloud parts above, not a measurement.

1. **Same law, same draws, faster join code (not a plan change).** Vectorize the coin with numpy seeded from the join
   stream's state (bit-identical draws), grow arrays without Python lists, patch the compiled table for the k new
   edges and the moved cells instead of recompiling. Parity red: every join row and `params` identical to today's
   on a fixture. Leaves the two sorted fingerprints per join (item 2) as the floor: about 7 s per join at 1e6, so
   growth to 1e6 about 40 days. A code change in `reservoir/recurrent_pool.py` (G3's join path; not brainstem).
2. **An order-free edge fingerprint (a record-format change, not a law change).** A commutative hash over edges
   needs no sort (O(n*k), about 0.1 s at 1e6). It changes every recorded `params_crc`/fingerprint, so the live
   brain's reservoir record needs a one-time migration (backup first). With 1: about 0.2-0.5 s per join at 1e6,
   growth to 1e6 about 1-3 days; also removes most of the 5 s wake tick.
3. **Batch joins (a journal-format change).** B units per call, one compile and one fingerprint per batch; the coins
   stay one per unit per entry, so the coin floor is about 8 h to 1e6 (vectorized).
4. **A cheaper join law** (restart row option 2): skip-sample the coin (same probabilities, different draws), cost
   follows the moved entries only. Changes RULING item A4's draws and every G3 grow result built on them: a plan
   amendment. Needed only past about 1e7 (the coin floor is N^2).
5. **Born large** (`make_reservoir(seed, n)` in `Brain.__init__`): a plan change (the born size is Part D's tuned
   256) and a P4d question. Avoids growth cost; does not make the brain grow.
6. **Binary checkpoint** (restart row option 1/3, finish thread): needed by every option above for nightly flushes.

Recommendation: 1 and 6 now (no plan change), 2 next (a record migration, so it goes through the reviewers and the
live-restart backup rule), 3 if 1+2 are not enough, 4 only for 1e7 and up.

## 11. Owed / open

1. The learned-answer never-forget read at scale (section 4).
2. The growth options (section 10): owner's under the standing rule, after both reviewers recommend.
