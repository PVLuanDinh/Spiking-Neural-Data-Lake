# G11 scale run: a whole scratch brain at 1e4, 1e5 and 1e6 reservoir units -- DESIGN r0, 2026-12-16

> **Status: DESIGN, not a pre-registration, no seed claimed.** Base `main` 1791791e. Thread "Build the G11
> million-neuron scale run". Owner's ask (2026-12-16 04:14Z, "Yes start them", on the coordinator's list item
> "G11, scale and cost: the restart checkpoint and the million-neuron run"). The restart checkpoint is NOT built
> here (owned by thread "Finish the revised SNDL Engine in the cloud"; its row `RESTART-CHECKPOINT-ROW-1214.md`).
>
> - **Plan row:** PLAN-FINAL "G11 / T142" with its 2026-12-11 folds (exponent with interval, residuals, machine
>   limit vs code limit, pinned cells, 1e9 extrapolation report-only, PC under the long-runs rule). The row binds.
> - **Ladder:** `engine-test-ladder-DESIGN-1215.md` (PR 106) level L12, "not pass/fail: slopes".
> - **Sibling:** the T142 cost instrument `instruments/g11_cost.py` (PR 79) measures PARTS constructed at each
>   size. This run measures the WHOLE BRAIN carrying a pool of each size, its restart, and its joins. It reuses the
>   instrument's `fit` and `findings` and does not edit it.

## 1. What changed since the T142 PC run (2026-12-14)

The PC run constructed every part at 1e6, and found RESTORE_REFUSED at every resized size. Two landings since:

- **Resized restore accepted.** `make_reservoir(seed, n)` takes a born size and the record carries `"born"`
  (PR 79); a grown pool restores in one pass through `KernelLsmPool.install_grown` (PR 96, main 43bceb2b).
  Cloud probe today, main 1791791e: an unjoined pool at 2,560 / 1e4 / 1e5 round-trips through
  `reservoir_carrier` -> JSON -> `restore_reservoir` with the same fingerprint; a pool with 2 joins at 1e4 and 1e5
  continues bit-identically to a never-saved twin for 12 percepts.
- **A whole Brain can carry a pool of any born size, with no `brain.py` change.** `Brain.__init__` builds a 256
  pool and then `_restore_reservoir` replaces it from the lake's `reservoir_pool.json`. Seeding a SCRATCH lake with
  `reservoir_carrier(make_reservoir(seed, n), seed, 0)` before construction gives a brain whose reservoir is born at
  n through the brain's own restore path (probe: restore note `None`, `brain.reservoir.n == n`, every wake percept
  taken, 0 refusals).

## 2. What is measured, per size

Sizes: 2,560 (warm, not fitted), 1e4, 1e5, 3e5, 1e6. Each size runs in its OWN fresh process (RSS per size, no
carry-over), on its own scratch `NORD_HOME` with `SNDL_LIVE_HOME_GUARD=1`; the driver refuses any other home.

| Group | Metric | How |
|---|---|---|
| construct | `seed_s`, `construct_s`, `restore_note` | seed the scratch lake (born-n record), then `make_brain(seed, persist=True)` |
| tick | `wake_tick_s` (median, p10, p90), `sleep_tick_s` (median) | `brain.tick()` for T = 40 ticks (24 wake, 16 sleep at the default day) |
| tick split | `percept_s`, `fingerprint_s`, `other_s` = wake - both | the brain's own pool: one `percept`, one `fingerprint` (the two calls `_wake_tick` makes) |
| memory | `rss_peak_bytes`, `rss_after_construct_bytes` | psutil, the process and its children, sampled after each phase (Windows has no `resource`) |
| join | `join_s` (each of J = 4 joins), `join_fp_s` | `brain.reservoir.join(sign, seed, zero row)`, signs alternating, then the brain's own fingerprint |
| save | `save_s`, `save_bytes` (unjoined and joined) | `brain.close()` flushes `_flush_reservoir`; bytes = the lake file |
| restart | `restart_construct_s`, `restart_note`, `restart_n` | a FRESH process constructs the brain on the same scratch lake |
| never-forget (structure) | `NF_STRUCT` per size, 3 restarts | section 4 |

Pins per cell (plan fold): tree sha, host, CPU, RAM, OS, Python build, numpy, BLAS threads limited to 1
(`recurrent_pool._blas_threads`), reps. Times are wall-clock. A size that fails is classed MACHINE (MemoryError, a
named RSS cap, a wall cap) or CODE (any other exception, with its text); only CODE is an engine finding.

## 3. Predicted cost (from the T142 PC run and today's cloud probes)

Cloud, 4-core Xeon, 3.15.0b4t, main 1791791e, brain seed 0 (development):

| n | wake tick | of which fingerprint | percept | one join | save (2 joins) | restore (2 joins) | peak RSS |
|---|---|---|---|---|---|---|---|
| 256 | 0.016 s | 0.0006 s | 0.0002 s | -- | -- | 0.005 s | 1.41 GB (brain) |
| 1e4 | 0.047 s | 0.026 s | 0.004 s | 0.14 s | 0.11 s, 2.8 MB | 0.29 s | 1.45 GB |
| 1e5 | 0.457 s | 0.33 s | 0.057 s | 1.9 s | 1.1 s, 29 MB | 3.4 s | 1.65 GB (brain), 1.45 GB (bare pool + joins) |
| 3e5 | 1.48 s | -- | -- | 6.5 s | 4.1 s, 89 MB (1 join) | 11.6 s | 2.18 GB (brain), 3.15 GB (bare pool + join) |

Linear projection to 1e6 (every metric above is about linear from 1e4 to 3e5; the PC run read exponents
0.9-1.28): **wake tick about 4.5 s** (fingerprint about 3.5 s of it), one join 20-30 s (PC: 29.5 s), grown save
about 11 s and about 300 MB of JSON, grown restore about 35 s, peak RSS about 9-12 GB.

**PC wall-time budget for the counted run** (all five sizes, J = 4, 3 restarts): about 25-35 min, of which 1e6
is 15-20 min. **Peak memory** about 12 GB at 1e6 (one process at a time). The PC run holds HEAVY-RUN.lock and is
stopped by the driver's own caps: 20 GB RSS, 90 min wall per size (both MACHINE findings, not crashes).

## 4. The never-forget read at scale, and what it is not

**What is read (NF_STRUCT):** nothing the brain holds in its reservoir is lost across a restart, at each size.
After the joins, process 1 saves (close), records the fingerprint and then drives a deep copy of the live pool
with K = 12 fixed percepts, recording each step's fired mask crc and fingerprint. Process 2 (fresh) constructs the
brain on the same lake and drives its restored pool with the same K percepts. NF_STRUCT = restore note `None`,
same n, same J, and all 12 crcs and fingerprints equal. Repeated for 3 restarts (process 2 saves, process 3 reads,
...). A miss is reported by kind: REFUSED (the restore refused: fresh 256 pool), SIZE_LOST, CONTINUATION_DIFFERS.

**What is NOT read, and why (stated, not worked around):** a LEARNED answer kept at scale. On main nothing reads
the brain's reservoir: `_wake_tick` drives it and its output is "NOT consumed yet" (brain.py); the posed reader
(`readout/posed_problem.OwnedPartDReader`) reads its own 256-unit Part D pool. A harness reader on the reservoir
(a cloud probe today, `SpikingInteractionLearner` over the pool's fired mask at 2,560) does not even learn its 8
items (0.625 after 20 epochs: a rank-order code over a binary mask is mostly ties), so it would read the harness,
not the brain. The learned-answer never-forget read at scale (ladder L12 over L4/L5) is owed when a problem path
reads the every-tick reservoir (owner ruling 2026-12-05, item 5: "the every-tick reservoir is the reservoir").

## 5. Where it breaks (ranked, at 1e6 on today's path)

1. **Growth to 1e6 by joins is out of reach.** One join costs about n*k (the A4 coin walks every sign-matched
   entry, `apply_join` recompiles the table): 20-30 s at 1e6, so growing one unit at a time from 256 to 1e6 sums to
   about 1e6^2 * 3e-5 s / 2, about 5 months. This run therefore uses BORN pools (the plan row's "CONSTRUCTED")
   and times a fixed J = 4 joins at each size. Reaching 1e6 by growth needs a cheaper join law, which changes RULING
   item A4 and every G3 grow result built on it: a PLAN AMENDMENT (restart row, option 2). Not built here.
2. **Every wake tick pays a fingerprint over all n*k edges.** `_wake_tick` calls `reservoir.fingerprint()` after
   every percept; it lexsorts the live edges (n*k log) and crcs every state array. At 1e5 it is 72% of the wake
   tick; projected 3.5 s of 4.5 s at 1e6. The percept itself is about 0.6 s. Caching the fingerprint until a save or
   `state()` read would be a `brain.py` change to the tick path; this row reports it (DENSE, the per-tick cost
   follows existing units) and changes nothing.
3. **A grown record stores the whole structure as JSON lists.** After ONE join the record carries `pre` and `w`
   whole (n*k each): about 300 MB at 1e6, and the peak RSS of building it. A binary checkpoint is the restart
   row's option 1/3, owned by the finish thread.
4. **Readers stay dense** (T142 finding, unchanged): labels x lines, Python lists.

None of 1-4 stops the counted run at 1e6 (the PC run already built 1e6 parts). Item 1 is why the run is on born
pools; it is reported as the headline limit, with the recommendation that the cheaper-join amendment is the gate
for "the brain grows to millions".

## 6. Findings and fits

Fits reuse `g11_cost.fit` (slope, intercept, largest residual, whole-span and top-pair exponent) and
`g11_cost.findings` (SUPERLINEAR above 1.5; DENSE above 0.5 for fixed-count metrics). DENSE set here:
`wake_tick_s`, `fingerprint_s`, `percept_s` (fixed percept, carried activity stated beside), `join_s`,
`restart_construct_s` at fixed J. Plus: the exponent's interval (bootstrap over the wake-tick samples), a quadratic
term on the four fitted sizes, and a report-only extrapolation to 1e7 and 1e9 labelled EXTRAPOLATION.

New findings this run can print: NF_STRUCT miss (by kind), RESTART_REFUSED, MACHINE_LIMIT (with cause), CODE_LIMIT
(with text).

## 7. Reds (each through the real path, each with a clean twin)

| Red | Planted defect | Must be | Twin | Must be |
|---|---|---|---|---|
| R1 | the saved lake record's `grown` key removed between processes | NF_STRUCT miss REFUSED | record untouched | NF_STRUCT pass |
| R2 | one weight in the saved `grown.w` changed | NF_STRUCT miss REFUSED (`install_grown` check) | untouched | pass |
| R3 | the twin's recorded crc sequence has one bit flipped | CONTINUATION_DIFFERS | not flipped | pass |
| R4 | a per-tick op that sums all n units (stub) through the driver's fit/findings | DENSE | sums the 64 active | not flagged |
| R5 | a size whose build raises MemoryError (stub) | MACHINE_LIMIT, run goes on | builds | no finding |
| R6 | `NORD_HOME` unset, or the guard unset | driver refuses before any brain | scratch + guard | runs |

R1-R3 run at 2,560 (fast) as tests; the driver's bare invocation runs all six as its self-check.

## 8. What it decides

Nothing by itself (G11 is an instrument). It produces the slopes and the breaks for the owner's scale goal and
names the amendment growth needs. Never writes the live lake; never touches the five brainstem safety files.

## 9. Runs

- **Cloud DEV (direction only):** 2,560, 1e4, 1e5 (3e5 if it fits 15 GB), seed 0, J = 4, 3 restarts.
- **PC counted run:** all five sizes; one brain seed claimed through the coordinator first; command written in the
  build's README block of the driver. Report-only like T142: one seed, one platform.

## 10. Owed / open

1. The learned-answer never-forget read at scale (section 4), when a problem path reads the reservoir.
2. The cheaper join law (section 5 item 1): plan amendment, owner's under the standing rule only after both
   reviewers recommend it.
3. Fingerprint-per-tick (section 5 item 2): a tick-path change, if the reviewers recommend it, in its own row.
